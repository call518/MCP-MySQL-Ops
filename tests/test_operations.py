"""Tests for operational diagnostics."""
from unittest.mock import AsyncMock

import pytest

from mcp_mysql_ops import mcp_main as server


async def test_report_limit(monkeypatch):
    query = AsyncMock(return_value=[{"id": 1}, {"id": 2}])
    monkeypatch.setattr(server, "execute_query", query)
    result = await server._report("Rows", "SELECT id FROM t", limit=1)
    assert "truncated" in result and "id: 2" not in result
    query.assert_awaited_once_with("SELECT id FROM t LIMIT %s", [2])
    with pytest.raises(ValueError):
        await server._report("Rows", "SELECT id FROM t", limit=0)
    query.side_effect = RuntimeError("denied")
    with pytest.raises(RuntimeError, match="denied"):
        await server._report("Rows", "SELECT id FROM t")


async def call(name, **kwargs):
    tool = getattr(server, name)
    return await getattr(tool, "fn", tool)(**kwargs)


async def test_transactions(setup_env):
    result = await call("get_transactions")
    assert result and not result.startswith("Error retrieving"), result
    assert "transactions" in result, result


async def test_lock_waits(setup_env):
    result = await call("get_lock_waits")
    assert result and not result.startswith("Error retrieving"), result
    assert "lock waits" in result, result


async def test_metadata_locks(setup_env):
    result = await call("get_metadata_locks")
    assert result and not result.startswith("Error retrieving"), result
    assert "metadata locks" in result, result


async def test_innodb_status(setup_env):
    result = await call("get_innodb_status")
    assert result and not result.startswith("Error retrieving"), result
    assert "INNODB MONITOR OUTPUT" in result, result


async def test_buffer_pool_stats(setup_env):
    result = await call("get_buffer_pool_stats")
    assert result and not result.startswith("Error retrieving"), result
    assert "total_pages" in result, result


async def test_innodb_metrics(setup_env):
    result = await call("get_innodb_metrics")
    assert result and not result.startswith("Error retrieving"), result
    assert "subsystem" in result, result


async def test_connection_summary(setup_env):
    result = await call("get_connection_summary")
    assert result and not result.startswith("Error retrieving"), result
    assert "sessions" in result, result


async def test_wait_events(setup_env):
    result = await call("get_wait_events")
    assert result and not result.startswith("Error retrieving"), result
    assert "wait events" in result, result


async def test_file_io_stats(setup_env):
    result = await call("get_file_io_stats")
    assert result and not result.startswith("Error retrieving"), result
    assert "file io stats" in result, result


async def test_memory_usage(setup_env):
    result = await call("get_memory_usage", by_thread=True)
    assert result and not result.startswith("Error retrieving"), result
    assert "Instrumented memory" in result, result


async def test_replication_status(setup_env):
    result = await call("get_replication_status")
    assert result and not result.startswith("Error retrieving"), result
    assert "Replication channels" in result, result


async def test_group_replication_status(setup_env):
    result = await call("get_group_replication_status")
    assert result and not result.startswith("Error retrieving"), result
    assert "Group Replication" in result, result


async def test_gtid_status(setup_env):
    result = await call("get_gtid_status")
    assert result and not result.startswith("Error retrieving"), result
    assert "gtid_mode" in result, result


async def test_binary_logs(setup_env):
    result = await call("get_binary_logs")
    assert result and not result.startswith("Error retrieving"), result
    assert "log_bin" in result, result


async def test_backup_readiness(setup_env):
    result = await call("get_backup_readiness")
    assert result and not result.startswith("Error retrieving"), result
    assert "log_bin" in result, result


async def test_error_log(setup_env):
    result = await call("get_error_log")
    assert result and not result.startswith("Error retrieving"), result
    assert ("Requires" if setup_env[0] == 5 else "Server error log") in result, result


async def test_slow_log(setup_env):
    result = await call("get_slow_log")
    assert result and not result.startswith("Error retrieving"), result
    assert "Slow log" in result, result


async def test_tablespace_info(setup_env):
    result = await call("get_tablespace_info")
    assert result and not result.startswith("Error retrieving"), result
    assert "allocated_size" in result, result


async def test_unused_indexes(setup_env):
    result = await call("get_unused_indexes")
    assert result and not result.startswith("Error retrieving"), result
    assert "unused indexes" in result, result


async def test_redundant_indexes(setup_env):
    result = await call("get_redundant_indexes")
    assert result and not result.startswith("Error retrieving"), result
    assert "redundant indexes" in result, result


async def test_full_table_scans(setup_env):
    result = await call("get_full_table_scans")
    assert result and not result.startswith("Error retrieving"), result
    assert "scan indicators" in result, result
    assert "Table fetches" in await call("get_full_table_scans", by_table=True)


async def test_statement_errors(setup_env):
    result = await call("get_statement_errors")
    assert result and not result.startswith("Error retrieving"), result
    assert "statement errors" in result, result


async def test_partition_info(setup_env):
    result = await call("get_partition_info", database_name="testdb")
    assert result and not result.startswith("Error retrieving"), result
    assert "Partitions" in result, result


async def test_stored_objects(setup_env):
    result = await call("get_stored_objects", database_name="testdb", include_body=True)
    assert result and not result.startswith("Error retrieving"), result
    assert "Stored objects" in result, result


async def test_user_privileges(setup_env):
    result = await call("get_user_privileges")
    assert result and not result.startswith("Error retrieving"), result
    assert "GRANT" in result, result
    with pytest.raises(ValueError):
        await call("get_user_privileges", user="missing_host")


async def test_security_audit(setup_env):
    result = await call("get_security_audit")
    assert result and not result.startswith("Error retrieving"), result
    assert "security audit" in result, result


async def test_monitoring_capabilities(setup_env):
    result = await call("get_monitoring_capabilities")
    assert result and not result.startswith("Error retrieving"), result
    assert "Instrumentation" in result, result


async def test_server_health(setup_env):
    result = await call("get_server_health")
    assert result and not result.startswith("Error retrieving"), result
    assert "connection_pct" in result, result


async def test_statement_cpu(setup_env):
    result = await call("get_statement_cpu")
    assert result and not result.startswith("Error retrieving"), result
    assert "Statement CPU" in result, result


async def test_server_metrics(setup_env):
    result = await call("get_server_metrics")
    assert result and not result.startswith("Error retrieving"), result
    assert "QPS" in result, result


@pytest.mark.parametrize("last_id,questions,reason", [
    ("a", 9, "reset"), ("b", 12, "changed"),
])
async def test_invalid_sample(monkeypatch, last_id, questions, reason):
    def sample(uuid, value):
        return [
            {"server_id": uuid, "metric": name, "value": count}
            for name, count in {
                "Questions": value, "Uptime": 20, "Uptime_since_flush_status": 20
            }.items()
        ]

    query = AsyncMock(side_effect=[sample("a", 10), sample(last_id, questions)])
    monkeypatch.setattr(server, "execute_query", query)
    monkeypatch.setattr(server.asyncio, "sleep", AsyncMock())
    assert reason in await call("get_server_metrics")


async def test_ddl_quotes_identifier(monkeypatch):
    query = AsyncMock(return_value=[])
    monkeypatch.setattr(server, "execute_query", query)
    await call("get_table_ddl", table_name="a`b")
    query.assert_awaited_once_with("SHOW CREATE TABLE `a``b`", database=None)


@pytest.mark.parametrize("value", [0, -1, True, "1 SELECT 2"])
async def test_plan_id(value):
    with pytest.raises(ValueError):
        await call("get_query_execution_plan", connection_id=value)


async def test_growth(setup_env):
    import json

    data = json.loads(await call("get_storage_growth"))
    sample = data["snapshot"]
    assert sample["db"] == "testdb" and sample["tables_seen"] > 0
    sample["sampled_at"] -= 10
    growth = json.loads(await call("get_storage_growth", previous=sample))
    assert growth["elapsed_seconds"] >= 10 and "estimated_change_bytes" in growth
    sample["db"] = "other"
    with pytest.raises(ValueError):
        await call("get_storage_growth", previous=sample)


async def test_index_metadata_survives_denied_usage(monkeypatch):
    query = AsyncMock(side_effect=[PermissionError("denied"), [{"index_name": "idx"}]])
    monkeypatch.setattr(server, "execute_query", query)
    result = await call("get_index_usage_stats", database_name="testdb")
    assert "idx" in result and "usage unavailable: denied" in result
    assert "performance_schema" not in query.await_args.args[0]


@pytest.mark.parametrize("name", ["slow_queries", "lock_monitoring", "table_io_stats"])
async def test_disabled_collection(monkeypatch, name):
    check = AsyncMock(return_value=False)
    monkeypatch.setattr(server, "check_performance_schema_enabled", check)
    monkeypatch.setattr(
        server, "ensure_min_supported_version", AsyncMock(return_value=server.MySQLVersion(8))
    )
    result = await call("get_" + name, database_name="testdb")
    assert "Performance Schema" in result
    check.assert_awaited_once_with("testdb")


@pytest.mark.parametrize("version,command,receiver,lag", [
    ((5, 7, 44), "SHOW SLAVE STATUS", "Slave_IO_Running", "Seconds_Behind_Master"),
    ((8, 0, 21), "SHOW SLAVE STATUS", "Slave_IO_Running", "Seconds_Behind_Master"),
    ((8, 0, 22), "SHOW REPLICA STATUS", "Replica_IO_Running", "Seconds_Behind_Source"),
    ((8, 4, 0), "SHOW REPLICA STATUS", "Replica_IO_Running", "Seconds_Behind_Source"),
])
async def test_replication_failure(monkeypatch, version, command, receiver, lag):
    monkeypatch.setattr(
        server, "ensure_min_supported_version",
        AsyncMock(return_value=server.MySQLVersion(*version)),
    )
    query = AsyncMock(return_value=[{
        "Channel_Name": "test_channel", receiver: "No", lag: None,
        "Last_IO_Error": "connection interrupted", "Source_User": "excluded",
    }])
    monkeypatch.setattr(server, "execute_query", query)
    result = await call("get_replication_status")
    query.assert_awaited_once_with(command)
    assert "test_channel" in result and "connection interrupted" in result
    assert f"{receiver}: No" in result and f"{lag}: None" in result
    assert "excluded" not in result


@pytest.mark.parametrize("tool,flag,column", [
    ("get_slow_log", "include_sql", "sql_text"),
    ("get_error_log", "include_message", "data"),
])
async def test_log_content_requires_opt_in(monkeypatch, tool, flag, column):
    monkeypatch.setattr(
        server, "ensure_min_supported_version",
        AsyncMock(return_value=server.MySQLVersion(8, 4)),
    )
    monkeypatch.setattr(
        server, "execute_single_query",
        AsyncMock(return_value={"enabled": 1, "output": "FILE,TABLE"}),
    )
    query = AsyncMock(return_value=[])
    monkeypatch.setattr(server, "execute_query", query)
    await call(tool)
    assert column not in query.await_args.args[0].split("FROM")[0]
    await call(tool, **{flag: True})
    assert column in query.await_args.args[0].split("FROM")[0]


async def test_role_expansion_binds_both_accounts(monkeypatch):
    monkeypatch.setattr(
        server, "ensure_min_supported_version",
        AsyncMock(return_value=server.MySQLVersion(8)),
    )
    query = AsyncMock(return_value=[])
    monkeypatch.setattr(server, "execute_query", query)
    await call(
        "get_user_privileges", user="o'brien", host="localhost",
        role="reader", role_host="%",
    )
    query.assert_awaited_once_with(
        "SHOW GRANTS FOR %s@%s USING %s@%s", ["o'brien", "localhost", "reader", "%"]
    )


@pytest.mark.parametrize("name", [
    "get_statement_history", "get_transaction_history", "get_wait_history",
    "get_statement_stages", "get_ddl_progress",
])
async def test_event_collection_disabled(monkeypatch, name):
    query = AsyncMock(return_value=[{"name": "global_instrumentation", "enabled": "NO"}])
    monkeypatch.setattr(server, "execute_query", query)
    result = await call(name)
    assert "global_instrumentation" in result and "disabled" in result
    assert query.await_count == 1


async def test_stage_identity_requires_thread():
    with pytest.raises(ValueError):
        await call("get_statement_stages", statement_event_id=10)


async def test_instrumented_events(setup_env):
    # One known statement produces a digest, stages, a transaction and a slow log row.
    sample = await server.execute_single_query(
        """SELECT t.thread_id AS tid, SLEEP(1.1) AS slept,
                  BENCHMARK(10000, SHA2('monitoring', 256)) AS computed
           FROM performance_schema.threads t JOIN customers c ON c.id = 1
           WHERE t.processlist_id = CONNECTION_ID()"""
    )
    thread_id = sample["tid"]
    history = await call(
        "get_statement_history", database_name="testdb", thread_id=thread_id, limit=1
    )
    assert "BENCHMARK" in history.upper() and "sql_text:" not in history, history
    assert "monitoring" not in history
    event = await server.execute_single_query(
        """SELECT event_id FROM performance_schema.events_statements_history_long
           WHERE thread_id = %s AND event_name = 'statement/sql/select'
           ORDER BY event_id DESC LIMIT 1""",
        [thread_id],
    )
    stages = await call(
        "get_statement_stages", thread_id=thread_id, statement_event_id=event["event_id"]
    )
    assert "stage/sql/" in stages, stages
    assert "COMMITTED" in await call("get_transaction_history", thread_id=thread_id)
    assert "wait/" in await call("get_wait_history")
    assert "query_time" in await call("get_slow_log")
    cpu = await call("get_statement_cpu", limit=1)
    if setup_env[0] == 5:
        assert "requires MySQL 8.0.28+" in cpu
    else:
        assert "cpu_sec:" in cpu and float(cpu.split("cpu_sec: ")[1]) > 0, cpu


async def test_monitoring_details(setup_env):
    capabilities = await call("get_monitoring_capabilities")
    for label in ("stage/sql", "wait/synch/mutex", "wait/synch/rwlock", "long_query_time"):
        assert label in capabilities
    ddl = await call("get_ddl_progress")
    assert "InnoDB ALTER TABLE progress" in ddl


async def test_shared_monitoring_config(setup_env):
    """Check effective server values, including the two optional startup options."""
    major, minor, _ = setup_env
    settings = await server.execute_single_query(
        """SELECT VERSION() AS release_name, @@performance_schema AS ps,
                  @@global.slow_query_log AS slow_enabled,
                  @@global.log_output AS destinations,
                  @@global.long_query_time AS threshold,
                  @@global.min_examined_row_limit AS minimum_rows"""
    )
    assert settings["release_name"].startswith(f"{major}.{minor}.")
    assert settings["ps"] == settings["slow_enabled"] == 1
    assert set(settings["destinations"].split(",")) == {"FILE", "TABLE"}
    assert settings["threshold"] == 1 and settings["minimum_rows"] == 0
    consumers = await server.execute_query(
        "SELECT name, enabled FROM performance_schema.setup_consumers"
    )
    enabled = {r["name"] for r in consumers if r["enabled"] == "YES"}
    required = {"global_instrumentation", "thread_instrumentation", "statements_digest"}
    assert required <= enabled
    for family in ("statements", "transactions", "waits", "stages"):
        for mode in ("current", "history", "history_long"):
            assert f"events_{family}_{mode}" in enabled
    expiry = await server.execute_single_query(
        "SHOW GLOBAL VARIABLES LIKE 'information_schema_stats_expiry'"
    )
    if major == 5:
        assert expiry is None
        assert all(r["name"] != "events_statements_cpu" for r in consumers)
    else:
        assert expiry["Value"] == "0"
        assert "events_statements_cpu" in enabled
    for pattern in (
        "statement/sql/%",
        "stage/%",
        "wait/synch/%",
        "wait/io/%",
        "wait/lock/%",
        "transaction",
        "memory/%",
    ):
        counts = await server.execute_single_query(
            """SELECT COUNT(*) AS total, SUM(enabled = 'YES') AS active_count,
                      SUM(timed = 'YES') AS timed_count
               FROM performance_schema.setup_instruments WHERE name LIKE %s""",
            [pattern],
        )
        assert counts["total"] == counts["active_count"] > 0, pattern
        if pattern != "memory/%":
            assert counts["timed_count"] == counts["total"], pattern
