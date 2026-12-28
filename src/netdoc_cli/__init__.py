"""Command line interface for NetDoc."""

from importlib.metadata import version

# Read from the package metadata: a literal would be rewritten by release-please,
# and the release pull request would then not match "paths-ignore" in ci.yml
__version__ = version('netdoc-cli')
