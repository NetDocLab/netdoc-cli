# Changelog

## [2.1.0](https://github.com/NetDocLab/netdoc-cli/compare/v2.0.1...v2.1.0) (2027-01-02)


### Features

* update SDK ([aeb779e](https://github.com/NetDocLab/netdoc-cli/commit/aeb779e474d211bdade3fe71d201c2e650dbd232))
* update SDK ([546b9df](https://github.com/NetDocLab/netdoc-cli/commit/546b9dfa0798ccd367dc4ba1152d92636dae6df7))

## [2.0.1](https://github.com/NetDocLab/netdoc-cli/compare/v2.0.0...v2.0.1) (2027-01-02)


### Bug Fixes

* repair the integration tests ([866c060](https://github.com/NetDocLab/netdoc-cli/commit/866c060c15705158fc15f8c893886f306b4061c3))

## [2.0.0](https://github.com/NetDocLab/netdoc-cli/compare/v1.0.2...v2.0.0) (2026-12-29)


### ⚠ BREAKING CHANGES

* **errors:** show the server title and one line per refused field

### Features

* **errors:** show the server title and one line per refused field ([80f8f70](https://github.com/NetDocLab/netdoc-cli/commit/80f8f708749f36bf20ab21439c68e289c59e34b6))
* update SDK ([1e2f3d3](https://github.com/NetDocLab/netdoc-cli/commit/1e2f3d327a231c5edf71f4c0a6f7b985ac58bb1d))
* update SDK ([ed0dc70](https://github.com/NetDocLab/netdoc-cli/commit/ed0dc708fc37988262c1403db6692750a683c37f))


### Bug Fixes

* **commands:** regenerate from the current backend specification ([1bc7754](https://github.com/NetDocLab/netdoc-cli/commit/1bc77545af737f6e99d2ee59edf2fbf212e9ecf5))


### Documentation

* align the MkDocs configuration ([fb40937](https://github.com/NetDocLab/netdoc-cli/commit/fb409379caed011471576ba30be8269ada7eca36))
* align the MkDocs configuration with the other components ([82a5d07](https://github.com/NetDocLab/netdoc-cli/commit/82a5d072aab75c12080327ae060b4cb30b7c4d75))
* fail the build on broken links and anchors ([276bf67](https://github.com/NetDocLab/netdoc-cli/commit/276bf6770d640ab3133ded94741458b698b54ba7))
* fix a markdown lint error in the README ([b9b02d9](https://github.com/NetDocLab/netdoc-cli/commit/b9b02d9b8f6b5ff029f5d02d573444c25ea21df4))

## [1.0.2](https://github.com/NetDocLab/netdoc-cli/compare/v1.0.1...v1.0.2) (2026-12-28)


### Bug Fixes

* second code review corrections, tests and documentation ([#11](https://github.com/NetDocLab/netdoc-cli/issues/11)) ([031e7db](https://github.com/NetDocLab/netdoc-cli/commit/031e7db24f0486d99dbb92e8a0af12ffc6f3fa4f))

## [1.0.1](https://github.com/NetDocLab/netdoc-cli/compare/v1.0.0...v1.0.1) (2026-12-27)


### Bug Fixes

* address code review findings ([#8](https://github.com/NetDocLab/netdoc-cli/issues/8)) ([797bb4c](https://github.com/NetDocLab/netdoc-cli/commit/797bb4cf2345f979e4c813f28dad09e8fd615b6d))

## [1.0.0](https://github.com/NetDocLab/netdoc-cli/compare/v0.2.0...v1.0.0) (2026-12-26)


### ⚠ BREAKING CHANGES

* **config:** config.yaml is no longer read from the current directory. Use -c, --config or NETDOC_CONFIG.

### Bug Fixes

* **client:** exit with code 3 on wrong username or password ([bafdffc](https://github.com/NetDocLab/netdoc-cli/commit/bafdffc45f339dd0fff2561bf947ffe01c9d097b))
* **client:** report an invalid URL instead of a traceback ([cf31a66](https://github.com/NetDocLab/netdoc-cli/commit/cf31a6672699ab6d4f9591d36ee7a95d531ecbea))
* **client:** strip control characters from error messages ([e15d836](https://github.com/NetDocLab/netdoc-cli/commit/e15d836d2bdab3b1fbb19f3c9f3e59a5fff4c053))
* **config:** do not require os.fchmod to save the token ([5e3a51c](https://github.com/NetDocLab/netdoc-cli/commit/5e3a51cd4749df97f355358adebef7a5919014b3))
* **config:** ignore a damaged saved login instead of crashing ([73d60d6](https://github.com/NetDocLab/netdoc-cli/commit/73d60d6f8dbe795dd493b5a87400610df98326b7))
* **config:** read a configuration file only when it is given ([80d4c25](https://github.com/NetDocLab/netdoc-cli/commit/80d4c257d83b48bc9a7417963959d44a861830d4))
* **generator:** document why the ruff subprocess is safe ([6f3abe0](https://github.com/NetDocLab/netdoc-cli/commit/6f3abe0a32776502e53b84e6fde32c0dea646c70))
* **generator:** format the output so that --check works ([0254974](https://github.com/NetDocLab/netdoc-cli/commit/0254974c7107c7d5c5594dba80fab2f3129530f4))
* **import:** honour the --timeout option ([d7bfee8](https://github.com/NetDocLab/netdoc-cli/commit/d7bfee82c97ecab56407ca204348af21642e2a30))
* **import:** refuse malformed metadata files before claiming a job ([c848f4e](https://github.com/NetDocLab/netdoc-cli/commit/c848f4efd7c33377a2235c4672850f9686608dfd))
* **import:** say when the discovery job could not be closed ([63e7f48](https://github.com/NetDocLab/netdoc-cli/commit/63e7f48f2af2bcdd2955042e66e0ed33dfa0afed))
* **login:** write the prompts to stderr ([f008845](https://github.com/NetDocLab/netdoc-cli/commit/f0088451c49b4b2e6f4ac6457f48aec3827da703))
* **shell:** do not exit when "use tenant" is interrupted ([73704d3](https://github.com/NetDocLab/netdoc-cli/commit/73704d3bfa6606cfe8eb17ddb0ab3491e18207b2))
* **shell:** keep secrets in --data out of the history file ([805c5dc](https://github.com/NetDocLab/netdoc-cli/commit/805c5dcd8b7484144c3494937fd67fdf06e328a3))
* **shell:** keep the session credentials when login does not succeed ([c00ad4f](https://github.com/NetDocLab/netdoc-cli/commit/c00ad4f73a123f8cbd07429a00836d6d0394b627))
* **state:** verify a tenant given by ID before acting on it ([3732aaf](https://github.com/NetDocLab/netdoc-cli/commit/3732aaf3da953f36f11883e0004112f0fcbe8e1e))


### Documentation

* add CONTRIBUTING and replace the collector mkdocs configuration ([42d4edc](https://github.com/NetDocLab/netdoc-cli/commit/42d4edcfd578bb30482f11159f09aed7c3f1d3ec))
* **readme:** align with the code, command by command and option by option ([f6cec84](https://github.com/NetDocLab/netdoc-cli/commit/f6cec8467075ab26ac164eb90c497c254f049214))

## [0.2.0](https://github.com/NetDocLab/netdoc-cli/compare/v0.1.1...v0.2.0) (2026-12-25)


### Bug Fixes

* add autocompletition for use ([f456dd0](https://github.com/NetDocLab/netdoc-cli/commit/f456dd0e61b7023d962c6f5d813d534a365bd4d8))
* impersonate tenant ([4e2d2c8](https://github.com/NetDocLab/netdoc-cli/commit/4e2d2c8857278d5bb1ee4d71a4971384a5226e0c))
* test ci ([b40013e](https://github.com/NetDocLab/netdoc-cli/commit/b40013ee15d6d74e3bcc10059770fa8c9837c380))
* test ci ([52b6232](https://github.com/NetDocLab/netdoc-cli/commit/52b6232c57d3641850efa3aa14a03cb9c05bcd0d))
