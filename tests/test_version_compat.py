"""Unit tests for version_compat.py — no database required."""
from unittest.mock import AsyncMock, patch

import pytest

from mcp_mysql_ops.version_compat import (
    MySQLVersion,
    processlist_source,
    get_lock_waits_query,
    get_slow_queries_query,
    get_table_io_stats_query,
)


async def _mock_version_call(func, version: MySQLVersion, *args, **kwargs):
    """Call an async query builder with get_mysql_version mocked."""
    with patch(
        "mcp_mysql_ops.version_compat.get_mysql_version",
        new_callable=AsyncMock,
        return_value=version,
    ):
        return await func(*args, **kwargs)


# ============================================================================
# Version property tests
# ============================================================================


class TestMySQLVersionProperties:
    """Test every version property returns correct values for MySQL 5.5–8.4."""

    @pytest.mark.parametrize(
        "major,minor,expected",
        [
            (5, 4, False),
            (5, 5, True),
            (5, 6, True),
            (5, 7, True),
            (8, 0, True),
            (8, 4, True),
        ],
    )
    def test_has_performance_schema(self, major, minor, expected):
        assert MySQLVersion(major, minor, 0).has_performance_schema is expected

    @pytest.mark.parametrize(
        "major,expected",
        [(5, False), (8, True)],
    )
    def test_has_data_locks_table(self, major, expected):
        """data_locks is the MySQL 8.0+ replacement for legacy innodb_locks."""
        assert MySQLVersion(major, 0, 0).has_data_locks_table is expected


# ============================================================================
# Version comparison tests
# ============================================================================


class TestVersionComparison:
    """Test version comparison operators on MySQLVersion."""

    def test_ge_same(self):
        assert MySQLVersion(8, 0, 0) >= MySQLVersion(8, 0, 0)

    def test_ge_higher_major(self):
        assert MySQLVersion(8, 0, 0) >= MySQLVersion(5, 7, 0)

    def test_ge_lower_major(self):
        assert not (MySQLVersion(5, 7, 0) >= MySQLVersion(8, 0, 0))

    def test_ge_same_major_higher_minor(self):
        assert MySQLVersion(5, 7, 0) >= MySQLVersion(5, 6, 0)

    def test_lt(self):
        assert MySQLVersion(5, 7, 0) < MySQLVersion(8, 0, 0)

    def test_not_lt_same(self):
        assert not (MySQLVersion(8, 0, 0) < MySQLVersion(8, 0, 0))

    def test_str_format(self):
        assert str(MySQLVersion(8, 0, 35)) == "8.0.35"

    def test_int_comparison_ge(self):
        v = MySQLVersion(8, 0, 0)
        assert v >= 5
        assert v >= 8
        assert not (v >= 9)

    def test_int_comparison_lt(self):
        assert MySQLVersion(5, 7, 0) < 8
        assert not (MySQLVersion(8, 0, 0) < 8)


# ============================================================================
# SQL generation tests — verify the right query is built per version
# ============================================================================


class TestLockWaitsQuery:
    """get_lock_waits_query branches on data_locks availability (MySQL 8.0+)."""

    async def test_mysql80_uses_data_locks(self):
        v = MySQLVersion(8, 0, 35)
        query = await _mock_version_call(get_lock_waits_query, v)
        assert "performance_schema.data_locks" in query
        assert "GRANTED" not in query
        assert "t.thread_id = dl.thread_id" in query

    async def test_mysql84_uses_data_locks(self):
        v = MySQLVersion(8, 4, 0)
        query = await _mock_version_call(get_lock_waits_query, v)
        assert "performance_schema.data_locks" in query

    async def test_mysql57_reads_contended_locks(self):
        v = MySQLVersion(5, 7, 30)
        query = await _mock_version_call(get_lock_waits_query, v)
        assert "performance_schema.data_locks" not in query
        assert "information_schema.innodb_locks" in query

    async def test_no_perf_schema_raises(self):
        v = MySQLVersion(5, 4, 0)  # no performance_schema (< 5.5)
        with pytest.raises(Exception, match="Performance Schema"):
            await _mock_version_call(get_lock_waits_query, v)


class TestSlowQueriesQuery:
    """get_slow_queries_query requires Performance Schema."""

    @pytest.mark.parametrize(
        "major,minor",
        [(5, 7), (8, 0), (8, 4)],
    )
    async def test_returns_digest_query(self, major, minor):
        v = MySQLVersion(major, minor, 0)
        query = await _mock_version_call(get_slow_queries_query, v)
        assert "events_statements_summary_by_digest" in query
        assert "digest_text" in query

    async def test_no_perf_schema_raises(self):
        v = MySQLVersion(5, 4, 0)
        with pytest.raises(Exception, match="Performance Schema"):
            await _mock_version_call(get_slow_queries_query, v)


class TestTableIoStatsQuery:
    """get_table_io_stats_query requires Performance Schema."""

    @pytest.mark.parametrize(
        "major,minor",
        [(5, 7), (8, 0), (8, 4)],
    )
    async def test_returns_table_io_query(self, major, minor):
        v = MySQLVersion(major, minor, 0)
        query = await _mock_version_call(get_table_io_stats_query, v)
        assert "table_io_waits_summary_by_table" in query

    async def test_no_perf_schema_raises(self):
        v = MySQLVersion(5, 4, 0)
        with pytest.raises(Exception, match="Performance Schema"):
            await _mock_version_call(get_table_io_stats_query, v)


@pytest.mark.parametrize("version,expected", [
    ((5, 7, 9), "information_schema"),
    ((5, 7, 38), "information_schema"),
    ((5, 7, 39), "performance_schema"),
    ((8, 0, 21), "information_schema"),
    ((8, 0, 22), "performance_schema"),
    ((8, 4, 0), "performance_schema"),
])
def test_processlist_source(version, expected):
    assert processlist_source(MySQLVersion(*version)) == expected + ".processlist"


@pytest.mark.parametrize("order,column", [
    ("total", "sum_timer_wait"), ("average", "avg_timer_wait"),
    ("maximum", "max_timer_wait"), ("count", "count_star"),
])
async def test_digest_order(order, column):
    sql = await _mock_version_call(
        get_slow_queries_query, MySQLVersion(8), "example", order
    )
    assert "schema_name = %s" in sql and "example" not in sql
    assert sql.endswith(f"ORDER BY {column} DESC")


async def test_io_scope_and_order():
    sql = await _mock_version_call(get_table_io_stats_query, MySQLVersion(8), "db")
    assert "object_schema = %s" in sql
    assert sql.endswith("ORDER BY sum_timer_wait DESC")
