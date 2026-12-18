# Usage Guide

[Back to README](../README.md) · [한국어](usage-guide.ko.md)

[Tool reference](#tools) · [Operational scenarios](#scenarios) · [Local exercises](#labs) · [Interpreting results](#results)

## Example queries by area

Ask in natural language and include the database name when a request targets
one database. The client chooses the tools.

Check [version requirements](configuration.md#mysql-compatibility) first.
For a local smoke test, try these requests in order.

- Show enabled consumers and instrument counts with `get_monitoring_capabilities`.
- Rank the ten highest CPU digests with `get_statement_cpu`. Report an unavailable measurement explicitly.
- Find recent SQL with `get_statement_history`, then pass its `thread_id` and `event_id` to `get_statement_stages` as `thread_id` and `statement_event_id`.
- Check `get_slow_log` after running the [demo query](../README.md#local-compose-monitoring).

### 🔍 **Exploratory Analysis**
Use these patterns to understand your database structure and status:

```
"What databases exist and how much storage do they use?"
"Show me the MySQL server version and configuration status"
"List all tables in the test_ecommerce database with their sizes"
"Display the schema structure of the test_ecommerce.customers table"
"What users exist and what are their privileges?"
```

### 📊 **Performance Monitoring**
Monitor database performance and identify optimization opportunities:

```
"Show current active connections and their activity"
"Display MySQL server performance metrics and status"
"Which tables are using the most storage space?"
"Analyze index usage and efficiency in the test_ecommerce database"
"What are the current server status variables?"
```

### 🎯 **Capacity Planning**
Understand storage usage and plan for growth:

```
"Show database storage usage across all databases"
"Compare estimated database size with the snapshot I supplied."
"Analyze storage efficiency and data/index ratios"
"Display comprehensive size analysis for the test_inventory database"
```

### 🔧 **Administration & Maintenance**
Administrative tasks and system analysis:

```
"Show all MySQL users and their host permissions"
"Display detailed schema information for the test_analytics database"
"What is the current connection status and process list?"
"Analyze table structures and relationships in the test_hr database"
```

<a id="tools"></a>

## Tool reference

Copy a quoted request into your MCP client. Check the tool call and its arguments before interpreting the response. Replace `test_ecommerce` with a visible schema if you use another server. The examples assume the [Compose demo](../README.md#local-compose-monitoring).

- **Versions and privileges.** Unless specified, examples target the [tested MySQL releases](configuration.md#mysql-compatibility) with the relevant [read privileges](configuration.md#least-privilege-account). Other sessions may require PROCESS. Performance Schema (PS) results depend on enabled instruments and consumers.
- **Inputs.** Required arguments are marked. Unmarked arguments are optional. An equals sign shows the default. Choose a positive limit. The default is 20 where available. New diagnostic lists accept 1–500. A limited list may omit relevant rows.
- **Scope.** In server, account and session tools, database_name selects a connection database. It does not isolate server counters. A digest groups statements by normalized SQL. Histories contain individual events and roll over. Monitoring queries can appear in both.
- **Sensitive results.** SQL text, row keys, plans, account details, paths and logs can reach the client even if omitted from the summary. Use a trusted client and avoid raw text unless needed.

[Server and instrumentation](#overview) · [Sessions, transactions and locks](#sessions) · [SQL performance and execution history](#statements) · [InnoDB, memory and I/O](#engine) · [Databases and object definitions](#schema) · [Space and indexes](#storage) · [Replication, logs and recovery](#replication) · [Accounts and privileges](#accounts)

<a id="overview"></a>

### Server and instrumentation

#### `get_server_info` — Identify the server

**Inputs** `database_name`

> Use get_server_info. Show the version, uptime and default storage engine.

The connection details show configured defaults. Omit host and account details from shared reports.

#### `get_monitoring_capabilities` — Check data collection

**Inputs** None

> Use get_monitoring_capabilities. List disabled consumers, enabled wait instruments and the slow log destination.

Compare enabled and timed counts by family. Visible sources may still require grants.

#### `get_mysql_config` — Find global settings

**Inputs** `database_name`, `search_term`

> Use get_mysql_config. Search for max_connections and show the exact global setting.

search_term uses LIKE. The result is a configured limit. Use server status for observed connections.

#### `get_server_status` — Read counters and gauges

**Inputs** `database_name`, `search_term`, `scope=global`

> Use get_server_status. Find Threads_connected with scope=global and explain its unit.

Global is the default. Session scope (session) opens a fresh monitoring connection. This gauge counts current connections.

#### `get_server_health` — Check current load

**Inputs** None

> Use get_server_health. Show connection utilization, running threads and current row lock waits. Separate cumulative counters.

Use a baseline for aborted connections and disk temporary tables. A snapshot alone cannot establish a trend.

#### `get_server_metrics` — Measure rates

**Inputs** `interval_seconds=1`

> Use get_server_metrics. Measure QPS, TPS, row reads and changes over five seconds.

Choose 1–60 seconds. QPS uses Questions and includes monitoring traffic. TPS needs transaction instrumentation. Discard reset samples.

#### `get_configuration_advisor` — Review configuration tuning evidence

**Inputs** `category=all`, `interval_seconds=10`

> Use get_configuration_advisor over ten seconds for all categories. Separate observed issues from follow-up checks.

> Which MySQL settings should I look at first to improve performance, and why?

Choose `all` or one category. Use `connections` for limits and refusals, `memory` for internal temporary tables,
`innodb` for the buffer pool and redo log, `cache` for table and thread caches, or `durability` for commit and binary log sync settings.

The tool samples global Performance Schema settings and status twice, 1–60 seconds apart, including monitoring traffic.
It stops diagnosis on missing required values, observed server or selected setting changes, or detected counter resets.
Ratios with zero denominators are unavailable. Repeat at peak load and check host resources.
The tool neither changes settings nor calculates optimal values.

<a id="sessions"></a>

### Sessions, transactions and locks

#### `get_active_connections` — Find active work

**Inputs** `database_name`, `user_filter`, `db_filter`

> Use get_active_connections. Filter active sessions by db_filter=test_ecommerce. Show IDs and state durations.

user_filter and db_filter match substrings. database_name selects the connection database. SQL previews are truncated.

#### `get_connection_info` — Inspect idle connections

**Inputs** `database_name`

> Use get_connection_info. Show visible client connections and separate Sleep from active work.

The duration describes the current state. A sleeping connection may hold an open transaction.

#### `get_connection_summary` — Locate connection hotspots

**Inputs** `limit=20`

> Use get_connection_summary. Rank the ten largest user, host and database groups by sessions. Include idle counts.

The global count and limit repeat in each row. Never add those columns across groups.

#### `get_transactions` — Find open transactions

**Inputs** `limit=20`

> Use get_transactions. Show the ten oldest open InnoDB transactions, age and rows locked or modified.

PROCESS may be required. An idle transaction can have a NULL current query.

#### `get_transaction_history` — Review transaction outcomes

**Inputs** `thread_id`, `limit=20`

> Use get_transaction_history. List the last ten completed transactions with state, duration and isolation level.

Requires events_transactions_history_long. Filter by Performance Schema thread_id to follow one thread.

#### `get_lock_monitoring` — Inspect data locks

**Inputs** `database_name`

> Use get_lock_monitoring. Separate granted and waiting locks on test_ecommerce objects and show connection IDs.

Omit the schema to inspect all visible schemas. MySQL 5.7 exposes contended locks only. Lock data may include key values.

#### `get_lock_waits` — Match blockers and waiters

**Inputs** `limit=20`

> Use get_lock_waits. Show waiting_pid, blocking_pid, locked table and wait age for the ten longest waits.

Needs sys.innodb_lock_waits. A blocker can be idle. No rows after release is expected.

#### `get_metadata_locks` — Inspect metadata requests

**Inputs** `limit=20`

> Use get_metadata_locks. Show pending metadata requests first and list the owners of locks on the same objects.

Requires metadata lock instrumentation. A shared object name alone does not prove which session blocks a request.

#### `get_ddl_progress` — Track ALTER TABLE

**Inputs** `limit=20`

> Use get_ddl_progress. Report live InnoDB ALTER TABLE stages, completed work and estimated percentage.

Requires events_stages_current and InnoDB ALTER instrumentation. NULL means no usable estimate. Even 100% does not confirm completion.

<a id="statements"></a>

### SQL performance and execution history

#### `get_slow_queries` — Rank statement patterns

**Inputs** `database_name`, `limit=20`, `sort_by=total`

> Use get_slow_queries. Rank ten test_ecommerce digests by sort_by=maximum. Include executions and average seconds.

Choose total, average, maximum or count. Filtering uses the statement’s default schema. Fast queries also contribute to these totals.

#### `get_slow_log` — Read recorded slow statements

**Inputs** `include_sql=false`, `limit=20`

> Use get_slow_log. Show the last five slow log entries with query time, lock time and rows examined. Hide SQL text.

Requires slow_query_log, TABLE output and SELECT on mysql.slow_log. Sorting a large log can be expensive.

#### `get_statement_cpu` — Rank cumulative CPU use

**Inputs** `limit=20`

> Use get_statement_cpu. Show the ten highest CPU patterns and execution counts. Report missing measurements.

Requires MySQL 8.0.28+, events_statements_cpu and digest collection. CPU seconds differ from elapsed seconds.

#### `get_statement_history` — Find individual executions

**Inputs** `thread_id`, `database_name`, `include_sql=false`, `limit=20`

> Use get_statement_history. List ten recent test_ecommerce statements with thread_id, event_id, duration and errors.

Requires events_statements_history_long. Only statement/sql events appear. The default schema filter is optional. Raw text requires include_sql=true.

#### `get_statement_stages` — Break down a statement

**Inputs** `thread_id`, `statement_event_id`, `limit=20`

> Use get_statement_stages. Show the last twenty completed SQL stages grouped by thread_id and statement_event_id.

Requires events_stages_history_long. To isolate one SQL execution, pass its thread_id and event_id from statement history as thread_id and statement_event_id.

#### `get_query_execution_plan` — Explain a live query

**Inputs** `connection_id` (required)

> Find a running SELECT with get_active_connections. Pass its backend connection ID to get_query_execution_plan and explain the plan. Stop if none exists.

Requires a positive MySQL connection ID and an explainable statement. It may finish before EXPLAIN. Other sessions may require PROCESS.

#### `get_full_table_scans` — Identify scan activity

**Inputs** `by_table=false`, `limit=20`

> Use get_full_table_scans. Find ten SQL patterns with high scan counts. Compare rows examined and executions.

by_table=true reports fetches without an index by table. These summaries do not map each statement to one table.

#### `get_statement_errors` — Locate SQL failures

**Inputs** `limit=20`

> Use get_statement_errors. Rank ten SQL patterns by errors and show warnings and last_seen.

last_seen is the most recent observation of the pattern. It may be a successful execution.

<a id="engine"></a>

### InnoDB, memory and I/O

#### `get_innodb_status` — Inspect the engine snapshot

**Inputs** None

> Use get_innodb_status. Summarize current InnoDB waits and any retained deadlock. Omit SQL literals and row contents.

May require PROCESS. The latest detected deadlock can predate the current incident.

#### `get_buffer_pool_stats` — Inspect page usage

**Inputs** `limit=20`

> Use get_buffer_pool_stats. Compare free and dirty pages by pool and report the hit rate per thousand.

Values are pages. Divide engine_hit_per_mille by ten for percent.

#### `get_innodb_metrics` — Check engine counters

**Inputs** `limit=20`

> Use get_innodb_metrics. Inspect up to 200 metrics. Summarize enabled purge, redo and checkpoint counters.

Check status and reset times before comparing counts. Disabled counters may be stale.

#### `get_memory_usage` — Find large allocations

**Inputs** `by_thread=false`, `limit=20`

> Use get_memory_usage. Set by_thread=true and list ten thread and event pairs with the largest current allocations.

The default groups by event across threads. Only instrumented allocations appear. Peaks can occur at different times.

#### `get_table_io_stats` — Compare table access

**Inputs** `database_name`, `limit=20`

> Use get_table_io_stats. Rank ten test_ecommerce tables by cumulative I/O wait and compare reads with writes.

Omitting the schema includes all except performance_schema. Reads include fetches and writes include inserts, updates and deletes. Avoid double counting.

#### `get_file_io_stats` — Locate file waits

**Inputs** `limit=20`

> Use get_file_io_stats. Show the ten files with the highest cumulative wait and compare bytes read and written. Hide directory names.

File counters describe instrumented MySQL activity. Host disk utilization requires separate telemetry.

#### `get_wait_events` — Rank wait categories

**Inputs** `limit=20`

> Use get_wait_events. Show ten non-idle wait types by total duration, count and longest individual wait.

Idle events are excluded. Check instrumentation coverage and uptime before comparing totals.

#### `get_wait_history` — Inspect individual waits

**Inputs** `thread_id`, `limit=20`

> Use get_wait_history. Show twenty recent non-idle waits with thread ID, operation and duration.

Requires events_waits_history_long. Use thread_id to narrow the sample. Short waits can quickly fill the buffer.

<a id="schema"></a>

### Databases and object definitions

#### `get_database_list` — Discover databases

**Inputs** `database_name`

> Use get_database_list. List user databases with character sets, collations and estimated sizes.

The four system schemas are excluded. database_name selects the connection only. A zero size can reflect unavailable statistics.

#### `get_current_database_info` — Summarize one database

**Inputs** `database_name`

> Use get_current_database_info. Summarize the character set, table count and engines for test_ecommerce.

Defaults to the connection database. Confirm the database before interpreting totals.

#### `get_table_list` — List tables or views

**Inputs** `database_name`, `table_type`

> Use get_table_list. Use table_type=BASE TABLE in test_ecommerce. Show engines and estimated rows.

VIEW selects views. With no database argument the default database is tried before a cross-schema listing.

#### `get_table_schema_info` — Inspect columns and keys

**Inputs** `table_name` (required), `database_name`

> Use get_table_schema_info. Describe test_ecommerce.orders and explain how customer_id relates to customers.

Supply the table and database separately. An empty table_name requests a database overview.

#### `get_table_ddl` — Read the creation definition

**Inputs** `table_name` (required), `database_name`

> Use get_table_ddl. Show the CREATE TABLE definition for test_ecommerce.orders and summarize its foreign keys.

Uses SHOW CREATE TABLE. Views may require SHOW VIEW. Inspect definitions privately before sharing.

#### `get_partition_info` — Check partition layout

**Inputs** `database_name`, `limit=20`

> Use get_partition_info. List visible partitions with their method, bounds and estimated sizes.

All visible schemas by default. Only partitioned tables appear. The demo can return no rows.

#### `get_stored_objects` — Inventory stored objects

**Inputs** `database_name`, `include_body=false`, `limit=20`

> Use get_stored_objects. List routines, triggers and events in test_ecommerce without returning their bodies.

Omit database_name for all visible schemas. include_body=true may expose literals. Object visibility depends on grants.

<a id="storage"></a>

### Space and indexes

#### `get_database_size_info` — Compare database sizes

**Inputs** `database_name`

> Use get_database_size_info. Compare estimated data and index sizes across all user databases.

Counts base tables. Specify database_name to restrict the aggregation to one schema.

#### `get_table_size_info` — Find large tables

**Inputs** `database_name`, `limit=20`

> Use get_table_size_info. Rank five test_ecommerce tables by estimated size, separating data and index sizes.

The default database takes precedence when omitted. Small values may round to zero.

#### `get_tablespace_info` — Compare file allocation

**Inputs** `limit=20`

> Use get_tablespace_info. Show the ten largest InnoDB tablespaces by allocated bytes with their file sizes.

Allocation and file size can differ. Neither measures free space on the host.

#### `get_storage_growth` — Compare size snapshots

**Inputs** `database_name`, `previous`

> Use get_storage_growth. Take a test_ecommerce sample, wait two seconds, then pass its snapshot object as previous to a second call. Report the change in bytes.

Use the same server, database and privileges with an older sample. No history is stored. Statistics may be cached.

#### `get_index_usage_stats` — Inspect index activity

**Inputs** `database_name`, `limit=20`, `include_usage=true`

> Use get_index_usage_stats. Show 30 index column rows for test_ecommerce. Compare estimated selectivity with observed fetches.

Per-index counts repeat for each column. include_usage=false requests metadata only. Check for a fallback warning.

#### `get_unused_indexes` — Review zero-fetch candidates

**Inputs** `limit=20`

> Use get_unused_indexes. Find ten secondary indexes with zero observed fetches and explain what evidence is missing before removal.

Check uptime, resets, collection coverage and infrequent jobs. Zero fetches alone cannot justify removal.

#### `get_redundant_indexes` — Compare overlapping keys

**Inputs** `limit=20`

> Use get_redundant_indexes. Pair each redundant index candidate with its covering index and compare column order.

Requires sys.schema_redundant_indexes. Inspect uniqueness and foreign key dependencies separately.

<a id="replication"></a>

### Replication, logs and recovery

#### `get_replication_status` — Inspect replication channels

**Inputs** None

> Use get_replication_status. For each channel report receiver and applier state, lag and last errors. Redact endpoints.

Requires replication status access. Standalone servers can return no rows. NULL lag is unknown.

#### `get_group_replication_status` — Inspect group membership

**Inputs** None

> Use get_group_replication_status. List Group Replication members and their states. Include roles only where returned.

Requires access to replication_group_members. Empty or offline results do not establish a working group.

#### `get_gtid_status` — Review global transaction IDs

**Inputs** None

> Use get_gtid_status. Show GTID mode and consistency, then summarize executed and purged sets.

One server’s sets alone cannot establish whether a replica has caught up.

#### `get_binary_logs` — Inspect binary log retention

**Inputs** `limit=20`

> Use get_binary_logs. Check binary logging and retention, then show the current position and five newest files if enabled.

When disabled only settings appear. File and position queries need privileges such as REPLICATION CLIENT and may straddle rotation.

#### `get_backup_readiness` — Check recovery prerequisites

**Inputs** None

> Use get_backup_readiness. Review point-in-time recovery settings. Separate durability settings from missing backup evidence.

Check log_bin, sync_binlog and innodb_flush_log_at_trx_commit. Verify backup completion and restore tests externally.

#### `get_error_log` — Inspect server errors

**Inputs** `include_message=false`, `limit=20`

> Use get_error_log. Summarize the latest ten server log entries by priority, code and subsystem without message text.

Requires MySQL 8.0.22+ and a compatible log sink. include_message=true can expose sensitive details.

<a id="accounts"></a>

### Accounts and privileges

#### `get_user_list` — Review account state

**Inputs** `database_name`

> Use get_user_list. Summarize account locks, password expiration and authentication plugins without exposing credentials.

Requires mysql.user access. database_name only selects the connection. Use a grants query for privileges.

#### `get_user_privileges` — Read grants

**Inputs** `user`, `host`, `role`, `role_host`

> Use get_user_privileges. Show the current MCP database account’s grants grouped by scope.

Supply user and host together for another account. On MySQL 8+, pass role and role_host together to expand one granted role.

#### `get_security_audit` — Review high-risk account settings

**Inputs** `limit=20`

> Use get_security_audit. Flag unlocked accounts with broad static privileges or unrestricted hosts. Explain what still needs review.

Requires mysql.user. Roles are not expanded. Empty authentication data can reflect an external plugin.

<a id="scenarios"></a>

## Operational scenarios

Copy one request at a time. Ask the client to name the tools used and flag missing evidence. Review any changes separately.

### Health check

> Check the current server and instrumentation first. Report connection utilization, running threads, current row waits and a five-second QPS/TPS sample. Label gauges, rates and cumulative counters. For each concern, state the evidence and one follow-up check.

### Slow responses

> Investigate slow responses in test_ecommerce. Compare active sessions and blockers with recent SQL, total digest time, CPU, scan indicators and file waits. State which results are server-wide. Separate current evidence from older activity and rank hypotheses by supporting evidence.

### Blocking and deadlocks

> Find current InnoDB waiters and blockers, then match connection IDs to open transactions. Check pending metadata locks separately. Compare any retained deadlock with this incident using the available times. Do not terminate sessions or expose row data.

### Index review

> Inspect test_ecommerce.orders. Compare index definitions and observed fetches with zero-fetch and overlapping candidates. Check foreign keys, uniqueness, uptime and collection coverage. List the evidence needed before proposing a change.

### Replication incident

> Inspect every visible replication channel. List the receiver and applier states, delay, last errors and GTID settings. Check group membership if relevant. Distinguish an unavailable channel from a measured zero delay. Do not start or stop replication.

### Access review

> Review account status and broad static privileges. Inspect the grants of the current MCP account and identify any roles that need expansion. Explain what the account cannot inspect. Omit passwords, hashes and unnecessary account identifiers.

### Capacity and recovery

> Compare estimated schema sizes, the largest tables, tablespaces and binary log retention. Use an earlier matching snapshot if supplied. Check recovery settings and list the backup records, restore tests and host free-space metrics still needed.

<a id="labs"></a>

## Local exercises

Use the bundled **disposable demo only**. Run the SQL in the MySQL client, outside MCP. From the project root, open a terminal for each session and run the following command. Enter the demo root password at the prompt, never in chat. Check that the client is connected to the intended demo and that the table has a row.

```bash
docker compose exec mysql mysql --protocol=socket --host=localhost -uroot -p test_ecommerce
```

```sql
SELECT VERSION(), DATABASE(), CONNECTION_ID();
SELECT id FROM customers ORDER BY id LIMIT 1;
```

### Generate a slow log entry and CPU activity

Check the log destination and threshold with `get_monitoring_capabilities`. With the [demo settings](configuration.md#mysql-compatibility), run this once in the MySQL client.

```sql
SELECT BENCHMARK(50000, SHA2('monitoring-test', 256)), SLEEP(1.1);
```

> Call get_slow_log for five recent entries, then get_statement_history for test_ecommerce. Compare the measured duration with the configured one-second threshold. Check get_statement_cpu for cumulative CPU where available. Keep raw SQL hidden.

The sleep increases wall time. The hash loop consumes CPU. A new pattern may rank below the requested top N. For a particular execution, use its thread and event IDs to check stages before their history expires.

### Observe a lock wait

Use **two separate MySQL sessions** with different connection IDs. Keep both open. The row lock can block other work until released.

**Session A** acquires the lock. Wait for the row before continuing.

```sql
START TRANSACTION;
SELECT id FROM customers ORDER BY id LIMIT 1 FOR UPDATE;
```

**Session B** requests the same lock. Leave the query waiting.

```sql
START TRANSACTION;
SELECT id FROM customers ORDER BY id LIMIT 1 FOR UPDATE;
```

**MCP chat** while B is waiting

> Use get_lock_waits to show blocking_pid and waiting_pid for test_ecommerce.customers. Cross-check get_transactions and get_lock_monitoring for test_ecommerce. Report any missing evidence.

Expect A as the blocker and B as the waiter. This is a one-way wait. No deadlock is expected. If B times out, the pair can disappear before observation.

**Always clean up**, including after a failure. Run the following in A first, then separately in B once its command returns or times out.

```sql
ROLLBACK;
```

Repeat the wait query and verify that this pair has disappeared. Close both clients with `exit`.

<a id="results"></a>

## Interpreting results

| Observation | Next check |
| --- | --- |
| No tool call or the wrong tool | Check the client’s call trace, enabled integration and registered name. Retry the single-tool request. |
| Empty result | Check scope, privileges and instrumentation. A standalone server, a released lock or an overwritten history can explain missing rows. |
| Disabled or unsupported | Check the [version matrix](configuration.md#mysql-compatibility), consumers, instruments and log destinations. Record the value as unavailable. |
| Access denied | Check the account, selected database and [required grants](configuration.md#least-privilege-account). Avoid broad grants. |
| Truncated results | Narrow the scope if supported or increase limit within the tool’s range. |
| SQL error or inconsistent values | Keep the sanitized error, version, tool name and arguments. Avoid drawing conclusions from partial data. |
