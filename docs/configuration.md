# Configuration Guide

[Back to README](../README.md)

## MySQL connection

| Variable | Default | Purpose |
| --- | --- | --- |
| `MYSQL_HOST` | `localhost` | MySQL host name or address |
| `MYSQL_PORT` | `3306` | MySQL port |
| `MYSQL_USER` | `root` | MySQL account |
| `MYSQL_PASSWORD` | empty | MySQL password |
| `MYSQL_DATABASE` | `mysql` | Default database |

Use a dedicated, least-privilege account in production. Do not commit real
credentials to `.env`, MCP configuration templates, documentation, or images.

### Read-only enforcement

Read-only access rests on three layers:

1. Tools use predefined `SELECT`, `SHOW` and `EXPLAIN FOR CONNECTION` statements.
   Values are bound. Sort options select fixed SQL fragments. Table names for
   SHOW CREATE TABLE are quoted with embedded backticks doubled.
2. Every connection runs `SET SESSION TRANSACTION READ ONLY` first. MySQL then
   rejects `INSERT`, `UPDATE`, `DELETE`, `CREATE`/`ALTER`/`DROP`/`TRUNCATE
   TABLE`, `CREATE USER`, and `SELECT ... FOR UPDATE` with error 1792. This
   mode does not block `SET GLOBAL`.
3. The MySQL account's privileges. This is the final boundary, so use an
   account without write privileges.

### Least-privilege account

Start with only the grants needed by the selected tools. The example
covers common metadata and session checks. Use a restricted host pattern.
Additional diagnostics may require the following access.

- Replication and binary log status require `REPLICATION CLIENT` or equivalent.
- Wait pairs and redundant index candidates need access to the corresponding
  `sys` views and underlying sources. InnoDB monitoring and inspecting other
  sessions can require `PROCESS`.
- Table log access needs `SELECT` on `mysql.slow_log`. View definitions can
  require `SHOW VIEW`. Showing another account's grants requires access to the
  MySQL grant tables. Avoid broad grants just to enable a diagnostic.

```sql
CREATE USER 'mcp_ro'@'%' IDENTIFIED BY '<PASSWORD>';
-- Repeat for each database to inspect, including MYSQL_DATABASE.
GRANT SELECT ON <DATABASE>.* TO 'mcp_ro'@'%';
GRANT SELECT ON performance_schema.* TO 'mcp_ro'@'%';
GRANT PROCESS ON *.* TO 'mcp_ro'@'%';
GRANT SELECT ON mysql.user TO 'mcp_ro'@'%';
```

| Privilege | Without it |
| --- | --- |
| `SELECT` on `MYSQL_DATABASE` | Connections opening that database may fail with error 1044. |
| `SELECT` on `performance_schema.*` | `get_slow_queries`, `get_table_io_stats`, and `get_lock_monitoring` (MySQL 8.0+) fail with error 1142. |
| `PROCESS` | `get_active_connections` and `get_connection_info` show only the account's own sessions. |
| `SELECT` on `mysql.user` | `get_user_list` fails with error 1142. |

`PROCESS` exposes the statement text of other sessions, and `SELECT` on
`mysql.user` lets the account read password hashes. `get_user_list` masks the
hashes inside its SQL, so they never leave MySQL. Omit either privilege if the
tools that need it are not required.

The local MySQL test matrix does not establish managed-service privileges.

## Transport

The command defaults to stdio. For HTTP:

```bash
uv run mcp-mysql-ops --type streamable-http --host 127.0.0.1 --port 8000
```

Equivalent environment variables are `FASTMCP_TYPE`, `FASTMCP_HOST`, and
`FASTMCP_PORT`. CLI values take precedence.

The HTTP server runs in stateless mode (`stateless_http=True`): it issues no
`Mcp-Session-Id` and ignores one sent by a client, so clients and proxies keep
working after the server restarts. `GET` (server-to-client SSE stream) and
`DELETE` (session termination) on `/mcp` return `405`. Features that need a
session are unavailable over HTTP: server-initiated requests (sampling,
elicitation, roots), unsolicited notifications such as `list_changed`, and
stream resumption. The server's tools do not use these features.

## HTTP authentication

Set both values before exposing the HTTP server outside an isolated local
environment:

```dotenv
REMOTE_AUTH_ENABLE=true
REMOTE_SECRET_KEY=<RANDOM_SECRET>
```

Clients then send `Authorization: Bearer <RANDOM_SECRET>`. Authentication does
not provide TLS; terminate HTTPS in a trusted reverse proxy for remote access.

## Local Docker files

```bash
cp .env.example .env
cp mcp-config.json.http mcp-config.json.http.local
chmod 600 .env mcp-config.json.http.local
```

Both local files are ignored by Git. If Bearer authentication is enabled, the
token in the local MCPO config must match `REMOTE_SECRET_KEY` in `.env`.
Tracked configuration files contain placeholders only.

The Compose stack binds published ports to `127.0.0.1` by default. Change
`DOCKER_BIND_ADDRESS` only after configuring authentication, TLS, and network
controls appropriate for the deployment.
