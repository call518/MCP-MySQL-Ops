# Development and Release Guide

[Back to README](../README.md) · [한국어](development.ko.md)

## Local checks

```bash
uv sync --extra dev
uv run pytest -q
for script in scripts/*.sh; do bash -n "$script" || exit 1; done
python -m json.tool mcpb/manifest.json
python -m json.tool mcp-config.json.http
```

Run `uv run pytest -m "not integration" -ra` for unit tests and
`uv run pytest -m integration -ra` for integration tests. Both CI jobs
discover the entire suite. Tests requesting `docker_compose_mysql` directly
or via another fixture are marked automatically. Use `@pytest.mark.integration`
for other integration tests. No CI file list needs updating.

The unit suite uses Git to find tracked and unignored new Markdown files.
It checks local Markdown links, images, heading fragments and explicit HTML
anchors, including links in tables. It skips external URLs and code examples.
Run `uv run pytest tests/test_markdown_links.py -q` for this check alone.

Integration tests start dedicated MySQL 5.7, 8.0, and 8.4 containers and a
ProxySQL 3.0 container in front of each, then run the tools both directly and
through ProxySQL. Docker must be available to run them. To start the same
stack by hand:

```bash
docker compose -f tests/docker/docker-compose.test.yml \
  -f tests/docker/docker-compose.proxysql.yml up -d --wait
```

The Compose project is `test-mcp-mysql-ops`. Run `uv run pytest -q` with this
stack running to reuse it. Check the [effective settings](configuration.md#mysql-compatibility)
with the two tests in `tests/test_operations.py` named `test_shared_monitoring_config`
and `test_instrumented_events`. The test stack uses host ports 3357, 3380, 3384
and 6357, 6380, 6384. A manually started stack stays up until you stop it.

```bash
docker compose -f tests/docker/docker-compose.test.yml \
  -f tests/docker/docker-compose.proxysql.yml down
```

## Build an MCPB locally

```bash
scripts/build-mcpb.sh 0.0.0 /tmp/mcp-mysql-ops-mcpb-check
unzip -l /tmp/mcp-mysql-ops-mcpb-check/mcp-mysql-ops-0.0.0.mcpb
```

The script includes the entry point, manifest, icon, package metadata, lockfile,
README, license, and `src/mcp_mysql_ops` package. It does not pack `.env`,
local MCP configuration, tests, caches, or Git metadata.

The manifest selects Python 3.12 explicitly. Allowing `uv` to select Python
3.15 currently fails because a locked PyO3 dependency supports up to Python
3.14.

## Build the Docker images

```bash
docker build -f Dockerfile.MCP-Server -t mcp-mysql-ops-server:check .
docker build -f Dockerfile.MCPO-Proxy -t mcp-mysql-ops-mcpo:check .
```

The MCP Server image exports its dependency set from `uv.lock` with
`uv==0.7.20`; project source is mounted by Compose. The MCPO image is a separate
compatibility proxy pinned to `mcpo==0.0.20`, `mcp==1.30.0`, and
`fastapi==0.128.0` and does not install this project's runtime dependencies.

## Release flow

A canonical tag such as `v1.0.1` triggers:

1. release automation tests;
2. wheel and source distribution build and version verification;
3. MCPB validation and packaging;
4. TestPyPI and PyPI trusted publication;
5. GitHub Release creation with the MCPB attached.

The release job rejects missing assets, moved tags, duplicate releases, and
distribution versions that do not match the tag. Prerelease tags such as
`v1.1.0rc1` create prerelease GitHub Releases.

Creating a tag or release is a separate, explicitly approved Git operation;
the build commands above do not perform one.
