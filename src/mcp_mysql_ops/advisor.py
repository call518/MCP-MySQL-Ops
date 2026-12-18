"""Read-only global configuration diagnostics from two Performance Schema samples."""

import asyncio
import time
from typing import Literal

from .functions import execute_query

Category = Literal["all", "connections", "memory", "innodb", "cache", "durability"]

# Settings and cumulative status counters, respectively.
GROUPS = {
    "connections": (["max_connections"], ["Connection_errors_max_connections"]),
    "memory": (
        ["tmp_table_size", "max_heap_table_size"],
        ["Created_tmp_disk_tables", "Created_tmp_tables"],
    ),
    "innodb": (
        ["innodb_buffer_pool_size", "innodb_log_buffer_size"],
        [
            "Innodb_buffer_pool_reads",
            "Innodb_buffer_pool_read_requests",
            "Innodb_log_waits",
            "Innodb_os_log_written",
        ],
    ),
    "cache": (
        ["table_open_cache", "thread_cache_size"],
        [
            "Table_open_cache_hits",
            "Table_open_cache_misses",
            "Table_open_cache_overflows",
            "Threads_created",
            "Connections",
        ],
    ),
    "durability": (
        ["innodb_flush_log_at_trx_commit", "sync_binlog", "log_bin"],
        [],
    ),
}
LEGACY_REDO = ["innodb_log_file_size", "innodb_log_files_in_group"]
CAPACITY = "innodb_redo_log_capacity"


def _ratio(count: int, total: int) -> str:
    if not total:
        return "unavailable (zero denominator)"
    return f"{count}/{total} ({100 * count / total:.3g}%)"


def _findings(
    groups: list[str],
    settings: dict[str, str],
    delta: dict[str, int],
    current: dict[str, int],
) -> list[str]:
    lines = []
    if "connections" in groups:
        used = current["Threads_connected"]
        limit = int(settings["max_connections"])
        lines.append(f"Current connections / limit: {_ratio(used, limit)}")
        if delta["Connection_errors_max_connections"] or used >= limit:
            lines.append(
                "Review connection limits and idle pools. Raising the limit can "
                "increase concurrent memory use."
            )
    if "memory" in groups:
        disk = delta["Created_tmp_disk_tables"]
        lines.append(
            "Disk / total internal temporary tables: "
            + _ratio(disk, delta["Created_tmp_tables"])
            + ". Memory-mapped overflow can be uncounted."
        )
        if disk:
            lines.append(
                "Check query plans and the temporary table engine before raising "
                "limits. Concurrent allocations can exhaust memory."
            )
    if "innodb" in groups:
        reads = delta["Innodb_buffer_pool_reads"]
        lines.append(
            "Buffer pool physical reads / logical requests: "
            + _ratio(reads, delta["Innodb_buffer_pool_read_requests"])
        )
        if reads:
            lines.append(
                "Compare scans and I/O latency under typical load. Check host and "
                "container memory headroom before growing the buffer pool."
            )
        if delta["Innodb_log_waits"]:
            lines.append(
                "Redo log buffer waits observed. Check large transactions and "
                "flush latency. Waits alone do not establish a redo capacity issue. "
                "A larger log buffer uses more memory."
            )
    if "cache" in groups:
        misses = delta["Table_open_cache_misses"]
        lines.append(
            "Table cache misses / lookups: "
            + _ratio(misses, misses + delta["Table_open_cache_hits"])
        )
        if misses or delta["Table_open_cache_overflows"]:
            lines.append(
                "Check repeated table opens and file descriptor limits. "
                "A larger cache may keep more files open."
            )
        created = delta["Threads_created"]
        lines.append(
            "Threads created / connection attempts: "
            + _ratio(created, delta["Connections"])
        )
        if created:
            lines.append(
                "Check connection churn and pooling. Cached threads retain memory."
            )
    if "durability" in groups:
        if settings["innodb_flush_log_at_trx_commit"] != "1":
            lines.append("Review InnoDB commit flushing against crash loss tolerance.")
        if settings["log_bin"] == "OFF":
            lines.append("Binary logging disabled. sync_binlog is inactive.")
        elif settings["sync_binlog"] != "1":
            lines.append("Review binary log sync against crash loss tolerance.")
        lines.append("More frequent sync can increase commit latency.")
    return lines


async def advise(category: Category, interval_seconds: int) -> str:
    """Measure selected global counters and return evidence and follow-up checks."""
    if category != "all" and category not in GROUPS:
        raise ValueError("Invalid advisor category")
    if not 1 <= interval_seconds <= 60:
        raise ValueError("interval_seconds must be between 1 and 60")

    groups = list(GROUPS) if category == "all" else [category]
    settings = [key for group in groups for key in GROUPS[group][0]]
    counters = [key for group in groups for key in GROUPS[group][1]]
    gauges = ["Threads_connected"] if "connections" in groups else []
    clocks = ["Uptime", "Uptime_since_flush_status"]
    variables = ["version", "server_uuid", *settings]
    if "innodb" in groups:
        variables.extend([CAPACITY, *LEGACY_REDO])
    status = clocks + counters + gauges
    sql = f"""
        SELECT variable_name AS metric, variable_value AS val
        FROM performance_schema.global_variables
        WHERE variable_name IN ({", ".join(["%s"] * len(variables))})
        UNION ALL
        SELECT variable_name, variable_value FROM performance_schema.global_status
        WHERE variable_name IN ({", ".join(["%s"] * len(status))})
    """

    async def sample() -> dict[str, str]:
        rows = await execute_query(sql, variables + status)
        return {r["metric"]: str(r["val"]) for r in rows if r["val"] is not None}

    first = await sample()
    if not first:
        return "No global sample available. Check Performance Schema and privileges."
    start = time.monotonic()
    await asyncio.sleep(interval_seconds)
    wait = time.monotonic() - start
    last = await sample()
    elapsed = time.monotonic() - start
    if "innodb" in groups and "version" in first:
        version = tuple(map(int, first["version"].split("-")[0].split(".")[:3]))
        settings.extend([CAPACITY] if version >= (8, 0, 30) else LEGACY_REDO)
    stable = ["server_uuid", "version", *settings]
    missing = set(stable + status) - (first.keys() & last.keys())
    if missing:
        return "Incomplete global samples. Missing: " + ", ".join(sorted(missing))
    if any(first[k] != last[k] for k in stable):
        return "Server or configuration changed during sampling"
    delta = {k: int(last[k]) - int(first[k]) for k in clocks + counters}
    # Uptime counters have whole-second resolution. Exclude query latency.
    if any(delta[k] < int(wait) for k in clocks) or min(delta.values()) < 0:
        return "Counter reset or restart during sampling"

    configured = {k: last[k] for k in settings}
    current = {k: int(last[k]) for k in gauges}
    lines = [
        f"MySQL {last['version']} global sample over {elapsed:.3f}s "
        "(includes monitoring traffic).",
        "Configured (sizes in bytes): " + ", ".join(f"{k}={last[k]}" for k in settings),
    ]
    if counters:
        changes = ", ".join(f"{k}={delta[k]}" for k in counters)
        lines.append(f"Interval changes: {changes}")
    lines.extend(_findings(groups, configured, delta, current))
    lines.append("Repeat at peak load. A quiet sample cannot rule out pressure.")
    return "\n".join(lines)
