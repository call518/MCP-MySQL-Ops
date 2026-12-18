# Changelog

Generated from Git history by `python scripts/generate_changelog.py`.
Each release lists its non-merge commits, newest first, except commits
that change only CHANGELOG.md; dates are tag dates in UTC.

## [2.0.1](https://github.com/call518/MCP-MySQL-Ops/compare/2.0.0...2.0.1) - 2026-12-18

- feat: add read-only MySQL configuration advisor with interval-based diagnostics, tests, and bilingual documentation ([3ce4002](https://github.com/call518/MCP-MySQL-Ops/commit/3ce4002694e9920bd23785a31dec543af878f919))

## [2.0.0](https://github.com/call518/MCP-MySQL-Ops/compare/1.6.2...2.0.0) - 2026-12-18

- test: automate CI test discovery and validate internal Markdown links ([f4f5fae](https://github.com/call518/MCP-MySQL-Ops/commit/f4f5fae4e67d22bbf48d5826f5fffb26c61fdb93))
- feat: expand MySQL monitoring tools, unify cross-version instrumentation, and enhance bilingual documentation ([2ce6083](https://github.com/call518/MCP-MySQL-Ops/commit/2ce60836fe02645a8931d838fb4dfee0cdd2e049))
- test: cover replication failures, sensitive log fields and role expansion ([32de69a](https://github.com/call518/MCP-MySQL-Ops/commit/32de69abc3950646d36e257d8e75e48556a6bf6a))
- docs: align English and Korean tool inventories, access requirements and reporting rules ([e1c2e8c](https://github.com/call518/MCP-MySQL-Ops/commit/e1c2e8cba37557095117b36ce82ca67ca59c4534))
- ci: run diagnostic and status scope tests ([187acc3](https://github.com/call518/MCP-MySQL-Ops/commit/187acc3855866b90062cf9eeb46da59dc3109156))
- fix: check instrumentation on the requested database and preserve lock details ([074395a](https://github.com/call518/MCP-MySQL-Ops/commit/074395a29804dc6324499c4ca372f5767a0211a5))
- feat: compare database size snapshots with get\_storage\_growth ([97f96b2](https://github.com/call518/MCP-MySQL-Ops/commit/97f96b2dd39f283ebeda069ebe7b2f390a57aece))
- test: verify lock owners and waiters under real InnoDB contention ([bf49b11](https://github.com/call518/MCP-MySQL-Ops/commit/bf49b116d6e877c020d2131a0335db6f68297a94))
- feat: explain live statements by connection ID with get\_query\_execution\_plan ([7c6c468](https://github.com/call518/MCP-MySQL-Ops/commit/7c6c468e4be520f6bef36190c0ea990373c50bcb))
- feat: inspect table and view definitions with get\_table\_ddl ([015d3a4](https://github.com/call518/MCP-MySQL-Ops/commit/015d3a4af86061ac76c6686cef542e25a61de9b3))
- feat: add get\_server\_metrics for read-only MySQL diagnostics ([39289dc](https://github.com/call518/MCP-MySQL-Ops/commit/39289dc10b37ff70353bad69bbf0051ff8475532))
- feat: add get\_statement\_cpu for read-only MySQL diagnostics ([0a74e90](https://github.com/call518/MCP-MySQL-Ops/commit/0a74e900fdbceed438916132b5e7a36a0c809ede))
- feat: add get\_server\_health for read-only MySQL diagnostics ([b031175](https://github.com/call518/MCP-MySQL-Ops/commit/b031175ba490b074f1c57b801e83fdb491c283ef))
- feat: add get\_monitoring\_capabilities for read-only MySQL diagnostics ([e7f8c7f](https://github.com/call518/MCP-MySQL-Ops/commit/e7f8c7f871d6de6a7ac65b0f7c5512f28c1291cf))
- feat: add get\_security\_audit for read-only MySQL diagnostics ([4986e35](https://github.com/call518/MCP-MySQL-Ops/commit/4986e35b82cf95278ab4eae1a591ca708a2b10ae))
- feat: add get\_user\_privileges for read-only MySQL diagnostics ([f3ae010](https://github.com/call518/MCP-MySQL-Ops/commit/f3ae0102a49e26975a837e95acb895bf765a1a9f))
- feat: add get\_stored\_objects for read-only MySQL diagnostics ([41a118b](https://github.com/call518/MCP-MySQL-Ops/commit/41a118b8d8bad22283342dd00db324e064c61f1b))
- feat: add get\_partition\_info for read-only MySQL diagnostics ([a48d31d](https://github.com/call518/MCP-MySQL-Ops/commit/a48d31df8e87cafc6578ac70b9b301a4149f7724))
- feat: add get\_statement\_errors for read-only MySQL diagnostics ([0a2a3b4](https://github.com/call518/MCP-MySQL-Ops/commit/0a2a3b4bfdd5f8299e0ae590980cfdd162a05d49))
- feat: add get\_full\_table\_scans for read-only MySQL diagnostics ([0a8ecdb](https://github.com/call518/MCP-MySQL-Ops/commit/0a8ecdbd88a4558b5dcb896e4a142bbe30972538))
- feat: add get\_redundant\_indexes for read-only MySQL diagnostics ([b89e11b](https://github.com/call518/MCP-MySQL-Ops/commit/b89e11bd3f2e653e4223929ec08ad53d23a26df0))
- feat: add get\_unused\_indexes for read-only MySQL diagnostics ([993cfe3](https://github.com/call518/MCP-MySQL-Ops/commit/993cfe362842c585654a949c1faaf45de4f7e48d))
- feat: add get\_tablespace\_info for read-only MySQL diagnostics ([6c09654](https://github.com/call518/MCP-MySQL-Ops/commit/6c09654ac1ec793e37651b12a4226e2715f78168))
- feat: add get\_slow\_log for read-only MySQL diagnostics ([e1c747b](https://github.com/call518/MCP-MySQL-Ops/commit/e1c747b2b909db4a27d8e2bd9aaeddb2a6cc3d3e))
- feat: add get\_error\_log for read-only MySQL diagnostics ([d2e3e03](https://github.com/call518/MCP-MySQL-Ops/commit/d2e3e030077e821177c5683d09bafe792f317939))
- feat: add get\_backup\_readiness for read-only MySQL diagnostics ([6503cbf](https://github.com/call518/MCP-MySQL-Ops/commit/6503cbf864c4df48ac91111f143b2405259bee8a))
- feat: add get\_binary\_logs for read-only MySQL diagnostics ([83f1b1d](https://github.com/call518/MCP-MySQL-Ops/commit/83f1b1d5eaf2802875ae02bde29e2fbce6d89106))
- feat: add get\_gtid\_status for read-only MySQL diagnostics ([e169dca](https://github.com/call518/MCP-MySQL-Ops/commit/e169dca847e3b26a7cc95304ab210ca3bc15449d))
- feat: add get\_group\_replication\_status for read-only MySQL diagnostics ([3dce9f3](https://github.com/call518/MCP-MySQL-Ops/commit/3dce9f3c03ff0deb5d84c6f2e14ccb488eaf2747))
- feat: add get\_replication\_status for read-only MySQL diagnostics ([c3feab0](https://github.com/call518/MCP-MySQL-Ops/commit/c3feab0c5e09cd9ead506759405d0b4abbefc789))
- feat: add get\_memory\_usage for read-only MySQL diagnostics ([8cb7477](https://github.com/call518/MCP-MySQL-Ops/commit/8cb747766e5656566d30cd94934833fa175a895e))
- feat: add get\_file\_io\_stats for read-only MySQL diagnostics ([d9bbfb4](https://github.com/call518/MCP-MySQL-Ops/commit/d9bbfb46b7bba068a9bd753b903139dde8f7cf9e))
- feat: add get\_wait\_events for read-only MySQL diagnostics ([4215850](https://github.com/call518/MCP-MySQL-Ops/commit/4215850d7d7eb8cf27dceab8d96de4b901a50694))
- feat: add get\_connection\_summary for read-only MySQL diagnostics ([92e188b](https://github.com/call518/MCP-MySQL-Ops/commit/92e188bedb6df8ccc306a601f976dd7a6f80822a))
- feat: add get\_innodb\_metrics for read-only MySQL diagnostics ([e5a0a3f](https://github.com/call518/MCP-MySQL-Ops/commit/e5a0a3f9f99dae67b52fc82c48de0a4a8e0988c6))
- feat: add get\_buffer\_pool\_stats for read-only MySQL diagnostics ([377f98d](https://github.com/call518/MCP-MySQL-Ops/commit/377f98d97d54a789df654e6c290f63750c72a1b1))
- feat: add get\_innodb\_status for read-only MySQL diagnostics ([0c47020](https://github.com/call518/MCP-MySQL-Ops/commit/0c47020df0c7d334eca569f63e9d1a50793f9931))
- feat: add get\_metadata\_locks for read-only MySQL diagnostics ([8e4bbf2](https://github.com/call518/MCP-MySQL-Ops/commit/8e4bbf2da8ef6dc8f3d53ce477458db1615abc8c))
- feat: add get\_lock\_waits for read-only MySQL diagnostics ([8aca83a](https://github.com/call518/MCP-MySQL-Ops/commit/8aca83acdac28ba7df904a7ed85a90ca9b9081cc))
- feat: add get\_transactions for read-only MySQL diagnostics ([8090d08](https://github.com/call518/MCP-MySQL-Ops/commit/8090d08ed89f8003ef7e31f00a9154a9b02032c9))
- feat: bound diagnostic queries and report truncation explicitly ([5091c8f](https://github.com/call518/MCP-MySQL-Ops/commit/5091c8ff81c9467cf0064ac2f94bef6779e190c6))
- fix: show observed index fetches and preserve metadata when unavailable ([321b71e](https://github.com/call518/MCP-MySQL-Ops/commit/321b71e602f6f9b72a31758c94c3243b12638ff9))
- fix: scope table I/O statistics and rank by total wait time ([f86a5ea](https://github.com/call518/MCP-MySQL-Ops/commit/f86a5eab1e841ad85dd37b48a6be4fafdd68e5a0))
- fix: filter and rank full statement digests in get\_slow\_queries ([a39505f](https://github.com/call518/MCP-MySQL-Ops/commit/a39505f81b3f892667e4f77448c72b35f3c434d7))
- fix: report waiting and granted locks with correct connection IDs ([e353ceb](https://github.com/call518/MCP-MySQL-Ops/commit/e353cebf878b791b405df8268cb9141f45956d1d))
- fix: select a compatible process list for both connection tools ([644cc99](https://github.com/call518/MCP-MySQL-Ops/commit/644cc99b60c261d31209cb86e3e4bb53bf5eae34))
- fix: report global server status by default and expose session scope ([0ea70fa](https://github.com/call518/MCP-MySQL-Ops/commit/0ea70fa31073f9ca852d43972846f44d7e996bc2))

## [1.6.2](https://github.com/call518/MCP-MySQL-Ops/compare/1.6.1...1.6.2) - 2026-12-14

- fix: read schema info on MySQL 5.7 and remove unused version helpers ([cc0c5cf](https://github.com/call518/MCP-MySQL-Ops/commit/cc0c5cfb0c8c4115c9f8c5042cdfcc43ab5790e8))
- test: run integration tests through ProxySQL for every MySQL version ([33f395f](https://github.com/call518/MCP-MySQL-Ops/commit/33f395f8d257e9f511740af8a32c34c8f241b827))

## [1.6.1](https://github.com/call518/MCP-MySQL-Ops/compare/1.6.0...1.6.1) - 2026-12-14

- fix: enforce read-only access, stop SQL injection, and surface real errors ([db9c9cd](https://github.com/call518/MCP-MySQL-Ops/commit/db9c9cdae9486bfc8acb7049a87189cddca1b533))
- Fix LICENSE ([bd15325](https://github.com/call518/MCP-MySQL-Ops/commit/bd153256064a08a9b33ae0db1364b7d854966311))

## [1.6.0](https://github.com/call518/MCP-MySQL-Ops/compare/1.5.9...1.6.0) - 2026-12-11

- chore(release): add CHANGELOG.md generated from release tags ([1ec48a7](https://github.com/call518/MCP-MySQL-Ops/commit/1ec48a7cc87126effbdd81af4300e7941b8ab6bf))
- chore(release): show each commit's author date in UTC in release notes ([33a4acc](https://github.com/call518/MCP-MySQL-Ops/commit/33a4acc087535c6fd7e1dcb612c3c111fd2a07ec))
- build(deps): bump filelock from 4.2.1 to 4.3.0 ([5ba3a6c](https://github.com/call518/MCP-MySQL-Ops/commit/5ba3a6ce8812c1dfdd01d7c935500aaf8fe93729))

## [1.5.9](https://github.com/call518/MCP-MySQL-Ops/compare/1.5.8...1.5.9) - 2026-12-05

- fix: run streamable-http transport in stateless mode ([c9469f2](https://github.com/call518/MCP-MySQL-Ops/commit/c9469f214558e4d6860652e2f430d1634cd21ac3))
- docker(deps): bump rockylinux from 9.3 to 10.3 ([0d22b0c](https://github.com/call518/MCP-MySQL-Ops/commit/0d22b0c560cbecc55f2763e6eb6e63d528478eba))
- fix(deps): bump dnspython and opentelemetry-api for security alerts ([7dc4834](https://github.com/call518/MCP-MySQL-Ops/commit/7dc4834ad87df1615ad08cd1f5d483c97c0e4e1e))

## [1.5.8](https://github.com/call518/MCP-MySQL-Ops/compare/1.5.7...1.5.8) - 2026-11-13

- Update MCPB Icon and Diskplay Name ([57bd343](https://github.com/call518/MCP-MySQL-Ops/commit/57bd34378c9659b37100e0899d568f6551d0bdc2))
- Update AGENTS.md ([fab6578](https://github.com/call518/MCP-MySQL-Ops/commit/fab6578dfdc213422fc4961e34dc00618b39fdf6))
- Add AGENTS.md ([c26734f](https://github.com/call518/MCP-MySQL-Ops/commit/c26734f241bd73504210c83af506b88d6dbeb411))

## [1.5.7](https://github.com/call518/MCP-MySQL-Ops/compare/1.5.6...1.5.7) - 2026-11-12

- refactor!: replace MCP prompt template with server instructions ([ee01616](https://github.com/call518/MCP-MySQL-Ops/commit/ee016164f92341f2b04be49ef8401076fb233739))
- Update .env.example ([f4df6c8](https://github.com/call518/MCP-MySQL-Ops/commit/f4df6c87ead3d59c29eb50d5666c5fa56d146a11))

## [1.5.6](https://github.com/call518/MCP-MySQL-Ops/compare/1.5.5...1.5.6) - 2026-11-11

- docs: add OpenAI API key step and split OpenWebUI Quick Start setup ([4f8a36d](https://github.com/call518/MCP-MySQL-Ops/commit/4f8a36d8dc24e65de8744dc23ce2318806d69c0f))

## [1.5.5](https://github.com/call518/MCP-MySQL-Ops/compare/1.5.4...1.5.5) - 2026-11-11

- docs: require Chat Completions API type for OpenWebUI Quick Start ([d02ff17](https://github.com/call518/MCP-MySQL-Ops/commit/d02ff17ff6a3e008af565407f4270b7b5b3c722a))

## [1.5.4](https://github.com/call518/MCP-MySQL-Ops/compare/1.5.3...1.5.4) - 2026-11-11

- fix: pin MCPB runtime to Python 3.12 ([7df8f2b](https://github.com/call518/MCP-MySQL-Ops/commit/7df8f2bb20567948e10f1bc1103b5fd8a7e1e42b))

## [1.5.3](https://github.com/call518/MCP-MySQL-Ops/compare/1.5.2...1.5.3) - 2026-11-11

- feat: add MCPB packaging and modernize deployment guides ([3120e72](https://github.com/call518/MCP-MySQL-Ops/commit/3120e72dff34ead35eae3ba427cddd5c54676b7f))
- ci(deps): bump dnspython from 2.8.0 to 2.9.0 ([d6cec2a](https://github.com/call518/MCP-MySQL-Ops/commit/d6cec2ac2a1483583f70134535af18241f895a8d))
- ci(deps): bump authlib from 1.6.12 to 1.9.1 ([5029d0b](https://github.com/call518/MCP-MySQL-Ops/commit/5029d0bf82f8f085799cde1aa74c0ad0ae0a852d))

## [1.5.2](https://github.com/call518/MCP-MySQL-Ops/compare/1.5.1...1.5.2) - 2026-10-25

- fix(deps): update setuptools to 84.1.0 to address security vulnerability ([74daeeb](https://github.com/call518/MCP-MySQL-Ops/commit/74daeeb7054d763d99900d79633782a1fbd3024f))
- ci(deps): bump fastmcp from 3.2.0 to 3.4.10 ([e953077](https://github.com/call518/MCP-MySQL-Ops/commit/e953077b7b10baea237e1e4a2fd7cc233fb775ca))
- ci(deps): bump opentelemetry-api from 1.40.0 to 1.45.1 ([d5acee9](https://github.com/call518/MCP-MySQL-Ops/commit/d5acee980849c7804724f0cfa0d1230edf079fc2))
- ci(deps): bump certifi from 2025.8.3 to 2026.10.19 ([ee79c95](https://github.com/call518/MCP-MySQL-Ops/commit/ee79c95f45f7123d688de468dc4b57729bb3c134))

## [1.5.1](https://github.com/call518/MCP-MySQL-Ops/compare/1.5.0...1.5.1) - 2026-10-25

- ci(deps): bump virtualenv from 21.7.13 to 21.14.13 ([7417aab](https://github.com/call518/MCP-MySQL-Ops/commit/7417aab92f7afb23324e95b31fdaa051a00aeff5))
- ci(deps): bump filelock from 3.29.0 to 4.2.1 ([067bcb2](https://github.com/call518/MCP-MySQL-Ops/commit/067bcb2cc8c8eb379fb489e9e528f579fd215ecb))

## [1.5.0](https://github.com/call518/MCP-MySQL-Ops/compare/1.4.9...1.5.0) - 2026-10-24

- refactor(release): simplify publication for numeric dotted tags ([d42eca7](https://github.com/call518/MCP-MySQL-Ops/commit/d42eca7a81d163eed501908bb06ff9302df226d4))
- ci(deps): bump mcp from 1.28.1 to 1.30.0 ([6b93ccc](https://github.com/call518/MCP-MySQL-Ops/commit/6b93ccc253b77ff61dc9c9a29ee82d7202e3e2b8))

## [1.4.9](https://github.com/call518/MCP-MySQL-Ops/compare/1.4.8...1.4.9) - 2026-10-24

- feat(ci): publish GitHub Releases after tag-based package deployment ([4fc3359](https://github.com/call518/MCP-MySQL-Ops/commit/4fc33598b8570703279ce87c75e60f79c88080aa))

## [1.4.8](https://github.com/call518/MCP-MySQL-Ops/compare/1.4.7...1.4.8) - 2026-10-09

- ci(deps): bump virtualenv from 21.2.4 to 21.7.13 ([9995376](https://github.com/call518/MCP-MySQL-Ops/commit/99953769b7c51183a1f3cda82fad0baac51130f9))
- ci(deps): bump urllib3 from 2.7.0 to 2.8.0 ([df8c434](https://github.com/call518/MCP-MySQL-Ops/commit/df8c434663b22ca718837f6eeeb513399ea83cce))
- ci(deps): bump pyjwt from 2.13.0 to 2.15.0 ([3638d82](https://github.com/call518/MCP-MySQL-Ops/commit/3638d82071be61f81c722c4f3e16113c4978ce40))
- ci(deps): bump anyio from 4.11.0 to 4.14.2 ([bc3282a](https://github.com/call518/MCP-MySQL-Ops/commit/bc3282aa41a13e6e3adccca581480ec508267827))
- Fix DeepWiki Badge Image ([b20cf01](https://github.com/call518/MCP-MySQL-Ops/commit/b20cf01e4400e3dbc18fa32a3da268b591ed7156))

## [1.4.7](https://github.com/call518/MCP-MySQL-Ops/compare/1.4.6...1.4.7) - 2026-09-14

- fix: bump setuptools to resolve Dependabot alert ([ad902c7](https://github.com/call518/MCP-MySQL-Ops/commit/ad902c77c6dddfbf5d938fce82e7ddd4d258ebee))
- ci(deps): bump cryptography from 48.0.1 to 50.0.0 ([6768325](https://github.com/call518/MCP-MySQL-Ops/commit/676832502872711b3784d4d70bf631834be7c484))
- ci(deps): bump actions/setup-python from 6 to 7 ([35d3995](https://github.com/call518/MCP-MySQL-Ops/commit/35d39956c36b241103fd31b5862853d73d02c019))
- ci(deps): bump mcp from 1.26.0 to 1.28.1 ([17ad066](https://github.com/call518/MCP-MySQL-Ops/commit/17ad066c95df618f3df7a9be02b01b5fe87055a0))

## [1.4.6](https://github.com/call518/MCP-MySQL-Ops/compare/1.4.5...1.4.6) - 2026-07-04

- ci(deps): bump actions/checkout from 6 to 7 ([c545b7e](https://github.com/call518/MCP-MySQL-Ops/commit/c545b7e9a7b2bceef60354c9325404b5446645e9))
- Bump starlette from 0.49.1 to 1.3.1 ([3e6288a](https://github.com/call518/MCP-MySQL-Ops/commit/3e6288a065b5adb5028c87dd5f9e4a43c1af8b1c))
- Bump cryptography from 46.0.7 to 48.0.1 ([7c9fb70](https://github.com/call518/MCP-MySQL-Ops/commit/7c9fb70b01b3e16bfd66205120b839bc7803503a))
- Bump python-multipart from 0.0.26 to 0.0.31 ([ba6dbe7](https://github.com/call518/MCP-MySQL-Ops/commit/ba6dbe71feff678aa31fb6dba3682aba609db2c7))
- Bump pyjwt from 2.12.1 to 2.13.0 ([cf4810a](https://github.com/call518/MCP-MySQL-Ops/commit/cf4810a160d4a5f72347e30ab434cb74f3cf3415))
- Bump idna from 3.10 to 3.15 ([63063c9](https://github.com/call518/MCP-MySQL-Ops/commit/63063c98b343d400a77c13f02b36ad60209c40f5))
- Bump authlib from 1.6.11 to 1.6.12 ([ae01135](https://github.com/call518/MCP-MySQL-Ops/commit/ae01135b0fcaf626cf926da961192bf03db2fbf5))
- Bump urllib3 from 2.6.3 to 2.7.0 ([699979d](https://github.com/call518/MCP-MySQL-Ops/commit/699979dff10c3332e20f8e93fc5ff6c354d188b8))

## [1.4.5](https://github.com/call518/MCP-MySQL-Ops/compare/1.4.4...1.4.5) - 2026-04-30

- Update versioning scheme in pyproject.toml for setuptools\_scm configuration ([a4edfe4](https://github.com/call518/MCP-MySQL-Ops/commit/a4edfe410ae2eed33ebabcb06f190fdb62546f06))
- Remove smithery badge from README.md ([2f5836e](https://github.com/call518/MCP-MySQL-Ops/commit/2f5836e97b556c664582a0769ec9e304878a5570))
- Remove mcp dependency from pyproject.toml ([c67faeb](https://github.com/call518/MCP-MySQL-Ops/commit/c67faebe9da88837221ff783a27c086ee34e3b28))

## [1.4.4](https://github.com/call518/MCP-MySQL-Ops/compare/1.4.3...1.4.4) - 2026-04-27

- Update MySQL version support to 5.7.9+ across documentation and codebase ([a2af81f](https://github.com/call518/MCP-MySQL-Ops/commit/a2af81fbb4896a77dc20b4d877e29c34b7bc1733))
- Update dependencies in pyproject.toml and uv.lock to include pre-commit and related packages ([aa8859d](https://github.com/call518/MCP-MySQL-Ops/commit/aa8859daf38023cce9e0c7bfc02bcfe3f04aaeea))
- Add Test-Suite :: CI workflow and comprehensive test suite for MySQL operations ([6e0fde1](https://github.com/call518/MCP-MySQL-Ops/commit/6e0fde1e3fc053f020596f0f700cb8c8a99b41c4))

## [1.4.3](https://github.com/call518/MCP-MySQL-Ops/compare/1.4.2...1.4.3) - 2026-04-25

- Refactor PyPI publish workflow and update dependencies in pyproject.toml and uv.lock ([b2d1f28](https://github.com/call518/MCP-MySQL-Ops/commit/b2d1f289440f697c420006874d7ad13b12c4e393))

## [1.4.2](https://github.com/call518/MCP-MySQL-Ops/compare/1.4.1...1.4.2) - 2026-04-23

- Bump python-dotenv from 1.1.1 to 1.2.2 ([4ca3799](https://github.com/call518/MCP-MySQL-Ops/commit/4ca3799ac0ab483e39f548e955a8499a78ba3333))

## [1.4.1](https://github.com/call518/MCP-MySQL-Ops/compare/1.4.0...1.4.1) - 2026-04-17

- Bump authlib from 1.6.9 to 1.6.11 ([2b35bbd](https://github.com/call518/MCP-MySQL-Ops/commit/2b35bbd72a41d558c7478d408ea4738d2ae1a67b))
- Bump python-multipart from 0.0.22 to 0.0.26 ([531ffcb](https://github.com/call518/MCP-MySQL-Ops/commit/531ffcb5634565c977445d3ace0058124cf954a8))

## [1.4.0](https://github.com/call518/MCP-MySQL-Ops/compare/1.3.9...1.4.0) - 2026-04-14

- Bump pytest from 8.4.2 to 9.0.3 ([b5665fc](https://github.com/call518/MCP-MySQL-Ops/commit/b5665fccfc9b8fa3928b20e3e5ab660acbc95f80))
- Bump cryptography from 46.0.5 to 46.0.7 ([08cc6fd](https://github.com/call518/MCP-MySQL-Ops/commit/08cc6fd25b127f35c9d22a9838943c48a4e081cc))
- Bump fastmcp from 2.14.2 to 3.2.0 ([16c1301](https://github.com/call518/MCP-MySQL-Ops/commit/16c13013df138b8131e11854ecbcae81288302c0))
- Bump pygments from 2.19.2 to 2.20.0 ([20780d1](https://github.com/call518/MCP-MySQL-Ops/commit/20780d1a5aa899522e866491a166efe66caa26d8))
- Bump requests from 2.32.5 to 2.33.0 ([283e102](https://github.com/call518/MCP-MySQL-Ops/commit/283e102b349de602cc7cae8725257114bfc2df63))

## [1.3.9](https://github.com/call518/MCP-MySQL-Ops/compare/1.3.8...1.3.9) - 2026-03-18

- Bump authlib from 1.6.7 to 1.6.9 ([01d687b](https://github.com/call518/MCP-MySQL-Ops/commit/01d687b95b30d659e1a02753c3ef27943d4d77d1))
- Bump fastmcp from 2.14.0 to 2.14.2 ([2be721a](https://github.com/call518/MCP-MySQL-Ops/commit/2be721aab7eac674734cbb47ad1a1ee011cce67a))

## [1.3.8](https://github.com/call518/MCP-MySQL-Ops/compare/1.3.7...1.3.8) - 2026-03-15

- Bump aiomysql from 0.2.0 to 0.3.0 ([86e5439](https://github.com/call518/MCP-MySQL-Ops/commit/86e5439f225a48d97adf4a50c33375143d5a514f))
- Bump starlette from 0.48.0 to 0.49.1 ([c3ef73a](https://github.com/call518/MCP-MySQL-Ops/commit/c3ef73a72b68cabe31ef03d25abb4213007b6c8d))
- Bump python-multipart from 0.0.20 to 0.0.22 ([bd689ed](https://github.com/call518/MCP-MySQL-Ops/commit/bd689edf801956e894e83673aaa62b116f144c49))
- Bump fastmcp from 2.12.3 to 2.14.0 ([e847772](https://github.com/call518/MCP-MySQL-Ops/commit/e8477726cd588491ff5e80e64475a5c9921baf18))
- Bump cryptography from 46.0.1 to 46.0.5 ([a66c4a2](https://github.com/call518/MCP-MySQL-Ops/commit/a66c4a2e76aa9a6538f1d305f8449bcc132bd9da))
- Bump authlib from 1.6.4 to 1.6.7 ([ff1698d](https://github.com/call518/MCP-MySQL-Ops/commit/ff1698d69b3b84a946370dd8e1804321782fd3ab))
- Bump urllib3 from 2.5.0 to 2.6.3 ([bd3aca2](https://github.com/call518/MCP-MySQL-Ops/commit/bd3aca24dc68d7facb8a660df58cedd7cd85688d))

## [1.3.7](https://github.com/call518/MCP-MySQL-Ops/compare/1.3.6...1.3.7) - 2026-03-09

- ci(deps): bump actions/download-artifact from 7 to 8 ([8f1ba0a](https://github.com/call518/MCP-MySQL-Ops/commit/8f1ba0a74294c6816ef8de5794a5964d608073fa))
- ci(deps): bump actions/upload-artifact from 6 to 7 ([7a89ec2](https://github.com/call518/MCP-MySQL-Ops/commit/7a89ec286d87c159403f97c165c48c080f90fe87))
- fix(.gitignore): add \*.swp to ignore list for swap files ([e7b7d4e](https://github.com/call518/MCP-MySQL-Ops/commit/e7b7d4ee71064d56d9ef02f95462d4b0e38cc247))

## [1.3.6](https://github.com/call518/MCP-MySQL-Ops/compare/1.3.5...1.3.6) - 2026-02-25

- refactor(auth): streamline authentication setup and improve command-line options in mcp\_main.py ([cd7e4a9](https://github.com/call518/MCP-MySQL-Ops/commit/cd7e4a9b5c838c4c999858e49524c4a2b419e263))

## [1.3.5](https://github.com/call518/MCP-MySQL-Ops/compare/1.3.4...1.3.5) - 2026-02-12

- feat(pre-commit): add gitleaks configuration for secret scanning ([6325366](https://github.com/call518/MCP-MySQL-Ops/commit/632536623a87865ed8668ce1a832ad9ad19bb462))

## [1.3.4](https://github.com/call518/MCP-MySQL-Ops/compare/1.3.3...1.3.4) - 2026-01-27

- docs: update README with OpenWebUI v0.6.22 configuration note; update docker-compose to use OpenWebUI v0.7.2 ([29c254f](https://github.com/call518/MCP-MySQL-Ops/commit/29c254f8b9169ec90ef089105bb278f6d22f5772))

## [1.3.3](https://github.com/call518/MCP-MySQL-Ops/compare/1.3.2...1.3.3) - 2026-01-27

- fix(docker): streamline image build and tagging process in build scripts ([247dacf](https://github.com/call518/MCP-MySQL-Ops/commit/247dacfa420916c5a2917ccf7cfa30b0d71569cb))

## [1.3.2](https://github.com/call518/MCP-MySQL-Ops/compare/1.3.1...1.3.2) - 2025-12-16

- ci(deps): bump actions/download-artifact from 6 to 7 ([3a08362](https://github.com/call518/MCP-MySQL-Ops/commit/3a083625de4068987c126119de9615a392ec1e91))
- ci(deps): bump actions/upload-artifact from 5 to 6 ([78dd0dd](https://github.com/call518/MCP-MySQL-Ops/commit/78dd0dd66cfb91d63875b970e42716ff38f45cd2))
- ci(deps): bump actions/checkout from 5 to 6 ([0ac3592](https://github.com/call518/MCP-MySQL-Ops/commit/0ac35922a70e42af1974f0ee834916e0c406843d))
- Add Buy Me a Coffee funding option ([7cdba79](https://github.com/call518/MCP-MySQL-Ops/commit/7cdba7949e74ce443a40fe7b38aecef540745e98))

## [1.3.1](https://github.com/call518/MCP-MySQL-Ops/compare/1.3.0...1.3.1) - 2025-10-27

- ci(deps): bump actions/upload-artifact from 4 to 5 ([2aefcbf](https://github.com/call518/MCP-MySQL-Ops/commit/2aefcbf4bf43f232436daf530470093490abe313))
- ci(deps): bump actions/download-artifact from 5 to 6 ([d35e22d](https://github.com/call518/MCP-MySQL-Ops/commit/d35e22da8948e496e4e207bd410ea50814bd057b))

## [1.3.0](https://github.com/call518/MCP-MySQL-Ops/compare/1.2.2...1.3.0) - 2025-10-04

- Update Name of MCP-Server ([b0ea8da](https://github.com/call518/MCP-MySQL-Ops/commit/b0ea8daf0b4896ddb2f99e80db862bca829682cc))

## [1.2.2](https://github.com/call518/MCP-MySQL-Ops/compare/1.2.1...1.2.2) - 2025-10-04

- OpenWebUI 도커이미지 버전 고정 :  main -\> 0.6.22 ([2877f41](https://github.com/call518/MCP-MySQL-Ops/commit/2877f41ca19bc7a4e27ad8a00b383880e0e033f1))
- Update README.md - Adding Custom Tools ([f6b4497](https://github.com/call518/MCP-MySQL-Ops/commit/f6b44977727542a2ddf8545b9c957a0a086b5dc8))
- Update README.md - Adding Custom Tools ([33589f2](https://github.com/call518/MCP-MySQL-Ops/commit/33589f2348ba796a4533157c35577af3d4874d55))
- Update Badges ([e8e62b7](https://github.com/call518/MCP-MySQL-Ops/commit/e8e62b70855bc91c0bff2978ff517749e2621914))
- Update Badges ([c2ec1f7](https://github.com/call518/MCP-MySQL-Ops/commit/c2ec1f7eb974c913b0de78ffae5b41c3e03cb1f5))
- Update Badges ([78f7159](https://github.com/call518/MCP-MySQL-Ops/commit/78f71597fbe540b42b26006719ddd35882600d3e))
- Update Badges ([aa68b60](https://github.com/call518/MCP-MySQL-Ops/commit/aa68b60e2db91ff5cc04ed4475e95bd1a5ef3c14))
- Add PyPi Badges ([31dfaf3](https://github.com/call518/MCP-MySQL-Ops/commit/31dfaf316675d34e8b94d22c1beced735b330e7d))

## [1.2.1](https://github.com/call518/MCP-MySQL-Ops/compare/1.2.0...1.2.1) - 2025-09-24

- Remove Smithery.ai ([9a1831b](https://github.com/call518/MCP-MySQL-Ops/commit/9a1831ba2525e79d5e3d91b1538adb1acf6cab0b))
- Remove Smithery.ai ([a811777](https://github.com/call518/MCP-MySQL-Ops/commit/a811777bb3743b50c3090cc54ec42fb728a648a6))
- Smithery 배포시 환경변수 추가 테스트 ([da6c676](https://github.com/call518/MCP-MySQL-Ops/commit/da6c676283134e3198be6e688a1970d1e11b6432))

## [1.2.0](https://github.com/call518/MCP-MySQL-Ops/compare/1.1.9...1.2.0) - 2025-09-24

- Update smithery.yaml ([e7b81cc](https://github.com/call518/MCP-MySQL-Ops/commit/e7b81cc04af16e463cc26dbfb165c34c47072ff7))

## [1.1.9](https://github.com/call518/MCP-MySQL-Ops/compare/1.1.8...1.1.9) - 2025-09-24

- Smithery.ai 배치 추가 ([3b3a684](https://github.com/call518/MCP-MySQL-Ops/commit/3b3a6842c1364ddb17f1fa95bdbbc21e1c6d982f))

## [1.1.8](https://github.com/call518/MCP-MySQL-Ops/compare/1.1.7...1.1.8) - 2025-09-24

- Update Smithery.ai ([527557c](https://github.com/call518/MCP-MySQL-Ops/commit/527557cb9084e6d8e2ac8e494d62c64aeb10dda7))

## [1.1.7](https://github.com/call518/MCP-MySQL-Ops/compare/1.1.6...1.1.7) - 2025-09-24

- Update uv.lock ([8e5e89a](https://github.com/call518/MCP-MySQL-Ops/commit/8e5e89ae0d081a20e0efc3cc64f20258962067bf))

## [1.1.6](https://github.com/call518/MCP-MySQL-Ops/compare/1.1.5...1.1.6) - 2025-09-24

- Python 버전 번경(3.11 - \> 3.12)에 따른 코드 및 도커 이미지 업데이트 ([9f070f8](https://github.com/call518/MCP-MySQL-Ops/commit/9f070f887cda77abeb1a7ca5aa79f927c3b45a50))

## [1.1.5](https://github.com/call518/MCP-MySQL-Ops/compare/1.1.4...1.1.5) - 2025-09-24

- Python 버전 번경(3.110- \> 3.12)에 따른 코드 및 도커 이미지 업데이트 ([8f4057b](https://github.com/call518/MCP-MySQL-Ops/commit/8f4057b51cae55aa6283d895c44b2eb706cb1b54))

## [1.1.4](https://github.com/call518/MCP-MySQL-Ops/compare/1.1.3...1.1.4) - 2025-09-24

- Python 버전 번경(3.110- \> 3.12)에 따른 코드 및 도커 이미지 업데이트 ([745c111](https://github.com/call518/MCP-MySQL-Ops/commit/745c111fa201cc03a972ecd03a743e2acf11b055))

## [1.1.3](https://github.com/call518/MCP-MySQL-Ops/compare/1.1.2...1.1.3) - 2025-09-23

- Update MCP\_LOG\_LEVEL: DEBUG -\> INFO ([89e5423](https://github.com/call518/MCP-MySQL-Ops/commit/89e54236a80068aca0d080bfa695c42d49991f3c))

## [1.1.2](https://github.com/call518/MCP-MySQL-Ops/compare/1.1.1...1.1.2) - 2025-09-23

- Update for Smithery.ai ([b37e69b](https://github.com/call518/MCP-MySQL-Ops/commit/b37e69b198e186a9dbbfc3a5ab5f7967e658f16c))

## [1.1.1](https://github.com/call518/MCP-MySQL-Ops/compare/1.1.0...1.1.1) - 2025-09-23

- Update for Smithery.ai ([c1d8a07](https://github.com/call518/MCP-MySQL-Ops/commit/c1d8a07a66fe93e3df857e9405b0999c72e6873f))
- Update functions name: refresh\_mysql\_config() --\> refresh\_configs() ([dbd6f4f](https://github.com/call518/MCP-MySQL-Ops/commit/dbd6f4f4b3b018955b71e580466ec527bf99a827))

## [1.1.0](https://github.com/call518/MCP-MySQL-Ops/compare/1.0.9...1.1.0) - 2025-09-23

- Upgrade Python Runtime Version : 3.11 --\> 3.12 ([46eb8cb](https://github.com/call518/MCP-MySQL-Ops/commit/46eb8cb892bcdeb4e5a01f51ab9b679801bc50ea))
- Revert "Testing Smithery.ai Deploying" ([0fdaf84](https://github.com/call518/MCP-MySQL-Ops/commit/0fdaf84948b9120ed4e5c981c709e1c0a62af31d))
- Revert "Testing Smithery.ai Deploying" ([4c1f9b2](https://github.com/call518/MCP-MySQL-Ops/commit/4c1f9b2fffe5950294ada5ba894335bd9aad5c8d))
- Revert "Testing Smithery.ai Deploying" ([8ee0a49](https://github.com/call518/MCP-MySQL-Ops/commit/8ee0a49aef0f9a0d7ae3d598034d5c1fdec53d13))
- Testing Smithery.ai Deploying ([3bc6c83](https://github.com/call518/MCP-MySQL-Ops/commit/3bc6c838689f4d4f0339c865befb20e549367954))
- Testing Smithery.ai Deploying ([cb6fe0c](https://github.com/call518/MCP-MySQL-Ops/commit/cb6fe0c84d931456fb6e1e71252c0da6d370ecfe))
- Testing Smithery.ai Deploying ([a50909f](https://github.com/call518/MCP-MySQL-Ops/commit/a50909f937fd8696fc682792cceccd68f6f136cc))

## [1.0.9](https://github.com/call518/MCP-MySQL-Ops/compare/1.0.8...1.0.9) - 2025-09-20

- Update docerk-compose : Add "env\_file: .env" ([003fe9f](https://github.com/call518/MCP-MySQL-Ops/commit/003fe9f2b5c0e045510b5b1f9d7b313cb03a3c1a))

## [1.0.8](https://github.com/call518/MCP-MySQL-Ops/compare/1.0.7...1.0.8) - 2025-09-19

- scripts/mcp-server-docker-cmd.sh 환경변수 출력 업데이트 ([26af487](https://github.com/call518/MCP-MySQL-Ops/commit/26af487adb580aa822e8c1e34d9c6b96b8efb95f))
- Update README.md ([ef9e828](https://github.com/call518/MCP-MySQL-Ops/commit/ef9e82811b6d4b9f746d06fd67ed78904dbdbb54))

## [1.0.7](https://github.com/call518/MCP-MySQL-Ops/compare/1.0.6...1.0.7) - 2025-09-17

- Update docker-compose\* - Add healthcheck ([4c04a38](https://github.com/call518/MCP-MySQL-Ops/commit/4c04a3821cf5c7893cbc7e6ec294435c8c13b864))

## [1.0.6](https://github.com/call518/MCP-MySQL-Ops/compare/1.0.5...1.0.6) - 2025-09-17

- Update docker-compose\* - Add healthcheck ([9b36d25](https://github.com/call518/MCP-MySQL-Ops/commit/9b36d25864ea784ae36f42a7564e3b3145aede68))

## [1.0.5](https://github.com/call518/MCP-MySQL-Ops/compare/1.0.4...1.0.5) - 2025-09-13

- Enable host.docker.internal ([3c6af4a](https://github.com/call518/MCP-MySQL-Ops/commit/3c6af4aa9a45275315527fb74c1d4500f6a30a52))

## [1.0.4](https://github.com/call518/MCP-MySQL-Ops/compare/1.0.3...1.0.4) - 2025-09-08

- Add Flow Diagram of Quickstart ([dcf29c2](https://github.com/call518/MCP-MySQL-Ops/commit/dcf29c26176b7511f2d2dccfbb2484d719334363))
- Revert "Testing - smithery.ai" ([06f54ba](https://github.com/call518/MCP-MySQL-Ops/commit/06f54bae9a0794d2c5ba4dd2e58efb84ff3082be))
- Testing - smithery.ai ([a610c11](https://github.com/call518/MCP-MySQL-Ops/commit/a610c11bdb3acb63df8bb0e9b16326d09823d1e2))

## [1.0.3](https://github.com/call518/MCP-MySQL-Ops/compare/1.0.2...1.0.3) - 2025-09-08

- Revert to 9a0da8e29237afe207b1734039339ca94158352b (Merge pull request #2 from call518/dependabot/github\_actions/actions/setup-python-6) ([7701e3b](https://github.com/call518/MCP-MySQL-Ops/commit/7701e3b798a2b41ce3998d062314c42d662ba47e))
- Add SSE mode to FastMCP ([ebc5584](https://github.com/call518/MCP-MySQL-Ops/commit/ebc55847fab3b3d7c7edfd5892097da7cb61668c))
- Add SSE mode to FastMCP ([84cf0a3](https://github.com/call518/MCP-MySQL-Ops/commit/84cf0a321dc84e0c8803e15a4688858fb5a55b20))
- Test Commit for Smithery.ai ([4d1f821](https://github.com/call518/MCP-MySQL-Ops/commit/4d1f8210f108d3a495fa845b80565eb78d34200a))
- ci(deps): bump actions/setup-python from 5 to 6 ([73a6a31](https://github.com/call518/MCP-MySQL-Ops/commit/73a6a31d192a7802c760ad4af7e696196524f35c))

## [1.0.2](https://github.com/call518/MCP-MySQL-Ops/compare/1.0.1...1.0.2) - 2025-09-07

- Enhance authentication configuration and update scripts for MCP Inspector ([1ec65c5](https://github.com/call518/MCP-MySQL-Ops/commit/1ec65c5635321e0a5263d040455f2da1ff3b9dec))

## [1.0.1](https://github.com/call518/MCP-MySQL-Ops/compare/1.0.0...1.0.1) - 2025-09-07

- Add FASTMCP\_TYPE environment variable to MCP Inspector launch script ([ad7aed0](https://github.com/call518/MCP-MySQL-Ops/commit/ad7aed057996616e8cb9cd2f579e22fda284bec8))
- Remove deprecated scripts and add new versions for MCP Inspector functionality ([a1020bf](https://github.com/call518/MCP-MySQL-Ops/commit/a1020bf004d774838ecb48d07cc197b4d8ad4db0))

## [1.0.0](https://github.com/call518/MCP-MySQL-Ops/compare/0.0.8...1.0.0) - 2025-09-07

- Add Feature - Bearer Auth Token to MCP-Server ([3c7f649](https://github.com/call518/MCP-MySQL-Ops/commit/3c7f649c17f0f30f61e0abae9c7b604ac4dc38ec))

## [0.0.8](https://github.com/call518/MCP-MySQL-Ops/compare/0.0.7...0.0.8) - 2025-09-07

- Add local development instructions and update scripts for MCP server ([b34bf2a](https://github.com/call518/MCP-MySQL-Ops/commit/b34bf2a82b4e70f4ce695a5142d1cd3088ab251d))
- Remove unnecessary environment variables from mcp-server service in docker-compose.yml ([ef96dea](https://github.com/call518/MCP-MySQL-Ops/commit/ef96deab397eb1fcf832172634b507373aa8953f))

## [0.0.7](https://github.com/call518/MCP-MySQL-Ops/compare/0.0.6...0.0.7) - 2025-09-06

- Update server port configuration from 8080 to 8000 in multiple files ([4a5a4e5](https://github.com/call518/MCP-MySQL-Ops/commit/4a5a4e525c87d8cc1fea3dfe9365b22c48abeb2c))
- Add remote theme and plugins to config ([cb07272](https://github.com/call518/MCP-MySQL-Ops/commit/cb0727222af9e1418744bc0fd16ae97c995fa13d))
- Add Google Analytics tracking code ([d3bb276](https://github.com/call518/MCP-MySQL-Ops/commit/d3bb276d641e6eee186f6cd6d107b13021aadce2))
- Update README.md ([add7a8f](https://github.com/call518/MCP-MySQL-Ops/commit/add7a8f19e209631f7e5a10eb3a574ea4e280637))

## [0.0.6](https://github.com/call518/MCP-MySQL-Ops/compare/0.0.5...0.0.6) - 2025-08-26

- BUGFIX  .env 환경변수 순환참조 버그 해결 ([51a4374](https://github.com/call518/MCP-MySQL-Ops/commit/51a43748582cee0b37e8a4b8505f4775b2836c02))

## [0.0.5](https://github.com/call518/MCP-MySQL-Ops/compare/0.0.4...0.0.5) - 2025-08-26

- Update README.md to correct section numbering and adjust initialization wait time for OpenWebUI ([96b8c51](https://github.com/call518/MCP-MySQL-Ops/commit/96b8c5177c179af5f87cdc6d481af84f7d449281))

## [0.0.4](https://github.com/call518/MCP-MySQL-Ops/compare/0.0.3...0.0.4) - 2025-08-26

- Fix formatting issues in CONTRIBUTING.md and README.md by replacing placeholder characters with appropriate emojis for clarity and consistency. ([a86279c](https://github.com/call518/MCP-MySQL-Ops/commit/a86279c71b413b063ed273ec2c761710cec9493f))
- Update ([e46bb80](https://github.com/call518/MCP-MySQL-Ops/commit/e46bb80da099073653ad7cdd937c293670baadb2))

## [0.0.3](https://github.com/call518/MCP-MySQL-Ops/compare/0.0.2...0.0.3) - 2025-08-26

- Implement code changes to enhance functionality and improve performance ([e7a495b](https://github.com/call518/MCP-MySQL-Ops/commit/e7a495b630e34b98ae6d4eff882cc22888e70135))

## [0.0.2](https://github.com/call518/MCP-MySQL-Ops/compare/0.0.1...0.0.2) - 2025-08-26

- Add Screenshots for Claude-Desktop ([4cff556](https://github.com/call518/MCP-MySQL-Ops/commit/4cff556527f2d5d75dab2a407a5ab445c992fecb))
- Remove redundant sections and improve clarity in README.md Generated by Copilot Related issue: #123 Related PR: #456 Affected files: README.md Summary: Cleaned up the README.md by removing unnecessary sections and enhancing the overall structure for better readability. ([2e78d82](https://github.com/call518/MCP-MySQL-Ops/commit/2e78d82ccdf49edfcc9d7ed875922023e655f5aa))

## [0.0.1](https://github.com/call518/MCP-MySQL-Ops/commits/0.0.1) - 2025-08-26

- Refactor MySQL configuration in .env.example and README.md for clarity and consistency ([dfa575f](https://github.com/call518/MCP-MySQL-Ops/commit/dfa575f884449252894ca752cd5dec3b6cdfb2bc))
- Update .env.example for logging level and database configuration ([b3683b5](https://github.com/call518/MCP-MySQL-Ops/commit/b3683b558f890ebc2ebeed2233b4bd43fd2b589c))
- Refactor code structure for improved readability and maintainability ([a949634](https://github.com/call518/MCP-MySQL-Ops/commit/a9496346de35e2f10704214ef5b3dfdab28c5d3a))
- first commit ([39ccf7c](https://github.com/call518/MCP-MySQL-Ops/commit/39ccf7c1597ed42e1848cef3d53ffe34f6a95557))
