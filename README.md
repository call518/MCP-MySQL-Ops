# MCP Server for MySQL Operations and Monitoring

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Docker Pulls](https://img.shields.io/docker/pulls/call518/mcp-server-mysql-ops)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=flat&logo=mysql&logoColor=white)
[![BuyMeACoffee](https://raw.githubusercontent.com/pachadotdev/buymeacoffee-badges/main/bmc-donate-yellow.svg)](https://www.buymeacoffee.com/call518)

[![Deploy to PyPI with tag](https://github.com/call518/MCP-MySQL-Ops/actions/workflows/pypi-publish.yml/badge.svg)](https://github.com/call518/MCP-MySQL-Ops/actions/workflows/pypi-publish.yml)
![PyPI](https://img.shields.io/pypi/v/MCP-MySQL-Ops?label=pypi%20package)
![PyPI - Downloads](https://img.shields.io/pypi/dm/MCP-MySQL-Ops)

---

[한국어](README.ko.md)

## What is MCP-MySQL-Ops?

MCP-MySQL-Ops lets Claude Desktop, OpenWebUI, and other MCP clients inspect a
MySQL server through natural-language requests. Its tools read server status,
connections, schemas, table sizes, indexes, locks, and Performance Schema data.

Example requests:

```text
Show the MySQL server version and uptime.
List active connections.
Find the largest tables in all databases.
Show recent slow-query patterns.
Check lock waits and index usage.
```

[Examples by area](docs/usage-guide.md#example-queries-by-area) ·
[All 55 tools](docs/usage-guide.md#tools) ·
[Operational scenarios](docs/usage-guide.md#scenarios) ·
[Slow queries and lock waits](docs/usage-guide.md#labs) ·
[Interpreting results](docs/usage-guide.md#results)

## Quick Start

You need a MySQL account and a server reachable from the computer that runs
MCP-MySQL-Ops. Choose one path. Claude Desktop with MCPB is the fastest setup.
For the terminal, see [Claude Code CLI](#claude-code-cli).
Docker Compose runs the MCP server, OpenWebUI, optional MCPO compatibility
proxy, and a test MySQL database.
The [connection diagram](#flow-diagram-of-quickstarttutorial) covers Claude Desktop and OpenWebUI.

All registered MySQL tools are read-only in all three paths.

<a id="claude-desktop-integration"></a>

### Option A: Claude Desktop with MCPB (fastest)

1. Download `mcp-mysql-ops-<version>.mcpb` from the latest
   [GitHub Release](https://github.com/call518/MCP-MySQL-Ops/releases).
2. Open **Settings → Extensions → Advanced settings → Install Extension…** and
   select the file.
3. Enter the MySQL connection settings. Host and password are required; port,
   user, and default database are prefilled and can be changed.
4. Ask: `Show the MySQL server version and uptime.`

The MySQL server must be reachable from the computer running Claude Desktop.
See the [Claude Desktop guide](docs/claude-desktop-guide.md) for `uvx`, source,
and troubleshooting options.

### Option B: OpenWebUI with Docker Compose

Requirements: Git, Docker with the Compose plugin, and a model provider for
OpenWebUI whose model supports tool calling.

**1. Configure**

```bash
git clone https://github.com/call518/MCP-MySQL-Ops.git
cd MCP-MySQL-Ops
cp .env.example .env
cp mcp-config.json.http mcp-config.json.http.local
chmod 600 mcp-config.json.http.local
openssl rand -hex 32   # use the output as WEBUI_SECRET_KEY
vi .env                # set WEBUI_SECRET_KEY and review the MYSQL_* values
```

The default stack uses the included MySQL tutorial database. To use an existing
server, set its `MYSQL_*` values and follow the
[custom database instructions](docs/openwebui-guide.md#use-an-existing-mysql-server).

**2. Start**

```bash
docker compose up -d
docker compose ps      # wait until mcp-server is healthy
```

This starts OpenWebUI (`http://localhost:3004`), the MCP server
(`http://localhost:18004/mcp`), MCPO (`http://localhost:8004`), and the tutorial
MySQL database (`127.0.0.1:13306`). Published ports bind to `127.0.0.1` by
default.

**3. Connect a model provider**

These steps apply to both the direct MCP connection and MCPO.

1. Open `http://localhost:3004` and create the administrator account.
2. Under **Settings → Admin → Connections**, add an OpenAI connection with URL
   `https://api.openai.com/v1`, **Auth** `Bearer` with your OpenAI API key, and
   **API Type** set to **Chat Completions**, then save it. For another provider,
   see the [OpenWebUI guide](docs/openwebui-guide.md#3-configure-openwebui-013).
3. The Quick Start calls tools through Chat Completions with model reasoning
   turned off, using this default already present in `.env.example`:

   ```dotenv
   DEFAULT_MODEL_PARAMS={"reasoning_effort":"none"}
   ```

   This value applies to every model and requires **API Type: Chat
   Completions**. With **Responses**, OpenWebUI 0.13 still sends
   `reasoning_effort`, and every request fails with
   `Unsupported parameter: 'reasoning_effort'`. If the `open-webui-data-mcp-mysql-ops` volume
   already exists, set the same value under **Settings → Admin → Models → Model
   Defaults → Model Parameters** because its saved database value takes
   precedence. To keep model reasoning through **Responses** instead, see the
   [OpenWebUI guide](docs/openwebui-guide.md#34-reasoning-model-compatibility).

**4. Connect the MCP server**

1. Under **Settings → Admin → Tools → Integrations → External Tool Servers**,
   add a connection of type `MCP (Streamable HTTP)` with URL
   `http://mcp-server:8000/mcp` and authentication `None`.
2. Under **Settings → Admin → System → Interface → Chat**, turn on **Tool
   Search** and **Defer Built-in Tools**, and set **Deferral Threshold** to `0`
   so that the complete tool list fits the model's limits.
3. In a new chat, enable the connection under **Integrations → Tools** and ask:
   `Use mcp-mysql-ops to show the MySQL server version and uptime.`

> **MCPO is optional.** MCPO exposes the MCP tools as an OpenAPI REST server;
> OpenWebUI does not need it for the direct MCP connection above. To run without
> MCPO, start only:
>
> ```bash
> docker compose up -d mysql mysql-init-data mcp-server open-webui
> ```

The [OpenWebUI guide](docs/openwebui-guide.md) explains direct MCP versus MCPO,
Bearer authentication, model settings, existing MySQL servers, and
troubleshooting.

<a id="claude-code-cli"></a>

### Option C — Claude Code CLI

On the computer running Claude Code, make sure `claude` and `uvx` are on your
`PATH`. Save your MySQL connection settings in `~/.mcp-mysql-ops.env` outside
the project, replacing the sample values with those for your MySQL server and
read-only account.

```dotenv
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=mysql_reader
MYSQL_PASSWORD='replace-with-your-password'
MYSQL_DATABASE=app_db
```

In Bash or Zsh, run this command from the project directory where you use Claude Code.
`--scope local` makes the registration available only to you in that project.
Claude Code launches the PyPI package locally over stdio (standard input and output).

```bash
claude mcp add \
  --scope local \
  --transport stdio \
  mcp-mysql-ops -- \
  uvx --python 3.12 \
    --env-file "$HOME/.mcp-mysql-ops.env" \
    mcp-mysql-ops --type stdio
```

From the same directory, run `claude`, then use `/mcp` to check that
`mcp-mysql-ops` is connected. Ask `Use mcp-mysql-ops to show the MySQL server version and uptime.`

[Claude Code MCP documentation](https://code.claude.com/docs/en/mcp) ·
[uvx command reference](https://docs.astral.sh/uv/reference/cli/#uvx)

### Other installation and operation guides

| Guide | Contents |
| --- | --- |
| [Usage](docs/usage-guide.md) | [Example queries by area](docs/usage-guide.md#example-queries-by-area) |
| [Configuration](docs/configuration.md) | MySQL connection, transports, authentication, and local files |
| [Claude Desktop](docs/claude-desktop-guide.md) | MCPB, `uvx`, source, Docker bridge, and remote connector |
| [OpenWebUI](docs/openwebui-guide.md) | Direct MCP, MCPO, reasoning models, and troubleshooting |
| [Development](docs/development.md) | Tests, MCPB builds, and release verification |

## Architecture & Internal (DeepWiki)

[![Ask DeepWiki](https://img.shields.io/badge/Ask-DeepWiki-blue)](https://deepwiki.com/call518/MCP-MySQL-Ops)

---

## Overview

This source tree registers **55 read-only tools**. Published releases may have a different inventory.

## Features

- ✅ **Version detection** for supported MySQL releases.
- ✅ **Natural Language**: Ask questions like "Show me slow queries" or "Analyze table sizes."
- ✅ **Read-only sessions** with tool-specific access requirements.
- ✅ **Performance Schema Integration**: Advanced query analytics using MySQL's built-in Performance Schema.
- ✅ **Comprehensive Database Monitoring**: Storage engine analysis, connection monitoring, and performance insights.
- ✅ **Smart Query Analysis**: Query performance identification using Performance Schema statistics.
- ✅ **Schema & Structure Discovery**: Database structure exploration with detailed table and index analysis.
- ✅ **Storage Engine Intelligence**: InnoDB monitoring, table optimization recommendations.
- ✅ **Multi-Database Operations**: Seamless cross-database analysis and monitoring.
- ✅ **Replication monitoring** for visible channels.
- ✅ **Developer-Friendly**: Simple codebase for easy customization and tool extension.

### 🔧 **Advanced Capabilities**
- Performance Schema-based query monitoring and analysis.
- Real-time connection and process monitoring.
- Storage engine status and optimization analysis.
- Database capacity and table size analysis.
- Index usage and redundancy analysis.

## Tool Usage Examples

---

![MCP-MySQL-Ops Usage Screenshot](img/screenshot-000.png)

---

![MCP-MySQL-Ops Usage Screenshot](img/screenshot-001.png)

---

## Docker Compose Tutorial

> **Note:** The `mysql` container included in `docker-compose.yml` is intended for quickstart testing purposes only. You can connect to your own MySQL instance by adjusting the environment variables as needed.

> **If you want to use your own MySQL instance instead of the built-in test container:**
> - Update the target MySQL connection information in your `.env` file (see MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE).
> - Use `docker-compose.custom-db.yml`, which omits the `mysql` and
>   `mysql-init-data` services.

### Flow Diagram of Quickstart/Tutorial

![MCP clients connect to MySQL through MCP-MySQL-Ops, optionally via MCPO](img/MCP-Workflow-of-Quickstart-Tutorial.png)

Claude Desktop uses stdio with MCPB. OpenWebUI connects directly over Streamable
HTTP in this tutorial. The dashed path through MCPO is optional. This server
does not offer the separate SSE transport shown in the diagram.

### 1. Environment Setup

> The demo initializer grants the configured account privileges on the four sample databases. For an existing server, provision a [least-privilege account](docs/configuration.md#least-privilege-account).

```bash
git clone https://github.com/call518/MCP-MySQL-Ops.git
cd MCP-MySQL-Ops

# Prepare the local settings and MCPO configuration
cp .env.example .env
cp mcp-config.json.http mcp-config.json.http.local
chmod 600 mcp-config.json.http.local
openssl rand -hex 32   # use the output as WEBUI_SECRET_KEY
vi .env
```

**Default configuration (works out-of-the-box):**
```bash
#### MySQL Root Configuration for Docker:
MYSQL_ROOT_HOST=%
MYSQL_ROOT_PASSWORD=changeme

#### MySQL Host Configuration:
MYSQL_HOST=host.docker.internal
MYSQL_PORT=13306
MYSQL_USER=root
MYSQL_PASSWORD=${MYSQL_ROOT_PASSWORD}
MYSQL_DATABASE=test_ecommerce
```

**For your own MySQL server:**
```bash
# Edit .env file with your MySQL connection details
MYSQL_HOST=your-mysql-server.com
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=your_default_db

# Start the stack without the built-in MySQL services
docker compose -f docker-compose.custom-db.yml up -d
```

> **Note**: The MySQL container is configured with proper volume mapping for data persistence and initial database setup.

**Additional Resources:**
- **MCPO Proxy API Documentation**: http://localhost:8004/mcp-mysql-ops/docs

### 2. Run Docker Stack

```bash
# Start all services (MySQL + MCP server + test interfaces)
docker compose up -d

# Check container status
docker compose ps

# Watch the logs (Ctrl+C to exit)
docker compose logs -f mysql-init-data
```

**⏱️ Container Startup Sequence & Wait Time:**
- **MySQL and MCP Server** start independently.
- **MySQL Init Data** starts after MySQL passes its health check.
- **OpenWebUI** starts after the initializer exits successfully.
- **MCPO** starts after the MCP server passes its health check.

**💡 Please wait 2-3 minutes** for all containers to fully initialize before accessing the web interface. You can monitor the startup progress with:

```bash
# Monitor all container logs
docker compose logs -f

# Check service status and confirm mysql-init-data exited with code 0
docker compose ps
```

### 3. Automatic Test Data Generation

**🎉 No manual setup required!** Test data is automatically generated during first startup by the `mysql-init-data` container.

**What happens automatically:**
- ✅ 4 comprehensive test databases created (`test_ecommerce`, `test_analytics`, `test_inventory`, `test_hr`)
- ✅ ~5,005 realistic records with proper foreign key relationships
- ✅ User permissions automatically configured for your `MYSQL_USER` (from .env)
- ✅ Test accounts and grants created for different access scenarios

**Manual execution (if needed).** The initializer skips creation if all four sample databases exist. If only some exist, the SQL script drops and recreates them. Run this only against the disposable tutorial database.
```bash
# Run the same initialization command as the Compose service
docker compose run --rm mysql-init-data

# Check generation logs
docker logs mcp-mysql-ops-mysql-init-data
```

**Verification:**
```bash
# Connect and verify test databases exist
docker compose exec mysql mysql -u root -p -e "SHOW DATABASES;"
```

### 4. Access to OpenWebUI

**🌐 Web Interface:** http://localhost:3004/

> Allow **2–3 minutes** after running `docker compose up -d`. Check that the initializer exited successfully, the MCP server is healthy, and OpenWebUI is running.

**Quick Status Check:**
```bash
# Verify all containers are running
docker compose ps

# If any container shows "starting" or "unhealthy", wait a bit longer
# You can watch the startup logs:
docker compose logs -f
```

### 5. Registering the Tool in OpenWebUI

These instructions match the pinned OpenWebUI **v0.13.3** image.

1. Sign in with the administrator account and configure a model provider under
   **Settings → Admin → Connections**. For OpenAI, use URL
   `https://api.openai.com/v1`, **Auth** `Bearer` with your OpenAI API key, and
   **API Type** **Chat Completions** (see the
   [Quick Start](#option-b-openwebui-with-docker-compose)).
2. Under **Settings → Admin → Tools → Integrations → External Tool Servers**,
   add type `MCP (Streamable HTTP)` with URL
   `http://mcp-server:8000/mcp`.
3. Under **Settings → Admin → System → Interface → Chat**, enable **Tool
   Search** and **Defer Built-in Tools**, then set **Deferral Threshold** to
   `0`.
4. Enable the connection under **Integrations → Tools** in a new chat.

Use `http://mcpo-proxy:8000/mcp-mysql-ops` only when an OpenAPI connection is
required. See the [OpenWebUI guide](docs/openwebui-guide.md) for both paths.

### 6. Complete!

**Congratulations!** Your MCP MySQL Operations server is now ready for use. You can start exploring your databases with natural language queries.

#### 🚀 **Try These Example Queries:**

- **"Show me the current active connections"**
- **"What are the current server status and configuration?"** 
- **"Analyze table sizes and storage efficiency"**
- **"Show me database size information"**
- **"What tables have the most rows?"**

---

## Security & Authentication

### Bearer Token Authentication

For `streamable-http` mode, this MCP server supports Bearer token authentication to secure remote access. This is especially important when running the server in production environments.

#### Configuration

**Enable Authentication:**

```bash
# In .env file
REMOTE_AUTH_ENABLE=true
REMOTE_SECRET_KEY=your-secure-secret-key-here
```

**Or via CLI:**

```bash
python -m mcp_mysql_ops --type streamable-http --auth-enable --secret-key your-secure-secret-key-here
```

#### Security Levels

1. **stdio mode** (Default): Local-only access, no authentication needed
2. **streamable-http + REMOTE_AUTH_ENABLE=false**: Remote access without authentication ⚠️ **NOT RECOMMENDED for production**
3. **streamable-http + REMOTE_AUTH_ENABLE=true**: Remote access with Bearer token authentication ✅ **RECOMMENDED for production**

#### Client Configuration

When authentication is enabled, MCP clients must include the Bearer token in the Authorization header:

```json
{
  "mcpServers": {
    "mcp-mysql-ops": {
      "type": "streamable-http",
      "url": "http://your-server:8000/mcp",
      "headers": {
        "Authorization": "Bearer your-secure-secret-key-here"
      }
    }
  }
}
```

#### Security Best Practices

- **Always enable authentication** when using streamable-http mode in production
- **Use strong, randomly generated secret keys** (32+ characters recommended)
- **Use HTTPS** when possible (configure reverse proxy with SSL/TLS)
- **Restrict network access** using firewalls or network policies
- **Rotate secret keys regularly** for enhanced security
- **Monitor access logs** for unauthorized access attempts

#### Error Handling

When authentication fails, the server returns:
- **401 Unauthorized** for missing or invalid tokens
- **Detailed error messages** in JSON format for debugging

---

## 🐛 Usage & Configuration

This MCP server supports two connection modes: **stdio** (standard input/output) and **Streamable HTTP** (`streamable-http`, available with or without Docker). The HTTP transport is stateless. See [transport configuration](docs/configuration.md#transport) for session limitations. You can select a transport using CLI arguments or environment variables.

**Configuration Priority:** CLI arguments > Environment variables > Default values

### CLI Arguments

- `--type`: Transport type (`stdio` or `streamable-http`) - Default: `stdio`
- `--host`: Host address for HTTP transport - Default: `127.0.0.1`  
- `--port`: Port number for HTTP transport - Default: `8000`
- `--auth-enable` / `--auth-disable` enable or disable Bearer token authentication for Streamable HTTP. If omitted, `REMOTE_AUTH_ENABLE` applies.
- `--secret-key` sets the secret key for Bearer token authentication. It is required when HTTP authentication is enabled.
- `--log-level` sets the logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL). The default is `INFO`.

### Environment Variables

These variables cover MySQL and Compose. The project defaults are the values in
`.env.example`. A dash indicates that Compose or the server sets no fallback
for the variable. See [usage and configuration](#-usage--configuration) for
HTTP authentication and OpenWebUI settings.

| Variable | Description | Default | Project Default |
|----------|-------------|---------|-----------------|
| `DEFAULT_MODEL_PARAMS` | OpenWebUI model defaults seeded on first startup | - | `{"reasoning_effort":"none"}` |
| `WEBUI_SECRET_KEY` | Stable OpenWebUI encryption and session key | - | placeholder; replace it |
| `MCPO_CONFIG_FILE` | Ignored local MCP configuration mounted by MCPO | - | `mcp-config.json.http.local` |
| `PYTHONPATH` | Python module search path for MCP server imports | - | `/app/src` |
| `MCP_LOG_LEVEL` | Server logging verbosity (DEBUG, INFO, WARNING, ERROR, CRITICAL) | `INFO` | `INFO` |
| `FASTMCP_TYPE` | MCP transport protocol (stdio for CLI, streamable-http for web) | `stdio` | `streamable-http` |
| `FASTMCP_HOST` | HTTP server bind address (0.0.0.0 for all interfaces) | `127.0.0.1` | `0.0.0.0` |
| `FASTMCP_PORT` | HTTP server port for MCP communication | `8000` | `8000` |
| `REMOTE_AUTH_ENABLE` | Enable Bearer token authentication for streamable-http mode. **If undefined/empty, defaults to `false`**. Accepts: true/false, 1/0, yes/no, on/off (case insensitive) | `false` | `false` |
| `REMOTE_SECRET_KEY` | Secret key for Bearer token authentication. **HTTP startup stops if authentication is enabled without a key**. Recommended: 32+ character random string | `""` (empty) | `""` (empty) |
| `MYSQL_HOST` | MySQL server hostname or IP address | `localhost` | `host.docker.internal` |
| `MYSQL_PORT` | MySQL server port number | `3306` | `13306` |
| `MYSQL_USER` | Username for MySQL server authentication | `root` | `root` |
| `MYSQL_PASSWORD` | Password for MySQL server authentication | empty | `changeme` |
| `MYSQL_DATABASE` | Name of the default target MySQL database | `mysql` | `test_ecommerce` |
| `DOCKER_EXTERNAL_PORT_OPENWEBUI` | Host port mapping for Open WebUI container | - | `3004` |

### Environment Setup

Copy `.env.example` to `.env` and configure your environment:

```bash
cp .env.example .env
# Edit .env file with your specific configuration
```

#### Environment Variable Defaults Policy

**Authentication Variables:**
- `REMOTE_AUTH_ENABLE`: If undefined, commented out, or empty → defaults to `false`
- `REMOTE_SECRET_KEY`: If undefined, commented out, or empty → defaults to `""` (empty string)

**Security Behavior:**
- Authentication is **only enabled** when both conditions are met:
  1. `REMOTE_AUTH_ENABLE` is explicitly set to a truthy value (true/1/yes/on)
  2. `REMOTE_SECRET_KEY` is set to a non-empty string
- With authentication enabled and no secret, HTTP startup stops. With authentication disabled, HTTP requests need no token.

**Example configurations:**
```bash
# Authentication disabled (all equivalent)
# REMOTE_AUTH_ENABLE=            # undefined/commented
REMOTE_AUTH_ENABLE=false         # explicit false
REMOTE_AUTH_ENABLE=""           # empty string

# Authentication enabled (requires both)
REMOTE_AUTH_ENABLE=true         # or 1, yes, on
REMOTE_SECRET_KEY="<RANDOM_SECRET>"
```

---

## 🛠️ Local Development & Installation

For developers wanting to run the MCP server locally or integrate it into their own projects:

### Method 1: Console Script (Recommended)
```bash
# Clone and install
git clone https://github.com/call518/MCP-MySQL-Ops.git
cd MCP-MySQL-Ops
pip install -e .

# Run with simple command
mcp-mysql-ops --type stdio
mcp-mysql-ops --type streamable-http --host 127.0.0.1 --port 8000
```

### Method 2: Module Execution
```bash
# Clone and set PYTHONPATH
git clone https://github.com/call518/MCP-MySQL-Ops.git
cd MCP-MySQL-Ops
export PYTHONPATH=$(pwd)/src

# Run as module
python -m mcp_mysql_ops --type stdio
python -m mcp_mysql_ops --type streamable-http --host 127.0.0.1 --port 8000
```

> **💡 Pro Tip**: Use Method 1 (console script) for cleaner integration. Method 2 is useful when you need to modify the source code directly.

### Running Tests

Run from the Git checkout. Pytest discovers tests under `tests/`. Both CI
jobs use the same discovery with complementary markers. Unit tests include
transport and local Markdown link checks. Integration tests use MySQL 5.7,
8.0 and 8.4 directly and through ProxySQL.

```bash
# Install development dependencies once
uv sync --extra dev

# All tests, including Docker integration tests
uv run pytest -ra

# Unit tests only, without Docker
uv run pytest -m "not integration" -ra

# Integration tests only
uv run pytest -m integration -ra

# Select one MySQL version
uv run pytest -m integration -k MySQL8.0 -ra
```

Pytest starts and removes the test stack when needed. With an existing
stack, check the `-ra` summary for skipped services. Missing MySQL or ProxySQL
services fail the corresponding checks on GitHub Actions.
See [test discovery and documentation checks](docs/development.md#local-checks).

> **Note**: Docker must be running. The test stack uses ports `3357` (MySQL 5.7), `3380` (8.0), and `3384` (8.4) on `127.0.0.1`, with ProxySQL on `6357`, `6380`, and `6384`.
>
> If containers are already running (e.g. between repeated debug runs), the test fixture detects them and skips the up/down lifecycle — useful for fast iteration. To pre-start manually:
>
> ```bash
> docker compose -f tests/docker/docker-compose.test.yml -f tests/docker/docker-compose.proxysql.yml up -d --wait
> uv run pytest -v   # reuses running containers, does not tear down
> ```

#### Continuous Integration

Every push to `main` and every pull request triggers [`.github/workflows/test.yml`](.github/workflows/test.yml), which runs the unit suite and the full MySQL 5.7 / 8.0 / 8.4 integration matrix on GitHub-hosted runners.

---

## (NOTE) Sample Test Data Overview

The test data generation system follows the PostgreSQL MCP project pattern - using a dedicated `mysql-init-data` container that automatically creates comprehensive test databases on first startup.

### 🚀 **Automatic Test Data Generation**

The `mysql-init-data` container (defined in docker-compose.yml) automatically executes `scripts/create-test-data.sh` and `scripts/create-test-data.sql` on first startup, generating realistic business data for MCP tool testing.

| Database | Purpose | Tables | Scale |
|----------|---------|--------|-------|
| **test_ecommerce** | E-commerce system | categories, products, customers, orders, order_items | 10 categories, 500 products, 100 customers, 1000 orders, 2500 order items |
| **test_analytics** | Analytics & reporting | page_views, sales_summary | 500 page views, 30 sales summaries |
| **test_inventory** | Warehouse management | suppliers, inventory_items, purchase_orders | 10 suppliers, 100 items, 50 purchase orders |
| **test_hr** | HR management | departments, employees, payroll | 5 departments, 50 employees, 150 payroll records |

**Total Records:** ~5,005 records across all test databases

**Test users created:** `app_readonly`, `app_readwrite`, `analytics_user`, `backup_user`

**User Permission Management:** The system automatically creates specified `MYSQL_USER` (from .env) and grants full permissions on the 4 test databases only, ensuring secure access control.

**Features for Testing:**
- ✅ Foreign key relationships with proper referential integrity
- ✅ InnoDB tables
- ✅ Mixed index types (used/unused for testing index analysis tools)
- ✅ Time-series data for analytics testing
- ✅ Realistic business scenarios across multiple domains
- ✅ Safe test environment with isolated user permissions

### 📋 **PostgreSQL-Style Init Pattern**

Similar to the [MCP-PostgreSQL-Ops](https://github.com/call518/MCP-PostgreSQL-Ops) project, this MySQL implementation uses:
- Dedicated init container (`mysql-init-data`) for one-time data generation
- Health check dependencies ensuring MySQL is ready before data creation
- Root privileges for database creation, then permission delegation to specified user
- Comprehensive logging and error handling during initialization

---

## Tool Compatibility Matrix

MySQL 5.7.9+ and 8.0+ are project targets. The [verified matrix](docs/configuration.md#mysql-compatibility)
covers 5.7.44, 8.0.46 and 8.4.11 with the original 54 tools, directly and through ProxySQL.
The new `get_configuration_advisor` also passed both connection paths on 5.7, 8.0 and 8.4.
On 5.7, SQL CPU and error log tools return version requirements.
Connection tools fall back to
Information Schema before 5.7.39 or 8.0.22 in their respective series.
Availability depends on privileges, installed components and instrumentation.
The three database overview and cross-database helper functions are internal.

| Registered tools | Scope and limits |
| --- | --- |
| `get_server_info`, `get_mysql_config`, `get_monitoring_capabilities` | Server version, configuration, visible sources and instrumentation |
| `get_server_status`, `get_server_health`, `get_server_metrics` | Global status by default, health snapshot and 1–60 second rates including monitoring traffic. Session scope describes a fresh connection. |
| `get_configuration_advisor` | Review global settings and 1–60 second observations for connections, temporary tables, buffer pool, redo, caches and durability. Makes no changes. |
| `get_active_connections`, `get_connection_info`, `get_connection_summary` | Active and idle sessions, current state duration and connection distribution |
| `get_statement_history`, `get_statement_stages`, `get_transaction_history`, `get_wait_history`, `get_ddl_progress` | Recent SQL, stages, completed transactions, non-idle waits and live InnoDB ALTER TABLE progress |
| `get_transactions`, `get_lock_monitoring`, `get_lock_waits`, `get_metadata_locks` | Open InnoDB transactions, data locks, blocking pairs and metadata requests. MySQL 5.7 reports only contended data locks. |
| `get_innodb_status`, `get_innodb_metrics`, `get_buffer_pool_stats` | Engine monitor including retained deadlock details, metric availability and buffer pool pages |
| `get_database_list`, `get_current_database_info`, `get_table_list`, `get_table_schema_info` | Visible databases, default database details, tables, columns, indexes and foreign keys |
| `get_table_ddl`, `get_partition_info`, `get_stored_objects` | Table or view definitions, partitions and stored objects. Set include_body to inspect visible SQL bodies. |
| `get_database_size_info`, `get_table_size_info`, `get_tablespace_info`, `get_storage_growth` | Estimated DB and table sizes, tablespace allocation and change since a previous snapshot for the same server and DB |
| `get_index_usage_stats`, `get_unused_indexes`, `get_redundant_indexes` | Cardinality, observed fetches per index repeated for each column, zero-fetch and redundant candidates |
| `get_slow_queries`, `get_slow_log` | Digests ranked by total, average, maximum or count. Log access requires active TABLE logging and mysql.slow_log access. |
| `get_query_execution_plan`, `get_full_table_scans`, `get_statement_errors`, `get_statement_cpu` | Live EXPLAIN by backend connection ID, scan indicators, errors and CPU by digest. CPU requires 8.0.28+ and events_statements_cpu. |
| `get_table_io_stats`, `get_file_io_stats`, `get_wait_events`, `get_memory_usage` | Table and file I/O, cumulative waits and instrumented memory globally or by thread |
| `get_user_list`, `get_user_privileges`, `get_security_audit` | Account settings, SHOW GRANTS with optional role expansion on 8+, and review of selected static privileges and account risks |
| `get_replication_status`, `get_group_replication_status`, `get_gtid_status` | Replication channel status, errors and delay, group members and GTID sets |
| `get_binary_logs`, `get_backup_readiness`, `get_error_log` | Binary log files, position and retention, durability settings and recent Performance Schema errors (8.0.22+) |

- Use `database_name` on digest, table I/O and data lock queries to filter
  by default statement schema or affected object schema. Without it these
  queries span schemas. Use `db_filter` for active sessions.
- Set `scope="session"` for fresh-connection status. Use `sort_by` with
  `total`, `average`, `maximum` or `count` for digests. Samples include fast SQL.
- New diagnostic lists with a `limit` accept 1–500 rows and default to 20.
  Log sorting and engine snapshots may still be expensive.
- To compare size estimates, pass the prior `snapshot` object as `previous`.
  Use the same privileges. No history is persisted. Host disk capacity and
  successful backup or restore require external evidence.
- Results may expose SQL, account details, row data and paths. The optional
  `include_sql`, `include_message` and `include_body` flags default to false.
  Use trusted clients. Avoid sending sensitive output to external providers.
- Review [access requirements](docs/configuration.md#least-privilege-account).
  Zero observations cannot establish that an index is safe to remove.
  Missing or disabled instrumentation can produce empty results or zeros.

## Usage Examples

### Claude Desktop Integration

**Method 1: Local MCP (transport="stdio")**

```json
{
  "mcpServers": {
    "mcp-mysql-ops": {
      "command": "uvx",
      "args": ["--python", "3.12", "mcp-mysql-ops"],
      "env": {
        "MYSQL_HOST": "127.0.0.1",
        "MYSQL_PORT": "13306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "changeme",
        "MYSQL_DATABASE": "test_ecommerce"
      }
    }
  }
}
```

**Method 2: Remote MCP (transport="streamable-http")**

Claude Desktop requires the [local bridge](docs/claude-desktop-guide.md#existing-docker-http-server-with-npx) or [remote custom connector](docs/claude-desktop-guide.md#remote-custom-connector). The examples below are for MCP clients accepting an HTTP URL directly in their JSON configuration.

**On the MCP client host**

```json
{
  "mcpServers": {
    "mcp-mysql-ops": {
      "type": "streamable-http",
      "url": "http://localhost:18004/mcp"
    }
  }
}
```

**With Bearer Token Authentication (Recommended for production):**

```json
{
  "mcpServers": {
    "mcp-mysql-ops": {
      "type": "streamable-http",
      "url": "http://localhost:18004/mcp",
      "headers": {
        "Authorization": "Bearer your-secure-secret-key-here"
      }
    }
  }
}
```

"Display MySQL server capabilities and version information."
![Claude Desktop Integration](img/screenshot-claude-desktop-001.png)

"Draw relationships as a Mermaid diagram"
![Claude Desktop Integration](img/screenshot-claude-desktop-002.png)

(Optional) Run with Local Source:

```json
{
  "mcpServers": {
    "mcp-mysql-ops": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/MCP-MySQL-Ops", "mcp-mysql-ops"],
      "env": {
        "MYSQL_HOST": "127.0.0.1",
        "MYSQL_PORT": "13306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "changeme",
        "MYSQL_DATABASE": "test_ecommerce"
      }
    }
  }
}
```

### Run MCP Server Standalone

#### PyPI with uvx (Recommended)

```bash
# Stdio mode
uvx --python 3.12 mcp-mysql-ops \
  --type stdio

# HTTP mode
uvx --python 3.12 mcp-mysql-ops \
  --type streamable-http \
  --host 127.0.0.1 \
  --port 8000 \
  --log-level DEBUG
```

#### Local source

```bash
# Method 1: Using installed console script (after pip install -e .)
mcp-mysql-ops --type stdio
mcp-mysql-ops --type streamable-http --host 127.0.0.1 --port 8000 --log-level DEBUG

# Method 2: Using module execution
export PYTHONPATH=/path/to/MCP-MySQL-Ops/src
python -m mcp_mysql_ops --type stdio
python -m mcp_mysql_ops --type streamable-http --host 127.0.0.1 --port 8000 --log-level DEBUG
```

### Configure Multiple MySQL Instances

Use a separate MCP process and connection settings for each server.

```json
{
  "mcpServers": {
    "MySQL-A": {
      "command": "uvx",
      "args": ["--python", "3.12", "mcp-mysql-ops"],
      "env": {
        "MYSQL_HOST": "a.foo.com",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "password",
        "MYSQL_DATABASE": "information_schema"
      }
    },
    "MySQL-B": {
      "command": "uvx",
      "args": ["--python", "3.12", "mcp-mysql-ops"],
      "env": {
        "MYSQL_HOST": "b.bar.com",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "password",
        "MYSQL_DATABASE": "information_schema"
      }
    }
  }
}
```

---

## Environment Variables

These variables cover MySQL and Compose. The project defaults are the values in
`.env.example`. A dash indicates that Compose or the server sets no fallback
for the variable. See [usage and configuration](#-usage--configuration) for
HTTP authentication and OpenWebUI settings.

| Variable | Description | Default | Project Default |
|----------|-------------|---------|-----------------|
| `PYTHONPATH` | Python module search path for MCP server imports | - | `/app/src` |
| `MCP_LOG_LEVEL` | Server logging verbosity (DEBUG, INFO, WARNING, ERROR, CRITICAL) | `INFO` | `INFO` |
| `FASTMCP_TYPE` | MCP transport protocol (stdio for CLI, streamable-http for web) | `stdio` | `streamable-http` |
| `FASTMCP_HOST` | HTTP server bind address (0.0.0.0 for all interfaces) | `127.0.0.1` | `0.0.0.0` |
| `FASTMCP_PORT` | HTTP server port for MCP communication | `8000` | `8000` |
| `MYSQL_VERSION` | MySQL major version used in container naming | - | `8` |
| `MYSQL_HOST` | MySQL server hostname or IP address | `localhost` | `host.docker.internal` |
| `MYSQL_PORT` | MySQL server port number | `3306` | `13306` |
| `MYSQL_USER` | MySQL connection username (auto-granted permissions on test DBs) | `root` | `root` |
| `MYSQL_PASSWORD` | MySQL user password | empty | `changeme` |
| `MYSQL_DATABASE` | Default database name for connections | `mysql` | `test_ecommerce` |
| `MYSQL_ROOT_HOST` | MySQL root host access pattern for Docker container | - | `%` |
| `MYSQL_ROOT_PASSWORD` | MySQL root password for Docker container initialization | - | `changeme` |
| `DOCKER_BIND_ADDRESS` | Host address for published Compose ports | `127.0.0.1` | `127.0.0.1` |
| `DOCKER_EXTERNAL_PORT_OPENWEBUI` | Host port mapping for Open WebUI container | - | `3004` |
| `DOCKER_EXTERNAL_PORT_MCP_SERVER` | Host port mapping for MCP server container | - | `18004` |
| `DOCKER_EXTERNAL_PORT_MCPO_PROXY` | Host port mapping for MCPO proxy container | - | `8004` |

**Note**: `MYSQL_DATABASE` serves as the default target database for operations when no specific database is specified. The demo MySQL container creates a database of this name when it initializes its data directory.

**User Permission Management**: The demo initialization script:
- Creates the specified user if it doesn't exist
- Grants full permissions on the 4 test databases (`test_ecommerce`, `test_analytics`, `test_inventory`, `test_hr`)
- Leaves access to other schemas to the administrator
- Leaves Performance Schema read privileges to the administrator. See the [access requirements](docs/configuration.md#least-privilege-account).

---

## Prerequisites

### Minimum Requirements
- MySQL **5.7.9** or newer (see [tested releases and limits](docs/configuration.md#mysql-compatibility)).
- Python 3.12 for local source installs
- Network access to MySQL server
- Read permissions on system databases (`information_schema`, `performance_schema`)

### Local Compose monitoring

The demo (image `mysql:8`) and all three integration services mount the same
[monitoring.cnf](mysql/conf.d/monitoring.cnf) read-only. `MYSQL_VERSION`
only labels the demo container. Use the [test stack](docs/development.md#local-checks)
to compare releases without reusing the demo data directory.

The file enables wait, stage, statement and transaction histories, memory
instrumentation and slow logging to FILE and TABLE above one second.
SQL CPU collection requires 8.0.28+ and disabling the statistics cache via
`information_schema_stats_expiry=0` requires 8.0.3+. Older versions may warn
about these optional settings. Detailed instrumentation increases overhead and
logs can retain sensitive SQL. The external database stack changes no settings.

After editing the file, recreate just MySQL from the repository root. This
disconnects clients and clears in-memory history. The data volume is retained.

```bash
docker compose up -d --no-deps --force-recreate --wait mysql
```

Check `get_monitoring_capabilities` and run the following in a MySQL client
connected to the demo server. Then check `get_statement_cpu`, `get_slow_log`
and the history tools. Reading the table log requires SELECT on mysql.slow_log.

```sql
SELECT BENCHMARK(50000, SHA2('monitoring-test', 256)), SLEEP(1.1);
```

History buffers are finite. Use the Performance Schema thread_id and event_id
from statement history as thread_id and statement_event_id for stages. Raw
statement text requires include_sql=true. DDL progress covers active instrumented
InnoDB ALTER TABLE stages only. Estimated work can change before completion.

### Optional settings for external MySQL 8 servers

**⚠️ Performance Monitoring Settings**:
Some MCP tools provide enhanced functionality with specific MySQL configuration parameters. These settings are **optional** but recommended for comprehensive monitoring:

**Tools enhanced by these settings**:
- **get_server_metrics**: Uses Performance Schema global counters
- **get_index_usage_stats**: Enhanced with Performance Schema table statistics
- **get_connection_info**: Uses Performance Schema on 5.7.39+ in the 5.7 series and 8.0.22+ in the 8.x series

**Verification**:
After applying any configuration changes, verify the settings:
```sql
SHOW VARIABLES LIKE 'performance_schema';
SHOW VARIABLES LIKE 'information_schema_stats_expiry';
```

#### Method 1: my.cnf Configuration (Recommended for Self-Managed MySQL)
Add the following to your `my.cnf` or `my.ini`:

```ini
[mysqld]
# Performance Schema (usually enabled by default in MySQL 8.0+)
performance_schema = ON

# Enhanced statistics collection
information_schema_stats_expiry = 0  # Real-time statistics (use 86400 for cached)

# Optional: Enhanced query logging (use carefully in production)
# slow_query_log = ON
# slow_query_log_file = /var/log/mysql/slow.log
# long_query_time = 2
```

Then restart MySQL server.

#### Method 2: MySQL Startup Parameters
For Docker or command-line MySQL startup:

```bash
# Docker example
docker run -d \
  -e MYSQL_ROOT_PASSWORD=mypassword \
  mysql:8.0 \
  --performance-schema=ON \
  --information-schema-stats-expiry=0

# Direct mysqld command
mysqld \
  --performance-schema=ON \
  --information-schema-stats-expiry=0
```

#### Method 3: Dynamic Configuration (MySQL 8.0+, AWS RDS, Azure, GCP)
For managed MySQL services where you cannot modify `my.cnf`, use SQL commands to change dynamic settings:

```sql
-- Enable real-time statistics (requires SUPER privilege or SYSTEM_VARIABLES_ADMIN)
SET GLOBAL information_schema_stats_expiry = 0;

-- Verify Performance Schema status (usually enabled by default)
SHOW VARIABLES LIKE 'performance_schema';

-- Optional: Enable slow query log for enhanced monitoring
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 2;
```

**Note for session-level testing**:
```sql
-- Set for current session only (temporary)
SET SESSION information_schema_stats_expiry = 0;
```

---

## RDS/Aurora MySQL Compatibility

Check available grants and instrumentation on each managed server. Provider
restrictions may prevent individual diagnostics. Local container tests cover
MySQL and ProxySQL. They do not verify managed services.

## Example Queries

- Show the blocking and waiting connection IDs for current InnoDB lock waits.
- Compare this database's estimated size with the previous snapshot.
- Rank digests in the selected database by maximum execution time.
- Report replication errors and explicitly identify unavailable lag values.
- Show the grants for the current account and explain the visible scope.

### 💡 Natural Language Query Examples

Test tools with realistic prompts - never use function names directly:
- ✅ "Show me the current server status and key performance metrics"
- ❌ "Run get_server_status"

**📊 Monitoring Examples:**
- "What databases exist and how much space do they use?"
- "Show me all tables in the ecommerce database with their sizes"
- "Which tables have the most rows and largest indexes?"
- "Display current database connections and their activity"
- "Analyze the schema structure of the test_ecommerce database"
- "Show me MySQL server configuration and performance status"
- "List all users and their database privileges"
- "Find tables that might need index optimization"

Only tools declaring `database_name` accept it. Check each tool description for its scope.

## Troubleshooting

### Connection Issues
1. Check MySQL server status
2. Verify connection parameters in `.env` file
3. Ensure network connectivity
4. Check user permissions and authentication

### Configuration Issues
1. **"Access denied" errors**: Check user privileges
   ```sql
   SHOW GRANTS FOR 'username'@'host';
   ```
   
   **Example for a monitoring account**. As a MySQL administrator, replace the host, schema and password placeholders. Grant additional access as required by the [tools you use](docs/configuration.md#least-privilege-account).
   ```sql
   CREATE USER 'monitoring'@'client-host' IDENTIFIED BY 'replace-with-a-strong-password';
   GRANT SELECT ON your_database.* TO 'monitoring'@'client-host';
   ```

2. **"Table doesn't exist" for Performance Schema**: Check Performance Schema status
   ```sql
   SHOW VARIABLES LIKE 'performance_schema';  -- Should be 'ON'
   ```
   
   **Note**: Performance Schema is enabled by default in MySQL 8.0+ but may be disabled in some configurations.

3. **Missing database information**: Verify Information Schema access
   ```sql
   SHOW VARIABLES LIKE 'information_schema_stats_expiry';
   SELECT COUNT(*) FROM information_schema.tables;
   ```
   
   **Quick fix for real-time statistics**:
   ```sql
   SET GLOBAL information_schema_stats_expiry = 0;
   ```

4. **Apply configuration changes**:
   - **Self-managed**: Add settings to `my.cnf` and restart server
   - **Managed services**: Use `SET GLOBAL` for dynamic variables or Parameter Groups
   - **Temporary testing**: Use `SET SESSION` for current session only

### Performance Issues
1. Use `limit` parameters to reduce result size
2. Run monitoring during off-peak hours
3. Check database load before running analysis
4. Consider setting `information_schema_stats_expiry` for cached statistics

### Version Compatibility Issues

> For more details, see the [## Tool Compatibility Matrix](#tool-compatibility-matrix)

1. **Run compatibility check first**:
   ```bash
   # "Use get_server_info to check version and available features"
   ```

2. **Understanding feature availability**:
   - **MySQL 8.x**: Check the [version requirements](docs/configuration.md#mysql-compatibility) and instrumentation
   - **MySQL 5.7.9+**: No statement CPU, Performance Schema error log or role expansion
   - **Earlier versions (< 5.7.9)**: Below the project minimum

3. **If features seem limited**:
   - Check MySQL version: `SELECT VERSION();`
   - Verify Performance Schema: `SHOW VARIABLES LIKE 'performance_schema';`
   - Consider upgrading MySQL for enhanced monitoring capabilities

### Docker-Specific Issues
1. **Port conflicts**: Default MySQL port 3306 might be in use
   - Project uses port 13306 by default to avoid conflicts
   - Check port availability: `netstat -an | grep 13306`

2. **Container startup issues**: Check Docker logs
   ```bash
   docker compose logs mysql
   docker compose logs mcp-server
   ```

3. **Data persistence**: Ensure volume mounts are working
   ```bash
   docker volume ls
   docker volume inspect mysql-data-mcp-mysql-ops
   ```

---

## 🚀 Adding Custom Tools

This MCP server is designed for easy extensibility. Follow these 5 simple steps to add your own custom tools:

### Step-by-Step Guide

#### 1. **Add Helper Functions (Optional)**

Add reusable data functions to `src/mcp_mysql_ops/functions.py`. Implement the data connection and fetch operations for your service.

```python
async def get_your_custom_data(target_resource: str = None) -> List[Dict[str, Any]]:
    """Your custom data retrieval function."""
    # Example implementation - adapt to your service
    data_source = await get_data_connection(target_resource)
    results = await fetch_data_from_source(
        source=data_source,
        filters=your_conditions,
        aggregations=["count", "sum", "avg"],
        sorting=["count DESC", "timestamp ASC"]
    )
    return results
```

#### 2. **Create Your MCP Tool**

Add your tool function to `src/mcp_mysql_ops/mcp_main.py`:

```python
@mcp.tool()
async def get_your_custom_analysis(limit: int = 50, target_name: Optional[str] = None) -> str:
    """
    [Tool Purpose]: Brief description of what your tool does

    [Exact Functionality]:
    - Feature 1: Data aggregation and analysis
    - Feature 2: Resource monitoring and insights
    - Feature 3: Performance metrics and reporting

    [Required Use Cases]:
    - When user asks "your specific analysis request"
    - Your business-specific monitoring needs

    Args:
        limit: Maximum results (1-100)
        target_name: Target resource/service name

    Returns:
        Formatted analysis results
    """
    try:
        limit = max(1, min(limit, 100))  # Always validate input

        results = await get_your_custom_data(target_resource=target_name)

        if results:
            results = results[:limit]

        return format_table_data(results, f"Custom Analysis (Top {len(results)})")

    except Exception as e:
        logger.error(f"Failed to get custom analysis: {e}")
        return f"Error: {str(e)}"
```

#### 3. **Update Imports (If Needed)**

Add your helper function to imports in `src/mcp_mysql_ops/mcp_main.py`:

```python
from .functions import (
    # ...existing imports...
    get_your_custom_data,  # Add your new function
)
```

#### 4. **Document Your Tool (Recommended)**

- Describe the tool's purpose, parameters, and use cases in its docstring.
  Clients send this description to the model.
- Add example requests to
  [Example queries by area](docs/usage-guide.md#example-queries-by-area).
- Edit `src/mcp_mysql_ops/server_instructions.md` only when a rule that
  spans several tools changes. Keep it at 4,096 characters or fewer.

#### 5. **Test Your Tool**

```bash
# Local testing
./scripts/run-mcp-inspector-local.sh

# Or with Docker
docker compose up -d
docker compose logs -f mcp-server

# Test with natural language:
# "Show me your custom analysis"
# "Get custom analysis for target_name"
```

That's it! Your custom tool is ready to use with natural language queries.

---

## Development

### Testing & Development

```bash
# Test with MCP Inspector
./scripts/run-mcp-inspector-local.sh

# Direct execution methods for debugging
# Method 1: Console script (after pip install -e .)
pip install -e .
mcp-mysql-ops --log-level DEBUG

# Method 2: Module execution
PYTHONPATH=src python -m mcp_mysql_ops --log-level DEBUG

# Test with different MySQL versions
# Modify MYSQL_HOST in .env to point to different MySQL instances

# Run tests (if you add any)
uv run pytest
```

### Version Compatibility Testing

Follow the [integration test instructions](docs/development.md#local-checks)
and compare the runtime settings with the [observed results](docs/configuration.md#mysql-compatibility).

---

## Security Notes

- All registered tools are read-only.
- Every connection runs `SET SESSION TRANSACTION READ ONLY` to set the session to read-only.
- `get_user_list` masks account password hashes in SQL. SQL and engine output can contain sensitive data.
- The server runs predefined queries with bound values and quoted object names.
- Grant the privileges each tool needs. See [read-only enforcement](docs/configuration.md#read-only-enforcement) and the [least-privilege account](docs/configuration.md#least-privilege-account).

---

## Contributing

🤝 **Got ideas? Found bugs? Want to add cool features?**

We're always excited to welcome new contributors! Whether you're fixing a typo, adding a new monitoring tool, or improving documentation - every contribution makes this project better.

**Ways to contribute:**
- 🐛 Report issues or bugs
- 💡 Suggest new MySQL monitoring features
- 📝 Improve documentation 
- 🚀 Submit pull requests
- ⭐ Star the repo if you find it useful!

**Pro tip:** The codebase is designed to be super friendly for adding new tools. Check out the existing `@mcp.tool()` functions in `mcp_main.py`.

### Publishing a release

From the repository, create and push an annotated tag for the release commit.
Replace `X.Y.Z` with the release version.

```bash
git tag -a X.Y.Z -m X.Y.Z && git push origin X.Y.Z
```

`CHANGELOG.md` is a generated file kept out of Git. GitHub Actions generates it
through the pushed tag before publishing packages to TestPyPI and PyPI, then
attaches it alongside the MCP Bundle to that tag's GitHub Release.

---

## MCPO Swagger Docs

> [MCPO Swagger URL] http://localhost:8004/mcp-mysql-ops/docs

![MCPO Swagger APIs](img/screenshot-swagger-api-docs.png)

---

## License
Freely use, modify, and distribute under the [MIT License](LICENSE).

---

## ⭐ Other Projects

**Other MCP servers by the same author:**

- [MCP-PostgreSQL-Ops](https://github.com/call518/MCP-PostgreSQL-Ops)
- [MCP-Airflow-API](https://github.com/call518/MCP-Airflow-API)
- [MCP-Ambari-API](https://github.com/call518/MCP-Ambari-API)
- [LogSentinelAI - LLB-Based Log Analyzer](https://github.com/call518/LogSentinelAI)
