"""Configuration advisor tests."""

from unittest.mock import AsyncMock

import pytest

from mcp_mysql_ops import advisor, mcp_main


async def call(**kwargs):
    tool = mcp_main.get_configuration_advisor
    return await getattr(tool, "fn", tool)(**kwargs)


async def test_direct(setup_env):
    result = await call(interval_seconds=1)
    assert "Interval changes" in result, result


async def test_proxy(proxysql_env):
    result = await call(interval_seconds=1)
    assert "Interval changes" in result, result


@pytest.fixture
def samples(monkeypatch):
    initial = {
        "server_uuid": "a",
        "version": "8.0.30",
        "Uptime": 200,
        "Uptime_since_flush_status": 100,
        "Threads_connected": 5,
        "innodb_redo_log_capacity": 1024,
        "max_connections": 10,
        "tmp_table_size": 1024,
        "max_heap_table_size": 2048,
        "innodb_buffer_pool_size": 4096,
        "innodb_log_buffer_size": 1024,
        "table_open_cache": 100,
        "thread_cache_size": 10,
        "innodb_flush_log_at_trx_commit": 2,
        "sync_binlog": 0,
        "log_bin": "ON",
    }
    counters = [k for _, keys in advisor.GROUPS.values() for k in keys]
    initial.update(dict.fromkeys(counters, 20))
    final = dict(initial, Uptime=210, Uptime_since_flush_status=110)
    snapshots = iter([initial, final])

    async def query(sql, params):
        assert sql.count("%s") == len(params)
        return [
            {"metric": key, "val": val}
            for key, val in next(snapshots).items()
            if key in params
        ]

    monkeypatch.setattr(advisor, "execute_query", query)
    monkeypatch.setattr(advisor.asyncio, "sleep", AsyncMock())
    return initial, final


async def test_all(samples):
    _, last = samples
    last.update(
        Threads_connected=4,
        Connection_errors_max_connections=21,
        Innodb_buffer_pool_reads=22,
        Innodb_buffer_pool_read_requests=60,
        Innodb_log_waits=23,
        Created_tmp_disk_tables=21,
        Created_tmp_tables=24,
        Table_open_cache_hits=26,
        Table_open_cache_misses=22,
        Threads_created=21,
        Connections=30,
    )
    result = await call()
    advisor.asyncio.sleep.assert_awaited_once_with(10)
    for part in [
        "4/10 (40%)",
        "Review connection limits",
        "2/40 (5%)",
        "buffer waits observed",
        "1/4 (25%)",
        "2/8 (25%)",
        "1/10 (10%)",
        "Review binary log sync",
        "Review InnoDB commit",
        "innodb_redo_log_capacity=1024",
    ]:
        assert part in result


@pytest.mark.parametrize("version", ["5.7.44", "8.0.29"])
async def test_legacy_redo(samples, version):
    for row in samples:
        row.pop("innodb_redo_log_capacity")
        row.update(
            version=version, innodb_log_file_size=1024, innodb_log_files_in_group=2
        )
    result = await call(category="innodb")
    assert "innodb_log_file_size=1024" in result
    assert "innodb_log_files_in_group=2" in result
    assert "zero denominator" in result
    assert "max_connections" not in result


@pytest.mark.parametrize(
    "key,value,reason",
    [
        ("server_uuid", "b", "changed"),
        ("max_connections", 11, "changed"),
        ("Threads_created", 19, "reset"),
        ("Uptime", 10, "restart"),
        ("Uptime_since_flush_status", 1, "reset"),
        ("Table_open_cache_hits", None, "Missing"),
        ("innodb_redo_log_capacity", None, "Missing"),
    ],
)
async def test_unusable(samples, key, value, reason):
    samples[1][key] = value
    result = await call()
    assert reason in result
    assert "Configured" not in result


@pytest.mark.parametrize("category", list(advisor.GROUPS))
async def test_filter(samples, category):
    for row in samples:
        row["log_bin"] = "OFF"
    result = await call(category=category)
    for name, (settings, _) in advisor.GROUPS.items():
        assert (settings[0] in result) == (category == name)
    if category == "durability":
        assert "sync_binlog is inactive" in result
        assert "Review binary log sync" not in result


@pytest.mark.parametrize(
    "kwargs", [{"category": "bad"}, {"interval_seconds": 0}, {"interval_seconds": 61}]
)
async def test_invalid(kwargs):
    with pytest.raises(ValueError):
        await call(**kwargs)


async def test_empty_sample(samples):
    samples[0].clear()
    assert "No global sample" in await call()
    advisor.asyncio.sleep.assert_not_awaited()


async def test_query_failure(monkeypatch):
    query = AsyncMock(side_effect=RuntimeError("denied"))
    monkeypatch.setattr(advisor, "execute_query", query)
    with pytest.raises(RuntimeError, match="denied"):
        await call()


async def test_cache_overflow_without_misses(samples):
    samples[1]["Table_open_cache_overflows"] += 1
    result = await call(category="cache")
    assert "file descriptor limits" in result
    assert "zero denominator" in result
    assert "connection churn" not in result
