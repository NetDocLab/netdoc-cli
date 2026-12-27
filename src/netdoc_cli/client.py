"""Thin adapter over the NetDoc SDK: CLI error reporting and pagination.

HTTP, authentication, retries and error mapping are handled by netdoc-sdk.
"""

from __future__ import annotations

import contextlib
import json
import re
from typing import TYPE_CHECKING, Any

import click
import httpx2 as httpx
import pydantic
from netdoc_sdk import (
    AuthenticationError,
    NetDocError,
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)
from netdoc_sdk import ConnectionError as NetDocConnectionError
from netdoc_sdk.client import NetDocSyncClient

if TYPE_CHECKING:
    from collections.abc import Callable

# Process exit codes
EXIT_ERROR = 1
EXIT_AUTH = 3
EXIT_NOT_FOUND = 4
EXIT_VALIDATION = 5
EXIT_CONNECTION = 6

_EXIT_BY_ERROR = {
    AuthenticationError: EXIT_AUTH,
    PermissionDeniedError: EXIT_AUTH,
    NotFoundError: EXIT_NOT_FOUND,
    ValidationError: EXIT_VALIDATION,
    NetDocConnectionError: EXIT_CONNECTION,
}


class ApiError(click.ClickException):
    """Error reported to the user, both in one-shot and interactive mode."""

    def __init__(self, message: str, exit_code: int = EXIT_ERROR) -> None:
        """Store the cleaned message and the exit code."""
        # Server messages may quote data collected from devices: no escape sequences
        super().__init__(re.sub(r'[\x00-\x08\x0b-\x1f\x7f-\x9f]', ' ', message))
        # Recent Click versions declare exit_code as a ClassVar: set it on the instance dict
        vars(self)['exit_code'] = exit_code


def _call[T](function: Callable[[], T]) -> T:
    """Run an SDK call, turning its exceptions into CLI errors."""
    try:
        return function()
    except NetDocError as exc:
        message = str(exc)
        if exc.status_code:
            message = f'HTTP {exc.status_code}: {message}'
        if isinstance(exc.body, dict) and set(exc.body) != {'detail'}:
            message += f' {json.dumps(exc.body, ensure_ascii=False)}'
        raise ApiError(message, _EXIT_BY_ERROR.get(type(exc), EXIT_ERROR)) from exc
    except httpx.InvalidURL as exc:  # Not a subclass of HTTPError
        raise ApiError(f'Invalid URL: {exc}', EXIT_CONNECTION) from exc
    except httpx.HTTPError as exc:
        raise ApiError(f'Connection failed: {exc}', EXIT_CONNECTION) from exc
    except pydantic.ValidationError as exc:
        # Without the input values: a response can hold tokens and device passwords
        errors = exc.errors(include_input=False, include_url=False)
        details = '\n'.join(f'{".".join(map(str, e["loc"]))}: {e["msg"]}' for e in errors)
        raise ApiError(f'Unexpected response, netdoc-sdk may be outdated:\n{details}') from exc
    except UnicodeEncodeError as exc:  # A ValueError: nothing reached the server
        raise ApiError('Invalid characters in the API key, tenant or data') from exc
    except ValueError as exc:
        raise ApiError('The server did not return valid JSON: check the URL') from exc


def login(base_url: str, username: str, password: str, **kwargs: Any) -> str:
    """Return an API token for the given credentials."""
    try:
        client = _call(
            lambda: NetDocSyncClient.from_credentials(base_url, username, password, **kwargs)
        )
    except ApiError as exc:
        # The backend answers HTTP 400 to wrong credentials
        if exc.exit_code == EXIT_VALIDATION:
            raise ApiError(exc.message, EXIT_AUTH) from exc
        raise
    return client.token


def check_token(base_url: str, token: str, **kwargs: Any) -> None:
    """Fail if the server does not recognize the API key."""

    def request() -> None:
        """Call the profile endpoint with the key."""
        # PermissionDenied means authenticated, but the role has no profile access
        with (
            NetDocSyncClient(base_url, token, **kwargs) as client,
            contextlib.suppress(PermissionDeniedError),
        ):
            client.users_current_get()

    _call(request)


def _to_plain(result: Any) -> Any:
    """Turn SDK models into JSON data, keeping only what the server sent."""
    if isinstance(result, pydantic.BaseModel):
        return result.model_dump(mode='json', by_alias=True, exclude_unset=True)
    if isinstance(result, list):
        return [_to_plain(item) for item in result]
    return result


class Client:
    """SDK client returning plain JSON data and raising CLI errors."""

    def __init__(self, base_url: str, token: str | None = None, **kwargs: Any) -> None:
        """Open the SDK client, without a token for anonymous requests."""
        self._sdk = _call(lambda: NetDocSyncClient(base_url, token, **kwargs))

    def __enter__(self) -> Client:
        """Return the client itself."""
        return self

    def __exit__(self, *_: object) -> None:
        """Close the HTTP connections."""
        self._sdk.close()

    def call(self, method: str, *args: str, **kwargs: Any) -> Any:
        """Call a typed SDK method by name."""
        function = getattr(self._sdk, method, None)
        if function is None:
            raise ApiError(f'netdoc-sdk has no method "{method}": update the SDK')
        return _to_plain(_call(lambda: function(*args, **kwargs)))

    def get_all(self, method: str, *args: str, **params: Any) -> dict[str, Any]:
        """Collect every page. The `next` URL is not followed, only the page number."""
        results: list[Any] = []
        page = 1
        while True:
            data = self.call(method, *args, **{**params, 'page': page})
            results += data['results']
            if not data.get('next'):
                return {**data, 'next': None, 'previous': None, 'results': results}
            page += 1
