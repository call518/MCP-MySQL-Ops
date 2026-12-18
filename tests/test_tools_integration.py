"""Integration tests: call every MCP tool against each MySQL version.

Requires Docker Compose test stack running (tests/docker/docker-compose.test.yml).
The session-scoped fixture in conftest.py manages the container lifecycle.
"""
import pytest

import mcp_mysql_ops.mcp_main as _mcp_main


def _fn(name: str):
    """Extract the raw callable from a FunctionTool (fastmcp >= 2.14) or return as-is."""
    tool = getattr(_mcp_main, name)
    return getattr(tool, "fn", tool)


# All @mcp.tool()-decorated functions in mcp_main.py
get_server_info = _fn("get_server_info")
get_active_connections = _fn("get_active_connections")
get_database_list = _fn("get_database_list")
get_table_list = _fn("get_table_list")
get_table_schema_info = _fn("get_table_schema_info")
get_mysql_config = _fn("get_mysql_config")
get_user_list = _fn("get_user_list")
get_server_status = _fn("get_server_status")
get_table_size_info = _fn("get_table_size_info")
get_database_size_info = _fn("get_database_size_info")
get_index_usage_stats = _fn("get_index_usage_stats")
get_connection_info = _fn("get_connection_info")
get_slow_queries = _fn("get_slow_queries")
get_table_io_stats = _fn("get_table_io_stats")
get_lock_monitoring = _fn("get_lock_monitoring")
get_current_database_info = _fn("get_current_database_info")


pytestmark = pytest.mark.asyncio


def assert_tool_result(result, tool_name):
    """Common assertions for all tool results."""
    assert isinstance(result, str), f"{tool_name} did not return a string"
    assert len(result) > 0, f"{tool_name} returned empty string"
    # Should not contain Python tracebacks
    assert "Traceback" not in result, (
        f"{tool_name} returned a traceback: {result[:500]}"
    )


# ============================================================================
# Core tools — should work on all supported MySQL versions (5.7, 8.0, 8.4)
# ============================================================================


class TestCoreTools:
    """Tools that are version-independent (or degrade gracefully)."""

    async def test_get_server_info(self, setup_env):
        major, minor, _ = setup_env
        result = await get_server_info()
        assert_tool_result(result, "get_server_info")
        # Should mention the major version somewhere in the version line
        assert f"{major}." in result, (
            f"get_server_info should mention MySQL {major}.{minor}"
        )

    async def test_get_active_connections(self, setup_env):
        result = await get_active_connections()
        assert_tool_result(result, "get_active_connections")

    async def test_get_active_connections_with_user_filter(self, setup_env):
        result = await get_active_connections(user_filter="root")
        assert_tool_result(result, "get_active_connections(user_filter)")

    async def test_get_database_list(self, setup_env):
        result = await get_database_list()
        assert_tool_result(result, "get_database_list")
        assert "testdb" in result

    async def test_get_table_list(self, setup_env):
        result = await get_table_list(database_name="testdb")
        assert_tool_result(result, "get_table_list")
        assert "customers" in result.lower() or "orders" in result.lower()

    async def test_get_table_schema_info(self, setup_env):
        result = await get_table_schema_info(
            table_name="customers", database_name="testdb"
        )
        assert_tool_result(result, "get_table_schema_info")
        assert "customer" in result.lower() or "email" in result.lower()

    async def test_get_table_schema_info_sections(self, setup_env):
        """Columns, indexes, and foreign keys are read from the rows on every
        version: unaliased information_schema columns come back lowercase on
        5.7 and uppercase on 8.0+."""
        result = await get_table_schema_info(
            table_name="orders", database_name="testdb"
        )

        assert not result.startswith("Error"), result[:300]
        for line in [
            "  total_amount decimal(10,2) NOT NULL",
            "  status varchar(20) NOT NULL DEFAULT pending (MUL)",
            "  idx_orders_customer_id (customer_id) BTREE",
            "  UNIQUE PRIMARY (id) BTREE",
            "  fk_orders_customer: customer_id -> testdb.customers.id",
        ]:
            assert line in result, f"{line!r} missing from:\n{result}"

    async def test_get_table_schema_info_unknown_table(self, setup_env):
        # Should not throw — should return a "not found" message
        result = await get_table_schema_info(
            table_name="no_such_table_xyz", database_name="testdb"
        )
        assert_tool_result(result, "get_table_schema_info(unknown)")
        assert "not found" in result.lower()

    async def test_get_mysql_config(self, setup_env):
        result = await get_mysql_config()
        assert_tool_result(result, "get_mysql_config")

    async def test_get_mysql_config_filtered(self, setup_env):
        result = await get_mysql_config(search_term="performance_schema")
        assert_tool_result(result, "get_mysql_config(filtered)")
        assert "performance_schema" in result.lower()

    async def test_get_user_list(self, setup_env):
        result = await get_user_list()
        assert_tool_result(result, "get_user_list")
        assert "root" in result.lower()

    async def test_get_server_status(self, setup_env):
        result = await get_server_status()
        assert_tool_result(result, "get_server_status")

    async def test_get_server_status_filtered(self, setup_env):
        result = await get_server_status(search_term="Uptime")
        assert_tool_result(result, "get_server_status(filtered)")

    async def test_get_table_size_info(self, setup_env):
        result = await get_table_size_info(database_name="testdb")
        assert_tool_result(result, "get_table_size_info")

    async def test_get_database_size_info(self, setup_env):
        result = await get_database_size_info()
        assert_tool_result(result, "get_database_size_info")
        assert "testdb" in result

    async def test_get_index_usage_stats(self, setup_env):
        result = await get_index_usage_stats(database_name="testdb")
        assert_tool_result(result, "get_index_usage_stats")

    async def test_get_connection_info(self, setup_env):
        result = await get_connection_info()
        assert_tool_result(result, "get_connection_info")

    async def test_get_slow_queries(self, setup_env):
        # Performance Schema is enabled in all test containers — should return data
        result = await get_slow_queries(limit=5)
        assert_tool_result(result, "get_slow_queries")

    async def test_get_table_io_stats(self, setup_env):
        result = await get_table_io_stats(limit=5)
        assert_tool_result(result, "get_table_io_stats")

    async def test_get_current_database_info(self, setup_env):
        result = await get_current_database_info(database_name="testdb")
        assert_tool_result(result, "get_current_database_info")
        assert "testdb" in result


# ============================================================================
# Version-gated tools — verify behavior across the 5.7 / 8.0+ split
# ============================================================================


class TestVersionGatedTools:
    """Tools whose SQL/output depends on MySQL version."""

    async def test_get_lock_monitoring(self, setup_env):
        """8.0+ uses performance_schema.data_locks; 5.7 reads contended locks."""
        major, _, _ = setup_env
        result = await get_lock_monitoring()
        assert_tool_result(result, "get_lock_monitoring")
        if major < 8:
            assert "5.7 reports contention only" in result


# ============================================================================
# Read-only safety: free-text arguments must never reach SQL as SQL
# ============================================================================


INJECTION_MARKER_TABLE = "ro_injection_marker"

# Each payload would create INJECTION_MARKER_TABLE if it were spliced into
# the SQL text instead of being sent as a bound parameter.
INJECTION_PAYLOADS = [
    f"x'; CREATE TABLE testdb.{INJECTION_MARKER_TABLE} (id INT); -- ",
    f"x%'; CREATE TABLE testdb.{INJECTION_MARKER_TABLE} (id INT); #",
    f"x\\'; CREATE TABLE testdb.{INJECTION_MARKER_TABLE} (id INT); -- ",
]

# Tools whose free-text search_term is used in SQL.
SEARCH_TERM_TOOLS = ["get_server_status", "get_mysql_config"]


def _marker_table_exists(port: int) -> bool:
    import pymysql

    from tests.conftest import MYSQL_DB, MYSQL_HOST, MYSQL_PASSWORD, MYSQL_USER

    conn = pymysql.connect(
        host=MYSQL_HOST,
        port=port,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM information_schema.tables "
                "WHERE table_schema=%s AND table_name=%s",
                (MYSQL_DB, INJECTION_MARKER_TABLE),
            )
            return cur.fetchone() is not None
    finally:
        conn.close()


class TestReadOnlySafety:
    """Tool arguments are bound as parameters, so they cannot add statements."""

    @pytest.mark.parametrize("tool_name", SEARCH_TERM_TOOLS)
    @pytest.mark.parametrize("payload", INJECTION_PAYLOADS)
    async def test_search_term_cannot_inject_sql(
        self, setup_env, tool_name, payload
    ):
        _, _, port = setup_env
        assert not _marker_table_exists(port), "marker table left by earlier run"

        result = await _fn(tool_name)(search_term=payload)

        assert_tool_result(result, f"{tool_name}(injection payload)")
        assert not result.startswith("Error"), result[:300]
        assert not _marker_table_exists(port), (
            f"{tool_name} executed SQL injected through search_term"
        )

    @pytest.mark.parametrize(
        "statement",
        [
            f"CREATE TABLE testdb.{INJECTION_MARKER_TABLE} (id INT)",
            "UPDATE testdb.customers SET id = id WHERE 1 = 0",
            "DELETE FROM testdb.customers WHERE 1 = 0",
        ],
    )
    async def test_session_rejects_writes(self, setup_env, statement):
        """The server rejects writes on tool connections (read-only session)."""
        import pymysql

        from mcp_mysql_ops.functions import execute_query

        _, _, port = setup_env
        with pytest.raises(pymysql.MySQLError) as excinfo:
            await execute_query(statement)

        assert excinfo.value.args[0] == 1792  # ER_CANT_EXECUTE_IN_READ_ONLY_TRANSACTION
        assert not _marker_table_exists(port)

    @pytest.mark.parametrize("tool_name", SEARCH_TERM_TOOLS)
    async def test_search_term_with_quote_is_literal(self, setup_env, tool_name):
        result = await _fn(tool_name)(search_term="it's")

        assert_tool_result(result, f"{tool_name}(quote)")
        assert not result.startswith("Error"), result[:300]


# ============================================================================
# Failure reporting: helper failures must surface as the real error
# ============================================================================


# Tools that call get_current_database_name, check_performance_schema_enabled,
# or get_mysql_version before their own query. A failure in those helpers used
# to be reported as "not enabled", "no database selected", or "could not
# determine version" instead of the actual error.
HELPER_DEPENDENT_CALLS = [
    ("get_slow_queries", {}, "Error retrieving slow queries"),
    ("get_table_io_stats", {}, "Error retrieving table I/O stats"),
    ("get_lock_monitoring", {}, "Error retrieving lock monitoring"),
    ("get_table_list", {}, "Error retrieving table list"),
    (
        "get_table_schema_info",
        {"table_name": "customers"},
        "Error retrieving table schema info",
    ),
    ("get_table_size_info", {}, "Error retrieving table size info"),
    ("get_index_usage_stats", {}, "Error retrieving index usage stats"),
    ("get_current_database_info", {}, "Error retrieving database info"),
    ("get_active_connections", {}, "Error retrieving active connections"),
    ("get_connection_info", {}, "Error retrieving connection info"),
]


class TestFailureReporting:
    @pytest.mark.parametrize(
        "tool_name,kwargs,error_prefix",
        HELPER_DEPENDENT_CALLS,
        ids=[name for name, *_ in HELPER_DEPENDENT_CALLS],
    )
    async def test_connection_error_is_reported(
        self, setup_env, monkeypatch, tool_name, kwargs, error_prefix
    ):
        monkeypatch.setenv("MYSQL_PASSWORD", "wrong-password")

        result = await _fn(tool_name)(**kwargs)

        # The tool's own error, not a fallback path's message
        assert result.startswith(error_prefix), result[:300]
        assert "1045" in result, result[:300]  # ER_ACCESS_DENIED_ERROR


class TestUserListMasking:
    async def test_password_hash_never_leaves_server(self, setup_env, monkeypatch):
        """get_user_list masks authentication_string in SQL, not in Python."""
        import pymysql

        from tests.conftest import MYSQL_HOST, MYSQL_PASSWORD, MYSQL_USER

        _, _, port = setup_env
        conn = pymysql.connect(
            host=MYSQL_HOST, port=port, user=MYSQL_USER, password=MYSQL_PASSWORD
        )
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT authentication_string FROM mysql.user "
                    "WHERE authentication_string <> ''"
                )
                hashes = {row[0] for row in cur.fetchall()}
        finally:
            conn.close()
        assert hashes, "test server should have accounts with passwords"

        fetched_rows = []
        original_execute_query = _mcp_main.execute_query

        async def recording_execute_query(*args, **kwargs):
            rows = await original_execute_query(*args, **kwargs)
            # Copy now: the caller may mask values in place afterwards.
            fetched_rows.extend(dict(row) for row in rows)
            return rows

        monkeypatch.setattr(_mcp_main, "execute_query", recording_execute_query)

        result = await get_user_list()

        assert_tool_result(result, "get_user_list")
        assert "***" in result
        fetched_values = {v for row in fetched_rows for v in row.values()}
        assert not hashes & fetched_values, "password hashes were fetched"


# ============================================================================
# Version-specific feature verification
# ============================================================================


class TestVersionSpecificFeatures:
    """Verify version-specific output content."""

    async def test_server_info_reports_correct_version(self, setup_env):
        """get_server_info output should contain the MySQL version string."""
        major, minor, _ = setup_env
        result = await get_server_info()
        assert f"{major}.{minor}" in result, (
            f"Expected version {major}.{minor} in get_server_info output"
        )

    async def test_database_list_excludes_system_dbs(self, setup_env):
        """User-facing database list should not show information_schema etc."""
        result = await get_database_list()
        # The query in mcp_main.py excludes these — verify behavior holds
        assert "information_schema" not in result
        assert "performance_schema" not in result
        assert "mysql\n" not in result and "mysql " not in result.split("===")[-1]


# ============================================================================
# Through ProxySQL (every MySQL version)
# ============================================================================
# Services of tests/docker/docker-compose.proxysql.yml, started by the
# docker_compose_mysql fixture. ProxySQL keeps its own client connections and
# hands queries to pooled server connections, so these tests check that the
# session state set by init_command (READ ONLY) reaches the server connection
# that runs the query and does not reach other clients of the same ProxySQL.

import asyncio  # noqa: E402

from mcp_mysql_ops.version_compat import get_mysql_version  # noqa: E402

TOOL_NAMES = [tool.name for tool in asyncio.run(_mcp_main.mcp.list_tools())]
# Required arguments; every other parameter keeps its default.
REQUIRED_ARGS = {
    "get_table_ddl": {"table_name": "customers"},
    "get_table_schema_info": {"table_name": "customers", "database_name": "testdb"},
}


def _read_only_of_new_client(port: int) -> int:
    """@@transaction_read_only of a fresh client session without init_command."""
    import pymysql

    from tests.conftest import MYSQL_DB, MYSQL_HOST, MYSQL_PASSWORD, MYSQL_USER

    conn = pymysql.connect(
        host=MYSQL_HOST,
        port=port,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB,
    )
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT @@transaction_read_only")
            return cur.fetchone()[0]
    finally:
        conn.close()


async def check_registered_tool(connection: tuple[int, ...], tool_name: str) -> None:
    """Exercise the same registered inventory on both connection paths."""
    major, _, port, *_ = connection
    if tool_name == "get_query_execution_plan":
        await check_live_plan(port)
        return
    result = await _fn(tool_name)(**REQUIRED_ARGS.get(tool_name, {}))
    assert_tool_result(result, tool_name)
    assert not result.startswith(("Error", "Collection disabled")), result[:300]
    if tool_name == "get_statement_cpu":
        assert ("requires MySQL" if major == 5 else "cpu_sec") in result
    if tool_name == "get_error_log":
        assert ("Requires MySQL" if major == 5 else "Server error log") in result


@pytest.mark.parametrize("tool_name", TOOL_NAMES)
async def test_registered_tool(setup_env, tool_name):
    await check_registered_tool(setup_env, tool_name)


class TestThroughProxySQL:
    @pytest.mark.parametrize("tool_name", TOOL_NAMES)
    async def test_tool_works(self, proxysql_env, tool_name):
        await check_registered_tool(proxysql_env, tool_name)

    async def test_version_is_the_servers(self, proxysql_env):
        """VERSION() reports the MySQL server, not ProxySQL."""
        major, minor, _, _ = proxysql_env

        version = await get_mysql_version()

        assert (version.major, version.minor) == (major, minor)
        assert f"{major}.{minor}" in await get_server_info()

    @pytest.mark.parametrize(
        "statement",
        [
            f"CREATE TABLE testdb.{INJECTION_MARKER_TABLE} (id INT)",
            "UPDATE testdb.customers SET id = id WHERE 1 = 0",
            "DELETE FROM testdb.customers WHERE 1 = 0",
        ],
    )
    async def test_session_rejects_writes(self, proxysql_env, statement):
        import pymysql

        from mcp_mysql_ops.functions import execute_query

        _, _, mysql_port, _ = proxysql_env
        with pytest.raises(pymysql.MySQLError) as excinfo:
            await execute_query(statement)

        assert excinfo.value.args[0] == 1792  # ER_CANT_EXECUTE_IN_READ_ONLY_TRANSACTION
        assert not _marker_table_exists(mysql_port)

    async def test_read_only_does_not_reach_other_clients(self, proxysql_env):
        from mcp_mysql_ops.functions import execute_query

        _, _, _, proxysql_port = proxysql_env
        for _ in range(3):
            rows = await execute_query("SELECT @@transaction_read_only AS ro")
            assert rows == [{"ro": 1}]

        for _ in range(8):
            assert _read_only_of_new_client(proxysql_port) == 0


async def test_index_observations(setup_env):
    result = await get_index_usage_stats("testdb", limit=100)
    assert "count_fetch" in result and "PRIMARY" in result
    assert "efficient" not in result
    metadata = await get_index_usage_stats("testdb", include_usage=False)
    assert "PRIMARY" in metadata and "count_fetch" not in metadata


async def test_ddl(setup_env):
    result = await _fn("get_table_ddl")("customers", "testdb")
    assert "CREATE TABLE" in result and "AUTO_INCREMENT" in result


async def check_live_plan(port):
    import aiomysql
    from tests.conftest import MYSQL_DB, MYSQL_HOST, MYSQL_PASSWORD, MYSQL_USER

    async with aiomysql.connect(
        host=MYSQL_HOST, port=port, user=MYSQL_USER, password=MYSQL_PASSWORD,
        db=MYSQL_DB, autocommit=True,
    ) as conn, conn.cursor() as cursor:
        task = asyncio.create_task(
            cursor.execute("SELECT SLEEP(1) FROM customers LIMIT 1")
        )
        try:
            for _ in range(30):
                await asyncio.sleep(0.02)
                result = await _fn("get_query_execution_plan")(conn.thread_id())
                if "customers" in result:
                    break
            assert "customers" in result, result
        finally:
            await task


async def test_contended_locks(setup_env):
    import aiomysql

    from tests.conftest import MYSQL_DB, MYSQL_HOST, MYSQL_PASSWORD, MYSQL_USER

    config = dict(
        host=MYSQL_HOST, port=setup_env[2], user=MYSQL_USER,
        password=MYSQL_PASSWORD, db=MYSQL_DB, autocommit=False,
    )
    sql = "SELECT id FROM customers WHERE id = 1 FOR UPDATE"
    async with (
        aiomysql.connect(**config) as holder,
        aiomysql.connect(**config) as waiter,
        holder.cursor() as first,
        waiter.cursor() as second,
    ):
        await first.execute(sql)
        assert await first.fetchone()
        task = asyncio.create_task(second.execute(sql))
        try:
            for _ in range(30):
                await asyncio.sleep(0.05)
                pairs = await _fn("get_lock_waits")()
                if f"blocking_pid: {holder.thread_id()}" in pairs:
                    break
            assert f"blocking_pid: {holder.thread_id()}" in pairs, pairs
            assert f"waiting_pid: {waiter.thread_id()}" in pairs
            locks = await get_lock_monitoring("testdb")
            assert "WAITING" in locks and "GRANTED" in locks, locks
            assert "customers" not in await get_lock_monitoring("mysql")
        finally:
            await holder.rollback()
            await task
            await waiter.rollback()
