"""
MySQL Version Compatibility Utilities

Provides version detection and compatibility handling for MCP MySQL tools.
"""

import re
import logging
from typing import Tuple, Optional
from .functions import execute_single_query

logger = logging.getLogger(__name__)

class MySQLVersion:
    """MySQL version information and compatibility utilities."""

    def __init__(self, major: int, minor: int = 0, patch: int = 0):
        self.major = major
        self.minor = minor
        self.patch = patch

    def __str__(self):
        return f"{self.major}.{self.minor}.{self.patch}"

    def __ge__(self, other):
        if isinstance(other, (int, float)):
            return self.major >= other
        if isinstance(other, MySQLVersion):
            return (self.major, self.minor, self.patch) >= (other.major, other.minor, other.patch)
        return False

    def __lt__(self, other):
        if isinstance(other, (int, float)):
            return self.major < other
        if isinstance(other, MySQLVersion):
            return (self.major, self.minor, self.patch) < (other.major, other.minor, other.patch)
        return False

    @property
    def is_supported(self) -> bool:
        """Check the minimum version supported by this project."""
        return self >= MIN_SUPPORTED_VERSION

    @property
    def has_performance_schema(self) -> bool:
        """Check if Performance Schema is available (MySQL 5.5+)."""
        return self.major >= 5 and (self.major > 5 or self.minor >= 5)
        
    @property
    def has_data_locks_table(self) -> bool:
        """Check if data_locks table is available in Performance Schema (MySQL 8.0+)."""
        return self.major >= 8


def processlist_source(version: MySQLVersion) -> str:
    """Choose a process list available on this release."""
    minimum = MySQLVersion(5, 7, 39) if version.major == 5 else MySQLVersion(8, 0, 22)
    if version >= minimum:
        return "performance_schema.processlist"
    return "information_schema.processlist"


MIN_SUPPORTED_VERSION = MySQLVersion(5, 7, 9)


class UnsupportedMySQLVersionError(RuntimeError):
    """Raised when the connected MySQL server is older than MIN_SUPPORTED_VERSION."""


async def ensure_min_supported_version(database: str = None) -> MySQLVersion:
    """Detect MySQL version and raise if it is below the supported minimum.

    Args:
        database: Database name to connect to

    Returns:
        Detected MySQLVersion (only when supported)

    Raises:
        UnsupportedMySQLVersionError: if the server is older than 5.7.9
            or version detection fails.
    """
    version = await get_mysql_version(database)
    if version is None:
        raise UnsupportedMySQLVersionError(
            "Could not determine MySQL server version; "
            f"this project requires MySQL {MIN_SUPPORTED_VERSION} or newer."
        )
    if not version.is_supported:
        raise UnsupportedMySQLVersionError(
            f"MySQL {version} is not supported. This project requires "
            f"MySQL {MIN_SUPPORTED_VERSION} or newer."
        )
    return version


async def get_mysql_version(database: str = None) -> Optional[MySQLVersion]:
    """Get MySQL version information.
    
    Args:
        database: Database name to connect to
        
    Returns:
        MySQLVersion object, or None if the version string cannot be parsed.
        Query failures are raised.
    """
    result = await execute_single_query("SELECT VERSION() as version", database=database)
    version_str = result["version"]
    logger.debug(f"Raw MySQL version string: {version_str}")

    # Parse version string (e.g., "8.0.35" or "8.0.35-log")
    match = re.match(r"(\d+)\.(\d+)\.(\d+)", version_str)
    if not match:
        logger.error(f"Could not parse MySQL version: {version_str}")
        return None

    major, minor, patch = map(int, match.groups())
    version = MySQLVersion(major, minor, patch)

    logger.info(f"Detected MySQL version: {version}")
    if not version.is_supported:
        logger.error(
            "Detected MySQL %s is below the minimum supported version %s. "
            "Version-gated tools will fail on this server.",
            version,
            MIN_SUPPORTED_VERSION,
        )
    return version


async def get_slow_queries_query(database: str = None, sort_by: str = "total") -> str:
    """Get version-compatible slow queries query from Performance Schema.
    
    Args:
        database: Database name to connect to
        
    Returns:
        SQL query string
    """
    version = await get_mysql_version(database)
    
    if not version or not version.has_performance_schema:
        raise Exception("Performance Schema not available")
    
    # Base query for slow queries
    base_query = """
    SELECT 
        schema_name, digest, digest_text as query,
        max_timer_wait/1000000000000 as max_time_sec,
        sum_errors, sum_warnings, sum_no_index_used, sum_created_tmp_disk_tables,
        count_star as exec_count,
        sum_timer_wait/1000000000000 as total_time_sec,
        avg_timer_wait/1000000000000 as avg_time_sec,
        sum_rows_examined as rows_examined,
        sum_rows_sent as rows_sent,
        first_seen,
        last_seen
    FROM performance_schema.events_statements_summary_by_digest 
    WHERE digest_text IS NOT NULL
    """
    if database:
        base_query += " AND schema_name = %s"
    order = {
        "total": "sum_timer_wait",
        "average": "avg_timer_wait",
        "maximum": "max_timer_wait",
        "count": "count_star",
    }[sort_by]
    return base_query + f" ORDER BY {order} DESC"


async def get_table_io_stats_query(database: str = None) -> str:
    """Get version-compatible table I/O statistics query.
    
    Args:
        database: Database name to connect to
        
    Returns:
        SQL query string
    """
    version = await get_mysql_version(database)
    
    if not version or not version.has_performance_schema:
        raise Exception("Performance Schema not available")
    
    # Base query for table I/O stats
    base_query = """
    SELECT 
        object_schema as schema_name,
        object_name as table_name,
        count_read as read_requests,
        count_write as write_requests,
        count_fetch as fetch_requests,
        count_insert as insert_requests,
        count_update as update_requests,
        count_delete as delete_requests,
        sum_timer_read/1000000000000 as read_time_sec,
        sum_timer_write/1000000000000 as write_time_sec,
        sum_timer_fetch/1000000000000 as fetch_time_sec,
        sum_timer_insert/1000000000000 as insert_time_sec,
        sum_timer_update/1000000000000 as update_time_sec,
        sum_timer_delete/1000000000000 as delete_time_sec
    FROM performance_schema.table_io_waits_summary_by_table
    WHERE object_schema != 'performance_schema'
    ORDER BY (sum_timer_read + sum_timer_write + sum_timer_fetch + 
              sum_timer_insert + sum_timer_update + sum_timer_delete) DESC
    """
    
    return base_query


async def get_lock_waits_query(database: str = None) -> str:
    """Get version-compatible lock waits query.
    
    Args:
        database: Database name to connect to
        
    Returns:
        SQL query string
    """
    version = await get_mysql_version(database)
    
    if not version or not version.has_performance_schema:
        raise Exception("Performance Schema not available")
    
    if version.has_data_locks_table:
        base_query = """
        SELECT dl.object_schema AS schema_name, dl.object_name AS table_name,
               dl.lock_type, dl.lock_mode, dl.lock_status,
               dl.engine_transaction_id AS trx_id, t.processlist_id AS connection_id,
               t.processlist_user AS user, t.processlist_host AS host,
               t.processlist_db AS db, t.processlist_command AS command,
               t.processlist_time AS time, t.processlist_state AS state,
               LEFT(t.processlist_info, 100) AS query_snippet
        FROM performance_schema.data_locks dl
        LEFT JOIN performance_schema.threads t ON t.thread_id = dl.thread_id
        """
        if database:
            base_query += " WHERE dl.object_schema = %s"
        return base_query + " ORDER BY dl.lock_status DESC, dl.thread_id"
    base_query = """
        SELECT l.lock_table AS qualified_table, l.lock_type, l.lock_mode,
               l.lock_trx_id AS trx_id, t.trx_mysql_thread_id AS connection_id,
               IF(l.lock_id = t.trx_requested_lock_id, 'WAITING', 'GRANTED')
                   AS lock_status, LEFT(t.trx_query, 100) AS query_snippet
        FROM information_schema.innodb_locks l
        LEFT JOIN information_schema.innodb_trx t ON t.trx_id = l.lock_trx_id
    """
    if database:
        base_query += """
        WHERE LOCATE(CONCAT('`', REPLACE(%s, '`', '``'), '`.'), l.lock_table) = 1
        """
    return base_query + " ORDER BY lock_status DESC, l.lock_trx_id"
