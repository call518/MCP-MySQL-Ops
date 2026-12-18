"""
MCP MySQL Operations Server

A professional MCP server for MySQL database server operations, monitoring, and management.

Key Features:
1. Query performance monitoring via Performance Schema
2. Database, table, and user listing  
3. MySQL configuration and status information
4. Connection information and active session monitoring
5. Index usage statistics and performance metrics
6. InnoDB engine monitoring
"""

import argparse
import json
import asyncio
import time
import logging
import os
import sys
from typing import Annotated, Any, Literal, Optional, List

from pydantic import Field
from fastmcp import FastMCP
from fastmcp.server.auth import StaticTokenVerifier
from .advisor import Category, advise
from .functions import (
    execute_query,
    execute_single_query,
    format_table_data,
    format_bytes,
    format_duration,
    get_server_version,
    check_performance_schema_enabled,
    check_slow_query_log_enabled,
    sanitize_connection_info,
    get_current_database_name,
    MYSQL_CONFIG,
    refresh_configs,
)
from .version_compat import (
    ensure_min_supported_version,
    MySQLVersion,
    processlist_source,
    get_mysql_version,
    get_slow_queries_query,
    get_table_io_stats_query,
    get_lock_waits_query,
)

# =============================================================================
# Logging configuration
# =============================================================================
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# =============================================================================
# Authentication Setup
# =============================================================================

TRUTHY_VALUES = ("true", "1", "yes", "on")


def _parse_bool_env(value: str) -> bool:
    return value.strip().lower() in TRUTHY_VALUES


def _build_static_token_auth(secret_key: str) -> StaticTokenVerifier:
    tokens = {
        secret_key: {
            "client_id": "mysql-ops-client",
            "scopes": ["read", "write"],
        }
    }
    return StaticTokenVerifier(tokens=tokens)


# Initialize MCP instance once for decorator registration.
# Runtime authentication is configured in main() before mcp.run().
logger.info("Initializing MCP instance")

# Server instructions are sent to clients at initialization. Claude Code
# truncates them after 4,096 characters, so keep the file short and limited
# to rules that span several tools.
SERVER_INSTRUCTIONS_PATH = os.path.join(
    os.path.dirname(__file__), "server_instructions.md"
)
with open(SERVER_INSTRUCTIONS_PATH, encoding="utf-8") as f:
    SERVER_INSTRUCTIONS = f.read().strip()

mcp = FastMCP("mcp-mysql-ops", instructions=SERVER_INSTRUCTIONS)

# =============================================================================
# MCP Tools (MySQL Operations Tools)

@mcp.tool()
async def get_server_info(database_name: Optional[str] = None) -> str:
    """
    [Tool Purpose]: Get MySQL server version and basic information
    
    [Exact Functionality]:
    - Show MySQL server version, edition, and compilation info
    - Display server uptime and basic configuration
    - Show available storage engines and default engine
    - Provide server connection details (sanitized)
    
    [Required Use Cases]:
    - When user requests "server info", "MySQL version", "server status"
    - When diagnosing compatibility issues
    - When checking server capabilities
    
    Args:
        database_name: Database name to connect to (uses default if omitted)
    
    Returns:
        Formatted string with MySQL server information
    """
    try:
        # Get server version and info
        version_result = await execute_single_query("SELECT VERSION() as version", database=database_name)
        uptime_result = await execute_single_query("SHOW STATUS LIKE 'Uptime'", database=database_name)
        engines_result = await execute_query("SHOW ENGINES", database=database_name)
        
        # Get server variables
        vars_query = """
        SELECT variable_name, variable_value 
        FROM performance_schema.global_variables 
        WHERE variable_name IN ('port', 'socket', 'datadir', 'default_storage_engine', 'max_connections')
        """
        vars_result = await execute_query(vars_query, database=database_name)
        
        # Format results
        result = ["=== MySQL Server Information ===\n"]
        
        if version_result:
            result.append(f"Version: {version_result['version']}")
            
        if uptime_result:
            uptime_sec = int(uptime_result['Value'])
            result.append(f"Uptime: {format_duration(uptime_sec)}")
            
        result.append("\n=== Configuration ===")
        for var in vars_result:
            result.append(f"{var['variable_name']}: {var['variable_value']}")
            
        result.append("\n=== Available Storage Engines ===")
        for engine in engines_result:
            support = engine['Support']
            if support in ['YES', 'DEFAULT']:
                marker = " (default)" if support == 'DEFAULT' else ""
                result.append(f"- {engine['Engine']}: {engine['Comment']}{marker}")
                
        # Connection info (sanitized)
        conn_info = sanitize_connection_info()
        result.append(f"\n=== Connection ===")
        result.append(f"Host: {conn_info['host']}:{conn_info['port']}")
        result.append(f"Database: {conn_info['db']}")
        result.append(f"User: {conn_info['user']}")
        
        return "\n".join(result)
        
    except Exception as e:
        logger.error(f"Failed to get server info: {e}")
        return f"Error retrieving server info: {e}"


@mcp.tool()
async def get_active_connections(database_name: Optional[str] = None, user_filter: Optional[str] = None, db_filter: Optional[str] = None) -> str:
    """
    [Tool Purpose]: Monitor active MySQL connections and processes
    
    [Exact Functionality]:
    - List all active connections with process ID, user, host, database
    - Show current command being executed by each connection
    - Display current state duration and state information
    - Filter by user or database name
    
    [Required Use Cases]:
    - When user requests "active connections", "current sessions", "process list"
    - When diagnosing connection issues or monitoring user activity
    - When checking for long-running queries
    
    Args:
        database_name: Database name to connect to (uses default if omitted)
        user_filter: Filter connections by username
        db_filter: Filter connections by database name
    
    Returns:
        Formatted string with active connection information
    """
    try:
        version = await ensure_min_supported_version(database=database_name)
        query = f"""
        SELECT
            id as process_id,
            user,
            host,
            db as database_name,
            command,
            time as duration_sec,
            state,
            SUBSTRING(info, 1, 100) as query_snippet
        FROM {processlist_source(version)}
        WHERE command != 'Sleep' OR info IS NOT NULL
        ORDER BY time DESC
        """

        result = await execute_query(query, database=database_name)
        
        # Apply filters
        if user_filter:
            result = [r for r in result if r['user'] and user_filter.lower() in r['user'].lower()]
        if db_filter:
            result = [r for r in result if r['database_name'] and db_filter.lower() in r['database_name'].lower()]
        
        if not result:
            filter_info = ""
            if user_filter or db_filter:
                filters = []
                if user_filter:
                    filters.append(f"user: {user_filter}")
                if db_filter:
                    filters.append(f"database: {db_filter}")
                filter_info = f" (filtered by {', '.join(filters)})"
            return f"No active connections found{filter_info}"
        
        # Format duration for better readability
        for row in result:
            row['duration'] = format_duration(row['duration_sec'])
            
        return format_table_data(result, "Active MySQL Connections")
        
    except Exception as e:
        logger.error(f"Failed to get active connections: {e}")
        return f"Error retrieving active connections: {e}"


@mcp.tool()
async def get_database_list(database_name: Optional[str] = None) -> str:
    """
    [Tool Purpose]: List all databases in MySQL server
    
    [Exact Functionality]:
    - Show all databases with names and character sets
    - Display database size information if available
    - Show collation and default character set
    
    [Required Use Cases]:
    - When user requests "database list", "show databases", "available databases"
    - When exploring server structure
    
    Args:
        database_name: Database name to connect to (uses default if omitted)
    
    Returns:
        Formatted string with database list
    """
    try:
        query = """
        SELECT 
            schema_name as database_name,
            default_character_set_name as charset,
            default_collation_name as collation,
            COALESCE(
                (SELECT ROUND(SUM(data_length + index_length) / 1024 / 1024, 2)
                 FROM information_schema.tables 
                 WHERE table_schema = s.schema_name), 0
            ) as size_mb
        FROM information_schema.schemata s
        WHERE schema_name NOT IN ('information_schema', 'performance_schema', 'mysql', 'sys')
        ORDER BY schema_name
        """
        
        result = await execute_query(query, database=database_name)
        
        if not result:
            return "No user databases found"
            
        # Format size for better readability
        for row in result:
            size_mb = row.get('size_mb', 0)
            if size_mb:
                row['size'] = format_bytes(size_mb * 1024 * 1024)
            else:
                row['size'] = 'N/A'
                
        return format_table_data(result, "MySQL Databases")
        
    except Exception as e:
        logger.error(f"Failed to get database list: {e}")
        return f"Error retrieving database list: {e}"


@mcp.tool()
async def get_table_list(database_name: Optional[str] = None, table_type: Optional[str] = None) -> str:
    """
    [Tool Purpose]: List all tables in specified database or all databases
    
    [Exact Functionality]:
    - If database_name provided: Show tables in that specific database
    - If database_name empty: Show tables from all user databases with database names
    - Display table type (BASE TABLE, VIEW), engine, rows count, and size information
    - Show creation and update timestamps
    - Filter by table type if specified
    
    [Required Use Cases]:
    - When user requests "table list", "show tables", "database tables"
    - When exploring database structure
    
    Args:
        database_name: Database name to analyze (if empty, shows tables from all databases)
        table_type: Filter by table type ("BASE TABLE", "VIEW")
    
    Returns:
        Formatted string with table information
    """
    try:
        # If no database specified, show tables from all user databases
        if not database_name:
            # Try to use current database first
            current_db = await get_current_database_name()
            if current_db:
                database_name = current_db
            else:
                # Show tables from all user databases
                return await get_all_databases_tables(table_type)
        
        query = """
        SELECT 
            table_name,
            table_type,
            engine,
            table_rows,
            ROUND((data_length + index_length) / 1024 / 1024, 2) as size_mb,
            ROUND(data_length / 1024 / 1024, 2) as data_mb,
            ROUND(index_length / 1024 / 1024, 2) as index_mb,
            create_time,
            update_time,
            table_comment
        FROM information_schema.tables
        WHERE table_schema = %s
        """
        
        params = [database_name]
        
        if table_type:
            query += " AND table_type = %s"
            params.append(table_type.upper())
            
        query += " ORDER BY table_name"
        
        result = await execute_query(query, params, database=database_name)
        
        if not result:
            type_filter = f" of type '{table_type}'" if table_type else ""
            return f"No tables found in database '{database_name}'{type_filter}"
        
        # Format sizes for better readability
        for row in result:
            row['size'] = format_bytes((row.get('size_mb', 0) or 0) * 1024 * 1024)
            row['data_size'] = format_bytes((row.get('data_mb', 0) or 0) * 1024 * 1024)
            row['index_size'] = format_bytes((row.get('index_mb', 0) or 0) * 1024 * 1024)
            
        return format_table_data(result, f"Tables in '{database_name}' Database")
        
    except Exception as e:
        logger.error(f"Failed to get table list: {e}")
        return f"Error retrieving table list: {e}"


@mcp.tool()
async def get_table_schema_info(table_name: str, database_name: Optional[str] = None) -> str:
    """
    [Tool Purpose]: Get detailed schema information for a specific table or entire database
    
    [Exact Functionality]:
    - If table_name provided: Show all columns, indexes, foreign keys for that table
    - If table_name empty: Show overview of all tables in the database
    - Display table statistics, constraints, and engine information
    - Include column comments and default values
    
    [Required Use Cases]:
    - When user requests "table schema", "table structure", "describe table"
    - When analyzing table design and constraints
    - When requesting database-wide schema analysis with empty table_name
    
    Args:
        table_name: Name of the table to analyze (empty string for database overview)
        database_name: Database containing the table (uses current database if omitted)
    
    Returns:
        Formatted string with detailed table schema information or database overview
    """
    try:
        # Use current database if not specified
        if not database_name:
            current_db = await get_current_database_name()
            if current_db:
                database_name = current_db
            else:
                # Provide helpful guidance with available databases
                db_list = await get_database_list()
                return f"No database specified and no current database selected.\n\nTo get table schema information, please specify a database name.\n\n{db_list}"
        
        # If table_name is empty, return database overview
        if not table_name or table_name.strip() == "":
            return await get_database_overview(database_name)
        
        # Validate that the table exists
        table_check_query = """
        SELECT COUNT(*) as count
        FROM information_schema.tables
        WHERE table_schema = %s AND table_name = %s
        """
        
        table_exists = await execute_query(table_check_query, [database_name, table_name], database=database_name)
        
        if not table_exists or table_exists[0]['count'] == 0:
            # Provide available tables in the database
            tables_query = """
            SELECT TABLE_NAME as table_name, TABLE_TYPE as table_type, ENGINE, TABLE_ROWS as table_rows
            FROM information_schema.tables
            WHERE table_schema = %s AND table_type = 'BASE TABLE'
            ORDER BY TABLE_NAME
            """
            available_tables = await execute_query(tables_query, [database_name], database=database_name)
            
            if available_tables:
                tables_list = format_table_data(available_tables, f"Available tables in '{database_name}' database")
                return f"Table '{table_name}' not found in database '{database_name}'.\n\n{tables_list}"
            else:
                return f"Table '{table_name}' not found in database '{database_name}' and no tables exist in this database."
        
        # Continue with existing table-specific logic...
        
        # Get column information
        columns_query = """
        SELECT 
            column_name AS column_name,
            data_type AS data_type,
            is_nullable AS is_nullable,
            column_default AS column_default,
            extra AS extra,
            column_key AS column_key,
            column_comment AS column_comment,
            character_maximum_length AS character_maximum_length,
            numeric_precision AS numeric_precision,
            numeric_scale AS numeric_scale
        FROM information_schema.columns
        WHERE table_schema = %s AND table_name = %s
        ORDER BY ordinal_position
        """
        
        # Get indexes
        indexes_query = """
        SELECT 
            index_name AS index_name,
            column_name AS column_name,
            seq_in_index AS seq_in_index,
            non_unique AS non_unique,
            index_type AS index_type,
            index_comment AS index_comment
        FROM information_schema.statistics
        WHERE table_schema = %s AND table_name = %s
        ORDER BY index_name, seq_in_index
        """
        
        # Get foreign keys
        fk_query = """
        SELECT 
            kcu.constraint_name AS constraint_name,
            kcu.column_name AS column_name,
            kcu.referenced_table_schema AS referenced_table_schema,
            kcu.referenced_table_name AS referenced_table_name,
            kcu.referenced_column_name AS referenced_column_name,
            rc.update_rule AS update_rule,
            rc.delete_rule AS delete_rule
        FROM information_schema.key_column_usage kcu
        JOIN information_schema.referential_constraints rc 
            ON kcu.constraint_name = rc.constraint_name 
            AND kcu.constraint_schema = rc.constraint_schema
        WHERE kcu.table_schema = %s AND kcu.table_name = %s
        ORDER BY kcu.constraint_name, kcu.ordinal_position
        """
        
        params = [database_name, table_name]
        
        columns = await execute_query(columns_query, params, database=database_name)
        indexes = await execute_query(indexes_query, params, database=database_name)
        foreign_keys = await execute_query(fk_query, params, database=database_name)
        
        if not columns:
            # Provide helpful guidance with available tables
            table_list_result = await get_table_list(database_name)
            return f"Table '{table_name}' not found in database '{database_name}'.\n\nAvailable tables:\n{table_list_result}"
        
        result = [f"=== Table Schema: {database_name}.{table_name} ===\n"]
        
        # Column information
        result.append("=== Columns ===")
        for col in columns:
            col_def = f"{col['column_name']} {col['data_type']}"
            
            # Add length/precision
            if col['character_maximum_length']:
                col_def += f"({col['character_maximum_length']})"
            elif col['numeric_precision']:
                if col['numeric_scale']:
                    col_def += f"({col['numeric_precision']},{col['numeric_scale']})"
                else:
                    col_def += f"({col['numeric_precision']})"
            
            # Add constraints
            if col['is_nullable'] == 'NO':
                col_def += " NOT NULL"
            if col['column_default'] is not None:
                col_def += f" DEFAULT {col['column_default']}"
            if col['extra']:
                col_def += f" {col['extra']}"
            if col['column_key']:
                col_def += f" ({col['column_key']})"
            if col['column_comment']:
                col_def += f" COMMENT '{col['column_comment']}'"
                
            result.append(f"  {col_def}")
        
        # Index information
        if indexes:
            result.append("\n=== Indexes ===")
            current_index = None
            index_columns = []
            
            for idx in indexes:
                if current_index != idx['index_name']:
                    if current_index:
                        unique = "" if index_columns[0]['non_unique'] else "UNIQUE "
                        cols = ", ".join([ic['column_name'] for ic in index_columns])
                        index_type = index_columns[0].get('index_type', '')
                        result.append(f"  {unique}{current_index} ({cols}) {index_type}")
                    
                    current_index = idx['index_name']
                    index_columns = [idx]
                else:
                    index_columns.append(idx)
            
            # Add last index
            if current_index and index_columns:
                unique = "" if index_columns[0]['non_unique'] else "UNIQUE "
                cols = ", ".join([ic['column_name'] for ic in index_columns])
                index_type = index_columns[0].get('index_type', '')
                result.append(f"  {unique}{current_index} ({cols}) {index_type}")
        
        # Foreign key information
        if foreign_keys:
            result.append("\n=== Foreign Keys ===")
            for fk in foreign_keys:
                fk_def = f"{fk['constraint_name']}: {fk['column_name']} -> {fk['referenced_table_schema']}.{fk['referenced_table_name']}.{fk['referenced_column_name']}"
                if fk['update_rule'] != 'RESTRICT' or fk['delete_rule'] != 'RESTRICT':
                    fk_def += f" (ON UPDATE {fk['update_rule']}, ON DELETE {fk['delete_rule']})"
                result.append(f"  {fk_def}")
        
        return "\n".join(result)
        
    except Exception as e:
        logger.error(f"Failed to get table schema info: {e}")
        return f"Error retrieving table schema info: {e}"


async def get_all_databases_tables(table_type: Optional[str] = None) -> str:
    """Helper function to get table list from all user databases"""
    try:
        query = """
        SELECT 
            table_schema as database_name,
            table_name,
            table_type,
            engine,
            table_rows,
            ROUND((data_length + index_length) / 1024 / 1024, 2) as size_mb,
            table_comment
        FROM information_schema.tables
        WHERE table_schema NOT IN ('information_schema', 'performance_schema', 'mysql', 'sys')
        """
        
        params = []
        if table_type:
            query += " AND table_type = %s"
            params.append(table_type.upper())
            
        query += " ORDER BY table_schema, table_name LIMIT 50"
        
        result = await execute_query(query, params)
        if not result:
            type_filter = f" of type '{table_type}'" if table_type else ""
            return f"No user-created tables found{type_filter}.\n\nAvailable databases:\n" + await get_database_list()
        
        # Format sizes for better readability    
        for row in result:
            row['size'] = format_bytes((row.get('size_mb', 0) or 0) * 1024 * 1024)
            
        title = f"Tables from All User Databases (showing up to 50)"
        if table_type:
            title += f" - Type: {table_type}"
            
        return format_table_data(result, title)
    except Exception as e:
        logger.error(f"Failed to get all databases tables: {e}")
        return f"Error retrieving tables from all databases: {e}"


async def get_all_databases_table_sizes(limit: int = 20) -> str:
    """Helper function to get table sizes from all user databases"""
    try:
        query = """
        SELECT 
            table_schema as database_name,
            table_name,
            table_rows,
            ROUND(data_length / 1024 / 1024, 2) as data_mb,
            ROUND(index_length / 1024 / 1024, 2) as index_mb,
            ROUND((data_length + index_length) / 1024 / 1024, 2) as total_mb,
            ROUND(data_length / table_rows, 2) as avg_row_bytes
        FROM information_schema.tables
        WHERE table_schema NOT IN ('information_schema', 'performance_schema', 'mysql', 'sys')
          AND table_type = 'BASE TABLE'
          AND (data_length + index_length) > 0
        ORDER BY (data_length + index_length) DESC
        LIMIT %s
        """
        
        result = await execute_query(query, [limit])
        
        if not result:
            return "No tables with size data found in any user database"
        
        # Format sizes for better readability
        for row in result:
            row['data_size'] = format_bytes((row.get('data_mb', 0) or 0) * 1024 * 1024)
            row['index_size'] = format_bytes((row.get('index_mb', 0) or 0) * 1024 * 1024)
            row['total_size'] = format_bytes((row.get('total_mb', 0) or 0) * 1024 * 1024)
            row['avg_row_size'] = format_bytes(row.get('avg_row_bytes', 0) or 0)
            
        return format_table_data(result, f"Top {limit} Tables by Size Across All Databases")
        
    except Exception as e:
        logger.error(f"Failed to get all databases table sizes: {e}")
        return f"Error retrieving table sizes from all databases: {e}"


async def get_database_overview(database_name: str) -> str:
    """Helper function to get database overview with all tables"""
    try:
        overview_query = """
        SELECT 
            table_name,
            table_type,
            engine,
            table_rows,
            ROUND(data_length / 1024 / 1024, 2) as data_mb,
            ROUND(index_length / 1024 / 1024, 2) as index_mb,
            ROUND((data_length + index_length) / 1024 / 1024, 2) as total_mb,
            table_comment
        FROM information_schema.tables
        WHERE table_schema = %s
        ORDER BY table_type, table_name
        """
        
        result = await execute_query(overview_query, [database_name])
        
        if not result:
            return f"No tables found in database '{database_name}'"
        
        # Format sizes for better readability
        for row in result:
            data_mb = row.get('data_mb', 0) or 0
            index_mb = row.get('index_mb', 0) or 0
            total_mb = row.get('total_mb', 0) or 0
            
            row['data_size'] = format_bytes(data_mb * 1024 * 1024) if data_mb > 0 else "0 B"
            row['index_size'] = format_bytes(index_mb * 1024 * 1024) if index_mb > 0 else "0 B"
            row['total_size'] = format_bytes(total_mb * 1024 * 1024) if total_mb > 0 else "0 B"
            
        return format_table_data(result, f"Database Overview for '{database_name}'")
        
    except Exception as e:
        logger.error(f"Failed to get database overview: {e}")
        return f"Error retrieving database overview: {e}"


@mcp.tool()
async def get_mysql_config(database_name: Optional[str] = None, search_term: Optional[str] = None) -> str:
    """
    [Tool Purpose]: Get MySQL server configuration variables
    
    [Exact Functionality]:
    - Show server configuration variables and their values
    - Filter by search term if provided
    - Display both global and session variables
    - Show variable descriptions where available
    
    [Required Use Cases]:
    - When user requests "MySQL config", "server variables", "configuration"
    - When diagnosing configuration issues
    - When checking specific settings
    
    Args:
        database_name: Database name to connect to (uses default if omitted)
        search_term: Filter variables by name containing this term
    
    Returns:
        Formatted string with MySQL configuration
    """
    try:
        query = """
        SELECT 
            variable_name,
            variable_value
        FROM performance_schema.global_variables
        """
        
        params = []
        if search_term:
            query += " WHERE variable_name LIKE %s"
            params.append(f"%{search_term}%")
            
        query += " ORDER BY variable_name"
        
        result = await execute_query(query, params, database=database_name)
        
        if not result:
            search_info = f" matching '{search_term}'" if search_term else ""
            return f"No configuration variables found{search_info}"
        
        title = f"MySQL Configuration"
        if search_term:
            title += f" (filtered by '{search_term}')"
            
        return format_table_data(result, title)
        
    except Exception as e:
        logger.error(f"Failed to get MySQL config: {e}")
        return f"Error retrieving MySQL config: {e}"


@mcp.tool()
async def get_user_list(database_name: Optional[str] = None) -> str:
    """
    [Tool Purpose]: List visible MySQL accounts and authentication settings. For grants use get_user_privileges.
    
    [Exact Functionality]:
    - Show all MySQL users with their host patterns
    - Display account status and authentication info
    - Show password expiration and locking status
    - Include SSL and resource limit information
    
    [Required Use Cases]:
    - When user requests "user list", "MySQL users", "account info"
    - When managing user access and security
    - When auditing user accounts
    
    Args:
        database_name: Database name to connect to (uses default if omitted)
    
    Returns:
        Formatted string with user account information
    """
    try:
        query = """
        SELECT 
            user,
            host,
            account_locked,
            password_expired,
            password_last_changed,
            password_lifetime,
            plugin,
            CASE
                WHEN authentication_string IS NULL THEN NULL
                WHEN authentication_string = '' THEN ''
                ELSE '***'
            END AS authentication_string,
            ssl_type,
            max_connections,
            max_user_connections
        FROM mysql.user
        ORDER BY user, host
        """
        
        result = await execute_query(query, database=database_name)
        
        if not result:
            return "No users found"
        
        # Format the results for better readability
        for row in result:
            # Convert Y/N to Yes/No
            row['account_locked'] = 'Yes' if row['account_locked'] == 'Y' else 'No'
            row['password_expired'] = 'Yes' if row['password_expired'] == 'Y' else 'No'

        return format_table_data(result, "MySQL Users")
        
    except Exception as e:
        logger.error(f"Failed to get user list: {e}")
        return f"Error retrieving user list: {e}"


@mcp.tool()
async def get_server_status(
    database_name: Optional[str] = None,
    search_term: Optional[str] = None,
    scope: Literal["global", "session"] = "global",
) -> str:
    """
    [Tool Purpose]: Get MySQL server status variables and performance counters
    
    [Exact Functionality]:
    - Show server status variables with current values
    - Display performance counters and operational metrics
    - Filter by search term if provided
    - Include connection, query, and resource statistics
    
    [Required Use Cases]:
    - When user requests "server status", "MySQL status", "performance metrics"
    - When monitoring server health and performance
    - When diagnosing operational issues
    
    Args:
        database_name: Database name to connect to (uses default if omitted)
        scope: Server totals or the new monitoring connection only.
        search_term: Filter status variables by name containing this term
    
    Returns:
        Formatted string with server status information
    """
    try:
        query = "SHOW SESSION STATUS" if scope == "session" else "SHOW GLOBAL STATUS"
        params = []

        if search_term:
            query += " LIKE %s"
            params.append(f"%{search_term}%")

        result = await execute_query(query, params, database=database_name)
        
        if not result:
            search_info = f" matching '{search_term}'" if search_term else ""
            return f"No status variables found{search_info}"
        
        # Convert to consistent format
        formatted_result = []
        for row in result:
            # Handle different column name formats
            var_name = row.get('Variable_name') or row.get('variable_name')
            var_value = row.get('Value', row.get('variable_value'))
            formatted_result.append({
                'variable_name': var_name,
                'value': var_value
            })
        
        title = f"MySQL Server Status ({scope})"
        if search_term:
            title += f" (filtered by '{search_term}')"
            
        return format_table_data(formatted_result, title)
        
    except Exception as e:
        logger.error(f"Failed to get server status: {e}")
        return f"Error retrieving server status: {e}"


@mcp.tool()
async def get_table_size_info(database_name: Optional[str] = None, limit: int = 20) -> str:
    """
    [Tool Purpose]: Get table size information and storage analysis
    
    [Exact Functionality]:
    - Show table sizes with data and index breakdown
    - Display size ratios and storage efficiency
    - Order by total size (largest first)
    - Include row counts and average row sizes
    
    [Required Use Cases]:
    - When user requests "table sizes", "largest tables", "storage analysis"
    - When planning database optimization
    - When monitoring storage usage
    
    Args:
        database_name: Database name to analyze (uses current database if omitted, shows all if none)
        limit: Maximum number of tables to return (default: 20)
    
    Returns:
        Formatted string with table size information
    """
    try:
        # If no database specified, analyze all databases
        if not database_name:
            current_db = await get_current_database_name()
            if current_db:
                database_name = current_db
            else:
                return await get_all_databases_table_sizes(limit)
        
        query = """
        SELECT 
            table_name,
            table_rows,
            ROUND(data_length / 1024 / 1024, 2) as data_mb,
            ROUND(index_length / 1024 / 1024, 2) as index_mb,
            ROUND((data_length + index_length) / 1024 / 1024, 2) as total_mb,
            ROUND(data_length / NULLIF(table_rows, 0), 2) as avg_row_bytes,
            ROUND((index_length / (data_length + index_length)) * 100, 2) as index_ratio_pct
        FROM information_schema.tables
        WHERE table_schema = %s 
          AND table_type = 'BASE TABLE'
          AND (data_length + index_length) > 0
        ORDER BY (data_length + index_length) DESC
        LIMIT %s
        """
        
        result = await execute_query(query, [database_name, limit], database=database_name)
        
        if not result:
            return f"No tables with size data found in database '{database_name}'"
        
        # Format sizes for better readability
        for row in result:
            row['data_size'] = format_bytes((row.get('data_mb', 0) or 0) * 1024 * 1024)
            row['index_size'] = format_bytes((row.get('index_mb', 0) or 0) * 1024 * 1024)
            row['total_size'] = format_bytes((row.get('total_mb', 0) or 0) * 1024 * 1024)
            row['avg_row_size'] = format_bytes(row.get('avg_row_bytes', 0) or 0)
            
        return format_table_data(result, f"Top {limit} Tables by Size in '{database_name}' Database")
        
    except Exception as e:
        logger.error(f"Failed to get table size info: {e}")
        return f"Error retrieving table size info: {e}"


@mcp.tool()
async def get_database_size_info(database_name: Optional[str] = None) -> str:
    """
    [Tool Purpose]: Get database size information and storage distribution
    
    [Exact Functionality]:
    - Show database sizes with table counts
    - Display total, data, and index size breakdown
    - Compare databases by storage usage
    - Include average table sizes
    
    [Required Use Cases]:
    - When user requests "database sizes", "storage usage", "database capacity"
    - When planning database resources
    - When monitoring growth trends
    
    Args:
        database_name: Specific database name to analyze (analyzes all databases if omitted)
    
    Returns:
        Formatted string with database size information
    """
    try:
        if database_name:
            # Analyze specific database
            query = """
            SELECT 
                table_schema as database_name,
                COUNT(*) as table_count,
                ROUND(SUM(data_length) / 1024 / 1024, 2) as data_mb,
                ROUND(SUM(index_length) / 1024 / 1024, 2) as index_mb,
                ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) as total_mb,
                ROUND(AVG(data_length + index_length) / 1024 / 1024, 2) as avg_table_mb
            FROM information_schema.tables
            WHERE table_schema = %s AND table_type = 'BASE TABLE'
            GROUP BY table_schema
            """
            params = [database_name]
        else:
            # Analyze all user databases
            query = """
            SELECT 
                table_schema as database_name,
                COUNT(*) as table_count,
                ROUND(SUM(data_length) / 1024 / 1024, 2) as data_mb,
                ROUND(SUM(index_length) / 1024 / 1024, 2) as index_mb,
                ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) as total_mb,
                ROUND(AVG(data_length + index_length) / 1024 / 1024, 2) as avg_table_mb
            FROM information_schema.tables
            WHERE table_schema NOT IN ('information_schema', 'performance_schema', 'mysql', 'sys')
              AND table_type = 'BASE TABLE'
            GROUP BY table_schema
            ORDER BY SUM(data_length + index_length) DESC
            """
            params = []
        
        result = await execute_query(query, params, database=database_name)
        
        if not result:
            target = f"database '{database_name}'" if database_name else "any user databases"
            return f"No size data found for {target}"
        
        # Format sizes for better readability
        for row in result:
            row['data_size'] = format_bytes((row.get('data_mb', 0) or 0) * 1024 * 1024)
            row['index_size'] = format_bytes((row.get('index_mb', 0) or 0) * 1024 * 1024)
            row['total_size'] = format_bytes((row.get('total_mb', 0) or 0) * 1024 * 1024)
            row['avg_table_size'] = format_bytes((row.get('avg_table_mb', 0) or 0) * 1024 * 1024)
            
        title = f"Database Size Information"
        if database_name:
            title += f" for '{database_name}'"
            
        return format_table_data(result, title)
        
    except Exception as e:
        logger.error(f"Failed to get database size info: {e}")
        return f"Error retrieving database size info: {e}"


@mcp.tool()
async def get_index_usage_stats(
    database_name: Optional[str] = None, limit: int = 20, include_usage: bool = True
) -> str:
    """List index columns by estimated cardinality for one database.

    Cumulative fetch counts and wait seconds repeat per index column. Never
    sum across columns. Disable include_usage for metadata only. NULL means
    unavailable. Selectivity alone cannot establish efficiency.
    """
    try:
        # Use current database if not specified
        if not database_name:
            current_db = await get_current_database_name()
            if current_db:
                database_name = current_db
            else:
                # Provide helpful guidance with available databases
                db_list = await get_database_list()
                return f"No database specified and no current database selected.\n\nTo get index statistics, please specify a database name.\n\n{db_list}"
        
        query = """
        SELECT s.table_name, s.index_name, s.column_name, s.seq_in_index,
               s.cardinality, s.index_type, s.non_unique,
               ROUND(100 * s.cardinality / NULLIF(t.table_rows, 0), 2)
                   AS selectivity_pct,
               CASE WHEN s.index_name = 'PRIMARY' THEN 'PRIMARY'
                    WHEN s.non_unique = 0 THEN 'UNIQUE'
                    ELSE 'INDEX' END AS index_category
        {fields}
        FROM information_schema.statistics s
        JOIN information_schema.tables t USING (table_schema, table_name)
        {usage_join}
        WHERE s.table_schema = %s
        ORDER BY s.cardinality DESC, s.table_name, s.index_name, s.seq_in_index
        LIMIT %s
        """
        params = [database_name, limit]
        title = f"Top {limit} index columns for {database_name}"
        if include_usage:
            sql = query.format(
                fields=", u.count_fetch, u.sum_timer_wait / 1e12 AS wait_sec",
                usage_join="""
                LEFT JOIN performance_schema.table_io_waits_summary_by_index_usage u
                  ON u.object_schema = s.table_schema AND u.object_name = s.table_name
                 AND u.index_name = s.index_name AND @@performance_schema = 1""",
            )
            try:
                rows = await execute_query(sql, params, database=database_name)
                return format_table_data(rows, title)
            except Exception as exc:
                title += f" (metadata only, usage unavailable: {exc})"
        sql = query.format(fields="", usage_join="")
        rows = await execute_query(sql, params, database=database_name)
        return title + "\n" + format_table_data(rows)

    except Exception as e:
        logger.error(f"Failed to get index usage stats: {e}")
        return f"Error retrieving index usage stats: {e}"


@mcp.tool()
async def get_connection_info(database_name: Optional[str] = None) -> str:
    """
    [Tool Purpose]: Get current connection and process information
    
    [Exact Functionality]:
    - Show active connections with detailed process information
    - Display current state duration and current operations
    - Include user, host, and database context for each connection
    - Filter out system processes for clarity
    
    [Required Use Cases]:
    - When user requests "connection info", "active processes", "session details"
    - When monitoring database activity and user sessions
    - When diagnosing connection issues
    
    Args:
        database_name: Database name to connect to (uses default if omitted)
    
    Returns:
        Formatted string with connection information
    """
    try:
        version = await ensure_min_supported_version(database=database_name)
        query = f"""
        SELECT
            id as connection_id,
            user,
            host,
            db as database_name,
            command,
            time as duration_sec,
            state,
            SUBSTRING(COALESCE(info, ''), 1, 100) as current_query
        FROM {processlist_source(version)}
        WHERE user != 'system user' AND user IS NOT NULL
        ORDER BY time DESC, id
        """

        result = await execute_query(query, database=database_name)
        
        if not result:
            return "No active connections found"
        
        # Format duration for better readability
        for row in result:
            duration_sec = row.get('duration_sec', 0) or 0
            row['duration'] = format_duration(duration_sec)
            
            # Clean up query display
            current_query = row.get('current_query', '') or ''
            if len(current_query.strip()) == 0:
                row['current_query'] = '(idle)'
            elif current_query == 'NULL':
                row['current_query'] = '(no current query)'
            
        return format_table_data(result, "Current Database Connections")
        
    except Exception as e:
        logger.error(f"Failed to get connection info: {e}")
        return f"Error retrieving connection info: {e}"


@mcp.tool()
async def get_slow_queries(
    database_name: Optional[str] = None,
    limit: int = 20,
    sort_by: Literal["total", "average", "maximum", "count"] = "total",
) -> str:
    """Rank cumulative Performance Schema statement digests, including fast SQL.

    Filter by default schema with database_name (all if omitted). Sort by
    total, average or maximum execution time, or count. Return up to limit rows.
    """
    try:
        # Check if Performance Schema is enabled
        if not await check_performance_schema_enabled(database_name):
            return "Performance Schema is not enabled. Cannot retrieve slow query data."
        
        query = await get_slow_queries_query(database_name, sort_by)
        params = [database_name, limit] if database_name else [limit]
        result = await execute_query(query + " LIMIT %s", params, database=database_name)
        if not result:
            return "No statement digests found"
        for row in result:
            # Format timing columns
            row['total_time'] = format_duration(row.get('total_time_sec'))
            row['avg_time'] = format_duration(row.get('avg_time_sec'))
            
        return format_table_data(result, f"Top {limit} statement digests by {sort_by}")
        
    except Exception as e:
        logger.error(f"Failed to get slow queries: {e}")
        return f"Error retrieving slow queries: {e}"


@mcp.tool()
async def get_table_io_stats(database_name: Optional[str] = None, limit: int = 20) -> str:
    """Rank up to limit tables by cumulative I/O wait time.

    Filter by database_name or include all schemas except performance_schema.
    Reads count fetches. Writes include inserts, updates and deletes.
    """
    try:
        # Check if Performance Schema is enabled
        if not await check_performance_schema_enabled(database_name):
            return "Performance Schema is not enabled. Cannot retrieve I/O statistics."
        
        query = await get_table_io_stats_query(database=database_name)
        params = [database_name, limit] if database_name else [limit]
        result = await execute_query(query + " LIMIT %s", params, database=database_name)

        if not result:
            return "No table I/O statistics found"
        
        # Format the results for better readability
        for row in result:
            # Format timing columns
            for time_col in ['read_time_sec', 'write_time_sec', 'fetch_time_sec', 
                           'insert_time_sec', 'update_time_sec', 'delete_time_sec']:
                if time_col in row and row[time_col]:
                    time_key = time_col.replace('_sec', '')
                    row[time_key] = format_duration(row[time_col])
            
        return format_table_data(result, f"Top {limit} Tables by I/O Activity")
        
    except Exception as e:
        logger.error(f"Failed to get table I/O stats: {e}")
        return f"Error retrieving table I/O stats: {e}"


@mcp.tool()
async def get_lock_monitoring(database_name: Optional[str] = None) -> str:
    """List granted and waiting data locks, optionally filtered by object schema.

    MySQL 5.7 reports only locks involved in contention. Use get_lock_waits
    for blocking relationships. Connection time describes the session state.
    """
    try:
        version = await ensure_min_supported_version(database_name)
        if (
            version.has_data_locks_table
            and not await check_performance_schema_enabled(database_name)
        ):
            return "Performance Schema is disabled. Cannot inspect data locks."
        query = await get_lock_waits_query(database_name, version)
        params = [database_name] if database_name else []
        result = await execute_query(query, params, database=database_name)

        if not result:
            return "No visible locks (5.7 reports contention only)"
        
        # Format the results for better readability
        for row in result:
            # Format duration
            if row.get('time'):
                row['duration'] = format_duration(row['time'])
        
        return format_table_data(result, "Current locks (5.7 reports contention only)")
        
    except Exception as e:
        logger.error(f"Failed to get lock monitoring: {e}")
        return f"Error retrieving lock monitoring: {e}"


@mcp.tool()
async def get_current_database_info(database_name: Optional[str] = None) -> str:
    """
    [Tool Purpose]: Get information about the currently connected or specified database
    
    [Exact Functionality]:
    - Show database name, character set, and collation
    - Display database size and table count
    - Show creation time if available
    - Include storage engine distribution
    
    [Required Use Cases]:
    - When user requests "current database", "database info", "database details"
    - When getting context about the working database
    
    Args:
        database_name: Database name to analyze (uses current database if omitted, shows available databases if none)
    
    Returns:
        Formatted string with database information or available databases
    """
    try:
        # Use current database if not specified
        if not database_name:
            current_db = await get_current_database_name()
            if current_db:
                database_name = current_db
            else:
                # Provide helpful guidance with available databases
                db_list = await get_database_list()
                return f"No database specified and no current database selected.\n\nTo get database information, please specify a database name.\n\n{db_list}"
        
        # Get database info
        db_query = """
        SELECT 
            schema_name as database_name,
            default_character_set_name as charset,
            default_collation_name as collation
        FROM information_schema.schemata
        WHERE schema_name = %s
        """
        
        # Get table count and size
        tables_query = """
        SELECT 
            COUNT(*) as table_count,
            ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) as total_size_mb,
            ROUND(SUM(data_length) / 1024 / 1024, 2) as data_size_mb,
            ROUND(SUM(index_length) / 1024 / 1024, 2) as index_size_mb
        FROM information_schema.tables
        WHERE table_schema = %s
        """
        
        # Get storage engine distribution
        engines_query = """
        SELECT 
            ENGINE,
            COUNT(*) as table_count
        FROM information_schema.tables
        WHERE table_schema = %s AND table_type = 'BASE TABLE'
        GROUP BY ENGINE
        ORDER BY table_count DESC
        """
        
        params = [database_name]
        
        db_info = await execute_single_query(db_query, params, database=database_name)
        tables_info = await execute_single_query(tables_query, params, database=database_name)
        engines_info = await execute_query(engines_query, params, database=database_name)
        
        if not db_info:
            # Provide helpful guidance with available databases
            db_list = await get_database_list()
            return f"Database '{database_name}' not found.\n\nAvailable databases:\n{db_list}"
        
        result = [f"=== Database Information: {database_name} ===\n"]
        
        # Basic info
        result.append(f"Character Set: {db_info['charset']}")
        result.append(f"Collation: {db_info['collation']}")
        
        # Size and table info
        if tables_info:
            result.append(f"Table Count: {tables_info['table_count']}")
            if tables_info['total_size_mb']:
                result.append(f"Total Size: {format_bytes(tables_info['total_size_mb'] * 1024 * 1024)}")
                result.append(f"Data Size: {format_bytes(tables_info['data_size_mb'] * 1024 * 1024)}")
                result.append(f"Index Size: {format_bytes(tables_info['index_size_mb'] * 1024 * 1024)}")
        
        # Storage engines
        if engines_info:
            result.append("\n=== Storage Engines ===")
            for engine in engines_info:
                engine_name = engine.get('ENGINE') or engine.get('engine', 'Unknown')
                table_count = engine.get('table_count', 0)
                result.append(f"{engine_name}: {table_count} tables")
        
        return "\n".join(result)
        
    except Exception as e:
        logger.error(f"Failed to get current database info: {e}")
        return f"Error retrieving database info: {e}"


RowLimit = Annotated[int, Field(ge=1, le=500)]


async def _report(
    title: str,
    sql: str,
    params: list | None = None,
    limit: int | None = None,
) -> str:
    """Bound SELECT results and explicitly identify truncated output."""
    if limit is not None:
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        sql += " LIMIT %s"
        params = [*(params or []), limit + 1]
    rows = await execute_query(sql, params)
    if limit is not None and len(rows) > limit:
        title += f" (truncated to {limit} rows)"
        rows = rows[:limit]
    return format_table_data(rows, title)


@mcp.tool()
async def get_transactions(limit: RowLimit = 20) -> str:
    """List InnoDB transactions, including idle open transactions, oldest first."""
    return await _report(
        "transactions",
        """
        SELECT trx_id, trx_mysql_thread_id AS connection_id, trx_state,
               trx_started, TIMESTAMPDIFF(SECOND, trx_started, NOW()) AS age_sec,
               trx_wait_started, trx_rows_locked, trx_rows_modified, trx_is_read_only,
               trx_isolation_level, trx_query
        FROM information_schema.innodb_trx
        ORDER BY trx_started, trx_id
        """,
        limit=limit,
    )


@mcp.tool()
async def get_lock_waits(limit: RowLimit = 20) -> str:
    """Pair waiting and blocking InnoDB sessions with SQL and wait age via sys."""
    return await _report(
        "lock waits",
        """
        SELECT wait_started, wait_age_secs, locked_table, locked_index,
               waiting_trx_id, waiting_pid, waiting_query, waiting_lock_mode,
               blocking_trx_id, blocking_pid, blocking_query, blocking_lock_mode
        FROM sys.innodb_lock_waits
        ORDER BY wait_age_secs DESC
        """,
        limit=limit,
    )


@mcp.tool()
async def get_metadata_locks(limit: RowLimit = 20) -> str:
    """List metadata requests and owners, pending first. Requires MDL instrumentation."""
    return await _report(
        "metadata locks",
        """
        SELECT m.object_type, m.object_schema, m.object_name, m.lock_type,
               m.lock_duration, m.lock_status, t.processlist_id AS connection_id,
               t.processlist_time AS state_sec, t.processlist_info AS current_sql
        FROM performance_schema.metadata_locks m
        LEFT JOIN performance_schema.threads t ON t.thread_id = m.owner_thread_id
        ORDER BY m.lock_status = 'PENDING' DESC, t.processlist_time DESC
        """,
        limit=limit,
    )


@mcp.tool()
async def get_innodb_status() -> str:
    """Show the InnoDB monitor snapshot including the latest detected deadlock if retained. May contain SQL and row data."""
    return await _report("InnoDB monitor", "SHOW ENGINE INNODB STATUS")


@mcp.tool()
async def get_buffer_pool_stats(limit: RowLimit = 20) -> str:
    """Show InnoDB buffer pool pages and engine-reported hit rate per thousand."""
    return await _report(
        "buffer pool stats",
        """
        SELECT pool_id, pool_size AS total_pages, free_buffers AS free_pages,
               database_pages, modified_database_pages AS dirty_pages,
               number_pages_read, number_pages_written, number_pages_get,
               hit_rate AS engine_hit_per_mille
        FROM information_schema.innodb_buffer_pool_stats
        ORDER BY pool_id
        """,
        limit=limit,
    )


@mcp.tool()
async def get_innodb_metrics(limit: RowLimit = 20) -> str:
    """Show InnoDB log, purge, undo, checkpoint and buffer metrics, including collection status."""
    return await _report(
        "innodb metrics",
        """
        SELECT name, subsystem, count, count_reset, time_enabled, time_reset, status
        FROM information_schema.innodb_metrics
        WHERE subsystem IN ('log', 'purge', 'transaction', 'buffer')
           OR name REGEXP 'undo|checkpoint|history_len|redo'
        ORDER BY status = 'enabled' DESC, name
        """,
        limit=limit,
    )


@mcp.tool()
async def get_connection_summary(limit: RowLimit = 20) -> str:
    """Group visible sessions by account, client endpoint and database. Compare with global connection counts and configured ceiling."""
    source = processlist_source(await ensure_min_supported_version())
    return await _report(
        "connection summary",
        f"""
        SELECT user, CASE WHEN host REGEXP ':[0-9]+$'
               THEN LEFT(host, LENGTH(host) - LENGTH(SUBSTRING_INDEX(host, ':', -1)) - 1)
               ELSE host END AS client_host, db,
               COUNT(*) AS sessions, SUM(command = 'Sleep') AS sleeping,
               MAX(time) AS longest_state_sec, @@global.max_connections AS max_connections,
               (SELECT variable_value FROM performance_schema.global_status
                WHERE variable_name = 'Threads_connected') AS connected_total
        FROM {source}
        GROUP BY user, client_host, db
        ORDER BY sessions DESC
        """,
        limit=limit,
    )


@mcp.tool()
async def get_wait_events(limit: RowLimit = 20) -> str:
    """Rank cumulative non-idle Performance Schema waits by total seconds."""
    return await _report(
        "wait events",
        """
        SELECT event_name, count_star, sum_timer_wait / 1e12 AS total_sec,
               max_timer_wait / 1e12 AS max_sec
        FROM performance_schema.events_waits_summary_global_by_event_name
        WHERE event_name <> 'idle' AND count_star > 0
        ORDER BY sum_timer_wait DESC
        """,
        limit=limit,
    )


@mcp.tool()
async def get_file_io_stats(limit: RowLimit = 20) -> str:
    """Rank files by cumulative wait and show physical file instrumentation counters."""
    return await _report(
        "file io stats",
        """
        SELECT file_name, event_name, count_read, count_write,
               sum_number_of_bytes_read, sum_number_of_bytes_write,
               sum_timer_wait / 1e12 AS wait_sec
        FROM performance_schema.file_summary_by_instance
        ORDER BY sum_timer_wait DESC
        """,
        limit=limit,
    )


@mcp.tool()
async def get_memory_usage(by_thread: bool = False, limit: RowLimit = 20) -> str:
    """Rank instrumented allocations globally or per thread. Excludes uninstrumented memory."""
    source = "memory_summary_global_by_event_name"
    field = ""
    if by_thread:
        source = "memory_summary_by_thread_by_event_name"
        field = "thread_id,"
    return await _report(
        "Instrumented memory",
        f"""
        SELECT {field} event_name, current_number_of_bytes_used AS current_bytes,
               high_number_of_bytes_used AS high_bytes
        FROM performance_schema.{source}
        ORDER BY current_number_of_bytes_used DESC
        """,
        limit=limit,
    )


@mcp.tool()
async def get_replication_status() -> str:
    """Report each replication channel, receiver/applier status, errors, delay and GTID sets. NULL lag is inconclusive."""
    version = await ensure_min_supported_version()
    sql = "SHOW REPLICA STATUS" if version >= MySQLVersion(8, 0, 22) else "SHOW SLAVE STATUS"
    rows = await execute_query(sql)
    fields = {
        "Channel_Name", "Replica_IO_Running", "Replica_SQL_Running",
        "Slave_IO_Running", "Slave_SQL_Running", "Seconds_Behind_Source",
        "Seconds_Behind_Master", "Last_IO_Errno", "Last_SQL_Errno",
        "Last_IO_Error", "Last_SQL_Error", "SQL_Delay", "SQL_Remaining_Delay",
        "Retrieved_Gtid_Set", "Executed_Gtid_Set", "Auto_Position",
    }
    visible = [{k: v for k, v in row.items() if k in fields} for row in rows]
    return format_table_data(visible, "Replication channels")


@mcp.tool()
async def get_group_replication_status() -> str:
    """Show Group Replication member state and role where available."""
    return await _report(
        "Group Replication members",
        "SELECT * FROM performance_schema.replication_group_members",
    )


@mcp.tool()
async def get_gtid_status() -> str:
    """Show configured GTID mode, consistency and executed and purged GTID sets."""
    return await _report(
        "GTID",
        """SELECT @@global.gtid_mode AS gtid_mode,
                  @@global.enforce_gtid_consistency AS enforce_gtid_consistency,
                  @@global.gtid_executed AS executed_set,
                  @@global.gtid_purged AS purged_set""",
    )


@mcp.tool()
async def get_binary_logs(limit: RowLimit = 20) -> str:
    """Show binary log position, retention settings and newest files. Snapshots may differ during rotation."""
    version = await ensure_min_supported_version()
    policy = await execute_query(
        "SHOW GLOBAL VARIABLES WHERE Variable_name IN "
        "('log_bin','binlog_expire_logs_seconds','expire_logs_days',"
        "'binlog_expire_logs_auto_purge')"
    )
    settings = {r["Variable_name"]: r["Value"] for r in policy}
    output = format_table_data([settings], "Binary logging")
    if settings["log_bin"] == "OFF":
        return output
    sql = "SHOW BINARY LOG STATUS" if version >= MySQLVersion(8, 4) else "SHOW MASTER STATUS"
    status = await _report("Position", sql)
    files = await execute_query("SHOW BINARY LOGS")
    title = f"Newest {min(limit, len(files))} of {len(files)} binary logs"
    return "\n".join([output, status, format_table_data(files[-limit:], title)])


@mcp.tool()
async def get_backup_readiness() -> str:
    """Inspect durability and point-in-time recovery settings. Backup success, coverage and restorability require external evidence."""
    return await _report(
        "Recovery prerequisites only",
        """SHOW GLOBAL VARIABLES WHERE Variable_name IN (
            'log_bin', 'binlog_format', 'binlog_row_image', 'sync_binlog',
            'binlog_expire_logs_seconds', 'expire_logs_days', 'gtid_mode',
            'innodb_flush_log_at_trx_commit', 'binlog_expire_logs_auto_purge'
        )""",
    )


@mcp.tool()
async def get_error_log(include_message: bool = False, limit: RowLimit = 20) -> str:
    """Show recent Performance Schema error log entries on MySQL 8.0.22+. Opt in to potentially sensitive message text."""
    if await ensure_min_supported_version() < MySQLVersion(8, 0, 22):
        return "Requires MySQL 8.0.22+ for performance_schema.error_log"
    fields = ", data" if include_message else ""
    return await _report(
        "Server error log",
        f"SELECT logged, thread_id, prio, error_code, subsystem{fields} "
        "FROM performance_schema.error_log ORDER BY logged DESC",
        limit=limit,
    )


@mcp.tool()
async def get_slow_log(include_sql: bool = False, limit: RowLimit = 20) -> str:
    """Read recent mysql.slow_log rows when TABLE logging is enabled. SQL literals are sensitive and require opt-in. Sorting can scan the log."""
    config = await execute_single_query(
        "SELECT @@global.slow_query_log AS enabled, @@global.log_output AS output"
    )
    if not config["enabled"] or "TABLE" not in config["output"].split(","):
        return "Slow log TABLE collection is disabled"
    fields = ", CONVERT(sql_text USING utf8mb4) AS sql_text" if include_sql else ""
    return await _report(
        "Slow log",
        f"SELECT start_time, query_time, lock_time, rows_sent, rows_examined, "
        f"db, thread_id{fields} FROM mysql.slow_log ORDER BY start_time DESC",
        limit=limit,
    )


@mcp.tool()
async def get_tablespace_info(limit: RowLimit = 20) -> str:
    """Show InnoDB file sizes and allocation in bytes. Host free space requires OS telemetry."""
    version = await ensure_min_supported_version()
    source = "innodb_tablespaces" if version >= 8 else "innodb_sys_tablespaces"
    return await _report(
        "InnoDB tablespaces",
        f"SELECT space, name, space_type, file_size, allocated_size "
        f"FROM information_schema.{source} ORDER BY allocated_size DESC",
        limit=limit,
    )


@mcp.tool()
async def get_unused_indexes(limit: RowLimit = 20) -> str:
    """List secondary indexes with zero observed fetches. Check uptime and instrumentation before review. Zero is never proof of redundancy."""
    return await _report(
        "unused indexes",
        """
        SELECT object_schema, object_name, index_name, count_fetch, count_write
        FROM performance_schema.table_io_waits_summary_by_index_usage
        WHERE index_name IS NOT NULL AND index_name <> 'PRIMARY' AND count_fetch = 0
          AND object_schema NOT IN ('mysql','sys','performance_schema','information_schema')
        ORDER BY object_schema, object_name, index_name
        """,
        limit=limit,
    )


@mcp.tool()
async def get_redundant_indexes(limit: RowLimit = 20) -> str:
    """Review sys prefix and duplicate index candidates. Verify uniqueness and constraints before acting."""
    return await _report(
        "redundant indexes",
        """
        SELECT table_schema, table_name, redundant_index_name, redundant_index_columns,
               dominant_index_name, dominant_index_columns
        FROM sys.schema_redundant_indexes
        ORDER BY table_schema, table_name, redundant_index_name
        """,
        limit=limit,
    )


@mcp.tool()
async def get_full_table_scans(by_table: bool = False, limit: RowLimit = 20) -> str:
    """Rank full-scan indicators by statement digest or table fetches without an index. These are independent summaries."""
    if by_table:
        return await _report(
            "Table fetches without an index",
            """SELECT object_schema, object_name, count_fetch,
                      sum_timer_fetch / 1e12 AS fetch_sec
               FROM performance_schema.table_io_waits_summary_by_index_usage
               WHERE index_name IS NULL AND count_fetch > 0
               ORDER BY count_fetch DESC""",
            limit=limit,
        )
    return await _report(
        "Statement scan indicators",
        """SELECT schema_name, digest_text, count_star, sum_select_scan,
                  sum_no_index_used, sum_no_good_index_used, sum_rows_examined
           FROM performance_schema.events_statements_summary_by_digest
           WHERE sum_select_scan > 0 OR sum_no_index_used > 0
           ORDER BY sum_select_scan DESC, sum_rows_examined DESC""",
        limit=limit,
    )


@mcp.tool()
async def get_statement_errors(limit: RowLimit = 20) -> str:
    """Rank statement digests with cumulative errors or warnings."""
    return await _report(
        "statement errors",
        """
        SELECT schema_name, digest_text, count_star, sum_errors, sum_warnings, last_seen
        FROM performance_schema.events_statements_summary_by_digest
        WHERE sum_errors > 0 OR sum_warnings > 0
        ORDER BY sum_errors DESC, sum_warnings DESC
        """,
        limit=limit,
    )


@mcp.tool()
async def get_partition_info(
    database_name: str | None = None, limit: RowLimit = 20
) -> str:
    """Show partition layout, estimated rows and bytes for partitioned tables across visible schemas or one schema."""
    return await _report(
        "Partitions",
        """SELECT table_schema, table_name, partition_name, subpartition_name,
                  partition_method, partition_expression, partition_description,
                  table_rows, data_length, index_length, data_free
           FROM information_schema.partitions
           WHERE partition_name IS NOT NULL AND (%s IS NULL OR table_schema = %s)
           ORDER BY table_schema, table_name, partition_ordinal_position,
                    subpartition_ordinal_position""",
        [database_name, database_name],
        limit,
    )


@mcp.tool()
async def get_stored_objects(
    database_name: str | None = None, include_body: bool = False, limit: RowLimit = 20
) -> str:
    """List routines, triggers and scheduled events. Optionally include visible SQL bodies, which can contain sensitive literals."""
    body = "definition" if include_body else "NULL"
    return await _report(
        "Stored objects",
        f"""SELECT object_schema, object_name, object_type, definer,
                   {body} AS sql_body
            FROM (
                SELECT routine_schema AS object_schema, routine_name AS object_name,
                       routine_type AS object_type, definer,
                       routine_definition AS definition
                FROM information_schema.routines
                UNION ALL
                SELECT trigger_schema, trigger_name, 'TRIGGER', definer, action_statement
                FROM information_schema.triggers
                UNION ALL
                SELECT event_schema, event_name, 'EVENT', definer, event_definition
                FROM information_schema.events
            ) objects
            WHERE (%s IS NULL OR object_schema = %s)
            ORDER BY object_schema, object_type, object_name""",
        [database_name, database_name],
        limit,
    )


@mcp.tool()
async def get_user_privileges(
    user: str | None = None,
    host: str | None = None,
    role: str | None = None,
    role_host: str | None = None,
) -> str:
    """Show direct grants and assigned roles for the current or specified account. Supply one granted role and its host to expand inherited privileges on MySQL 8+."""
    if (user is None) != (host is None) or (role is None) != (role_host is None):
        raise ValueError("Provide both account name and host for each user or role")
    sql = "SHOW GRANTS FOR CURRENT_USER"
    params = []
    if user is not None:
        sql = "SHOW GRANTS FOR %s@%s"
        params = [user, host]
    if role is not None:
        if await ensure_min_supported_version() < 8:
            return "Role expansion requires MySQL 8+"
        sql += " USING %s@%s"
        params.extend([role, role_host])
    return await _report("Account grants", sql, params)


@mcp.tool()
async def get_security_audit(limit: RowLimit = 20) -> str:
    """Review unlocked accounts with broad static global privileges, anonymous access, wildcard hosts or empty authentication data. External authentication may be valid. Does not expand roles."""
    return await _report(
        "security audit",
        """
        SELECT user, host, plugin, ssl_type, super_priv, grant_priv, file_priv,
               create_user_priv, authentication_string = '' AS empty_auth_data
        FROM mysql.user
        WHERE account_locked = 'N' AND
              (user = '' OR host = '%%' OR authentication_string = '' OR super_priv = 'Y'
               OR grant_priv = 'Y' OR file_priv = 'Y' OR create_user_priv = 'Y')
        ORDER BY user, host
        """,
        limit=limit,
    )


async def _event_report(
    title: str,
    consumer: str,
    sql: str,
    params: list,
    limit: int,
) -> str:
    """Check the consumer hierarchy before reporting a bounded event sample."""
    current = consumer.replace("_history_long", "_current")
    required = {"global_instrumentation", "thread_instrumentation", current, consumer}
    rows = await execute_query(
        "SELECT name, enabled FROM performance_schema.setup_consumers"
    )
    if not rows:
        return "Performance Schema consumers unavailable. Check performance_schema."
    enabled = {row["name"] for row in rows if row["enabled"] == "YES"}
    missing = sorted(required - enabled)
    if missing:
        return "Collection disabled or unavailable: " + ", ".join(missing)
    return await _report(title, sql, params, limit)


@mcp.tool()
async def get_statement_history(
    thread_id: int | None = None,
    database_name: str | None = None,
    include_sql: bool = False,
    limit: RowLimit = 20,
) -> str:
    """List completed SQL statements by end time from global history.

    Filter by Performance Schema thread ID or default schema. Use thread_id
    and event_id together to inspect stages. Raw SQL can expose literals.
    """
    raw = ", sql_text" if include_sql else ""
    return await _event_report(
        "Statement history",
        "events_statements_history_long",
        f"""SELECT thread_id, event_id, current_schema, event_name, digest_text,
                   timer_wait / 1e12 AS duration_sec, rows_examined, rows_sent,
                   rows_affected, errors, warnings, mysql_errno{raw}
            FROM performance_schema.events_statements_history_long
            WHERE event_name LIKE 'statement/sql/%%'
              AND (%s IS NULL OR thread_id = %s)
              AND (%s IS NULL OR current_schema = %s)
            ORDER BY timer_end DESC, thread_id, event_id DESC""",
        [thread_id, thread_id, database_name, database_name],
        limit,
    )


@mcp.tool()
async def get_transaction_history(
    thread_id: int | None = None, limit: RowLimit = 20
) -> str:
    """List recently completed transactions, optionally by Performance Schema thread ID."""
    return await _event_report(
        "Transaction history",
        "events_transactions_history_long",
        """SELECT thread_id, event_id, state, access_mode, isolation_level,
                  autocommit, timer_wait / 1e12 AS duration_sec
           FROM performance_schema.events_transactions_history_long
           WHERE %s IS NULL OR thread_id = %s
           ORDER BY timer_end DESC, thread_id, event_id DESC""",
        [thread_id, thread_id],
        limit,
    )


@mcp.tool()
async def get_wait_history(
    thread_id: int | None = None, limit: RowLimit = 20
) -> str:
    """List recently completed non-idle waits, optionally by Performance Schema thread ID."""
    return await _event_report(
        "Wait history",
        "events_waits_history_long",
        """SELECT thread_id, event_id, event_name, operation, object_schema,
                  object_name, index_name, nesting_event_id, nesting_event_type,
                  timer_wait / 1e12 AS wait_sec
           FROM performance_schema.events_waits_history_long
           WHERE event_name <> 'idle' AND (%s IS NULL OR thread_id = %s)
           ORDER BY timer_end DESC, thread_id, event_id DESC""",
        [thread_id, thread_id],
        limit,
    )


@mcp.tool()
async def get_statement_stages(
    thread_id: int | None = None,
    statement_event_id: int | None = None,
    limit: RowLimit = 20,
) -> str:
    """List recent completed statement stages, newest first.

    For one statement, supply its Performance Schema thread_id and event_id
    as statement_event_id. The stage history may already have rolled over.
    """
    if statement_event_id is not None and thread_id is None:
        raise ValueError("statement_event_id requires a Performance Schema thread_id")
    return await _event_report(
        "Statement stages",
        "events_stages_history_long",
        """SELECT thread_id, nesting_event_id AS statement_event_id, event_id,
                  event_name, timer_wait / 1e12 AS duration_sec,
                  work_completed, work_estimated
           FROM performance_schema.events_stages_history_long
           WHERE nesting_event_type = 'STATEMENT'
             AND (%s IS NULL OR thread_id = %s)
             AND (%s IS NULL OR nesting_event_id = %s)
           ORDER BY timer_end DESC, thread_id, event_id DESC""",
        [thread_id, thread_id, statement_event_id, statement_event_id],
        limit,
    )


@mcp.tool()
async def get_ddl_progress(limit: RowLimit = 20) -> str:
    """Show live InnoDB ALTER TABLE stages with estimated work progress.

    Only instrumented stages are visible. The estimate can change during
    execution. NULL means no usable estimate. No completion time is inferred.
    """
    return await _event_report(
        "InnoDB ALTER TABLE progress",
        "events_stages_current",
        """SELECT s.thread_id, t.processlist_id AS connection_id,
                  s.nesting_event_id AS statement_event_id, s.event_name,
                  s.work_completed, s.work_estimated,
                  ROUND(100.0 * s.work_completed / NULLIF(s.work_estimated, 0), 2)
                      AS estimated_pct
           FROM performance_schema.events_stages_current s
           LEFT JOIN performance_schema.threads t ON t.thread_id = s.thread_id
           WHERE s.end_event_id IS NULL
             AND s.event_name LIKE 'stage/innodb/alter table%%'
           ORDER BY s.thread_id""",
        [],
        limit,
    )


@mcp.tool()
async def get_monitoring_capabilities() -> str:
    """Inspect visible sources, logging, consumers and instrumentation by family.

    Counts of timed instruments include only enabled ones. Visibility alone
    does not establish privileges for all tools.
    """
    version = await ensure_min_supported_version()
    config = await _report(
        f"MySQL {version}, process list: {processlist_source(version)}",
        """SELECT @@performance_schema AS performance_schema, CURRENT_USER() AS account,
                  @@global.slow_query_log AS slow_query_log,
                  @@global.log_output AS log_output,
                  @@global.long_query_time AS long_query_time,
                  @@global.min_examined_row_limit AS min_examined_row_limit""",
    )
    consumers = await _report(
        "Consumers", "SELECT name, enabled FROM performance_schema.setup_consumers"
    )
    instruments = await _report(
        "Instrumentation",
        """SELECT CASE WHEN name LIKE 'wait/synch/%'
                       THEN SUBSTRING_INDEX(name, '/', 3)
                       WHEN name LIKE 'stage/%' OR name LIKE 'wait/%'
                       THEN SUBSTRING_INDEX(name, '/', 2)
                       ELSE SUBSTRING_INDEX(name, '/', 1) END AS family,
                  COUNT(*) AS total, SUM(enabled = 'YES') AS enabled_count,
                  SUM(enabled = 'YES' AND timed = 'YES') AS timed_count
           FROM performance_schema.setup_instruments GROUP BY family ORDER BY family""",
    )
    sources = await _report(
        "Visible sources",
        """SELECT table_schema, table_name FROM information_schema.tables
           WHERE table_schema IN ('sys', 'performance_schema', 'information_schema')
           AND table_name IN ('error_log', 'innodb_lock_waits', 'data_locks',
           'metadata_locks', 'schema_redundant_indexes', 'innodb_trx',
           'events_stages_current', 'events_stages_history_long',
           'events_statements_history_long', 'events_waits_history_long',
           'events_transactions_history_long',
           'replication_group_members', 'events_statements_summary_by_digest',
           'table_io_waits_summary_by_index_usage', 'processlist')""",
    )
    return "\n".join([config, consumers, instruments, sources])


@mcp.tool()
async def get_server_health() -> str:
    """Snapshot connection saturation, running threads, aborts, disk temp tables, row waits and buffer reads. Cumulative values need a baseline."""
    return await _report(
        "Server health snapshot",
        """SELECT @@global.max_connections AS connection_limit,
                  @@global.read_only AS read_only_mode,
                  @@performance_schema AS instrumentation,
                  ROUND(100 * MAX(IF(variable_name = 'Threads_connected',
                      variable_value, NULL)) / @@global.max_connections, 2)
                      AS connection_pct,
                  MAX(IF(variable_name = 'Threads_running', variable_value, NULL))
                      AS running_threads,
                  MAX(IF(variable_name = 'Uptime', variable_value, NULL)) AS uptime_sec,
                  MAX(IF(variable_name = 'Aborted_connects', variable_value, NULL))
                      AS aborted_connects,
                  MAX(IF(variable_name = 'Created_tmp_disk_tables', variable_value, NULL))
                      AS disk_temp_tables,
                  MAX(IF(variable_name = 'Innodb_row_lock_current_waits',
                         variable_value, NULL)) AS current_row_waits,
                  MAX(IF(variable_name = 'Innodb_buffer_pool_reads',
                         variable_value, NULL)) AS physical_buffer_reads
           FROM performance_schema.global_status""",
    )


@mcp.tool()
async def get_statement_cpu(limit: RowLimit = 20) -> str:
    """Rank cumulative CPU seconds by digest on MySQL 8.0.28+ when statement CPU collection is enabled."""
    if await ensure_min_supported_version() < MySQLVersion(8, 0, 28):
        return "Statement CPU requires MySQL 8.0.28+"
    consumer = await execute_single_query(
        "SELECT enabled FROM performance_schema.setup_consumers "
        "WHERE name = 'events_statements_cpu'"
    )
    if not consumer or consumer["enabled"] != "YES":
        return "Statement CPU not collected by events_statements_cpu"
    return await _report(
        "Statement CPU",
        """SELECT schema_name, digest_text, count_star, sum_cpu_time / 1e12 AS cpu_sec
           FROM performance_schema.events_statements_summary_by_digest
           ORDER BY sum_cpu_time DESC""",
        limit=limit,
    )


@mcp.tool()
async def get_configuration_advisor(
    category: Category = "all",
    interval_seconds: Annotated[int, Field(ge=1, le=60)] = 10,
) -> str:
    """Review global MySQL settings and interval evidence without changing settings.

    Args:
        category: all, connections (limits), memory (temporary tables), innodb
            (buffer pool and redo), cache (tables and threads), or durability
            (commit and binary log sync settings).
        interval_seconds: Wait 1–60 seconds between two global samples including
            monitoring traffic. Reject missing data, observed resets and changes
            of server or selected settings. Do not infer optimal sizes.
    """
    return await advise(category, interval_seconds)


@mcp.tool()
async def get_server_metrics(
    interval_seconds: Annotated[int, Field(ge=1, le=60)] = 1,
) -> str:
    """Measure global rates over 1–60 seconds, including monitoring traffic. TPS counts instrumented transactions only. Reject observed resets or server changes."""
    if not 1 <= interval_seconds <= 60:
        raise ValueError("interval_seconds must be between 1 and 60")
    sql = """
        SELECT @@server_uuid AS server_id, variable_name AS metric,
               variable_value AS value
        FROM performance_schema.global_status
        WHERE variable_name IN ('Questions', 'Connections', 'Threads_connected',
            'Innodb_rows_read', 'Innodb_rows_inserted', 'Innodb_rows_updated',
            'Innodb_rows_deleted', 'Uptime', 'Uptime_since_flush_status')
        UNION ALL
        SELECT @@server_uuid, 'transactions', count_star
        FROM performance_schema.events_transactions_summary_global_by_event_name
        WHERE event_name = 'transaction' AND EXISTS (
            SELECT 1 FROM performance_schema.setup_instruments
            WHERE name = 'transaction' AND enabled = 'YES'
        ) AND (SELECT COUNT(*) FROM performance_schema.setup_consumers
               WHERE name IN ('global_instrumentation', 'thread_instrumentation',
                              'events_transactions_current') AND enabled = 'YES') = 3
    """
    first = await execute_query(sql)
    start = time.monotonic()
    await asyncio.sleep(interval_seconds)
    last = await execute_query(sql)
    elapsed = time.monotonic() - start
    if not first or not last:
        return "No global status samples available"
    if first[0]["server_id"] != last[0]["server_id"]:
        return "Server changed during sampling"
    before = {r["metric"]: int(r["value"]) for r in first}
    after = {r["metric"]: int(r["value"]) for r in last}
    if before.keys() != after.keys() or "Questions" not in before:
        return "Incomplete or inconsistent counter samples"
    delta = {k: after[k] - before[k] for k in before}
    connected = delta.pop("Threads_connected", None)
    if any(value < 0 for value in delta.values()) or any(
        key not in delta or delta[key] < elapsed - 1.5
        for key in ("Uptime", "Uptime_since_flush_status")
    ):
        return "Counter reset, restart or incomplete uptime sample"
    rates = {
        k + "_per_sec": round(value / elapsed, 3)
        for k, value in delta.items() if not k.startswith("Uptime")
    }
    rates["QPS"] = rates.pop("Questions_per_sec")
    rates["TPS"] = rates.pop("transactions_per_sec", "not collected")
    rates["connected_change"] = connected
    return format_table_data([rates], f"Global rates over {elapsed:.3f} seconds")


@mcp.tool()
async def get_table_ddl(table_name: str, database_name: str | None = None) -> str:
    """Show CREATE TABLE or VIEW in the specified or connection default database.

    Definitions can include sensitive literals and definer account names.
    """
    if not table_name or len(table_name) > 64 or "\x00" in table_name:
        raise ValueError("Provide a table name of 1 to 64 characters without NUL")
    # SHOW CREATE TABLE takes an identifier, not a bindable value.
    identifier = table_name.replace("`", "``")
    rows = await execute_query(
        f"SHOW CREATE TABLE `{identifier}`", database=database_name
    )
    return format_table_data(rows, "Object definition")


@mcp.tool()
async def get_query_execution_plan(connection_id: int) -> str:
    """Explain a currently running, explainable statement by MySQL connection ID.

    Use the backend process list ID. The statement may finish before inspection.
    No SQL input is accepted. Plans may expose query details.
    """
    if type(connection_id) is not int or connection_id <= 0:
        raise ValueError("A positive MySQL connection ID is required")
    return await _report(
        "Live execution plan", "EXPLAIN FOR CONNECTION %s", [connection_id]
    )


@mcp.tool()
async def get_storage_growth(
    database_name: str | None = None, previous: dict | None = None
) -> str:
    """Sample estimated table and index bytes for one database, defaulting to the connection database.

    Pass the snapshot object from a prior call as previous to compare samples.
    Visibility and cached InnoDB statistics affect the estimate. No history is stored.
    """
    row = await execute_single_query(
        """SELECT @@server_uuid AS server_id, DATABASE() AS db,
                  UNIX_TIMESTAMP() AS sampled_at, COUNT(*) AS tables_seen,
                  COUNT(data_length + index_length) AS tables_measured,
                  SUM(data_length + index_length) AS estimated_bytes
           FROM information_schema.tables
           WHERE table_schema = DATABASE() AND table_type = 'BASE TABLE'""",
        database=database_name,
    )
    if not row or not row["tables_seen"] or row["tables_seen"] != row["tables_measured"]:
        return "No complete estimate for visible base tables"
    row["estimated_bytes"] = int(row["estimated_bytes"])
    result = {"snapshot": row}
    if previous is not None:
        if any(previous.get(k) != row[k] for k in ("server_id", "db")):
            raise ValueError("Snapshot must match the server and database")
        if any(
            type(previous.get(k)) is not int or previous[k] < 0
            for k in ("sampled_at", "estimated_bytes")
        ):
            raise ValueError("Invalid snapshot time or byte count")
        elapsed = row["sampled_at"] - previous["sampled_at"]
        if elapsed <= 0:
            raise ValueError("Snapshot must be older than the current sample")
        result["elapsed_seconds"] = elapsed
        result["estimated_change_bytes"] = (
            row["estimated_bytes"] - previous["estimated_bytes"]
        )
    return json.dumps(result)


def main(argv: Optional[List[str]] = None):
    """Entrypoint for MCP MySQL Operations server.

    Supports optional CLI arguments (e.g. --log-level DEBUG) while remaining
    backward-compatible with stdio launcher expectations.
    """
    global mcp
    
    parser = argparse.ArgumentParser(prog="mcp-mysql-ops", description="MCP MySQL Operations Server")
    parser.add_argument(
        "--log-level",
        dest="log_level",
        help="Logging level override (DEBUG, INFO, WARNING, ERROR, CRITICAL). Overrides MCP_LOG_LEVEL env if provided.",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
    )
    parser.add_argument(
        "--type",
        dest="transport_type",
        help="Transport type. Default: env FASTMCP_TYPE or stdio",
        choices=["stdio", "streamable-http"],
        default=None,
    )
    parser.add_argument(
        "--host",
        dest="host",
        help="Host address for streamable-http transport. Default: 127.0.0.1",
    )
    parser.add_argument(
        "--port",
        dest="port",
        type=int,
        help="Port number for streamable-http transport. Default: 8000",
    )
    auth_group = parser.add_mutually_exclusive_group()
    auth_group.add_argument(
        "--auth-enable",
        dest="auth_enable",
        action="store_true",
        default=None,
        help="Enable Bearer token authentication for streamable-http mode.",
    )
    auth_group.add_argument(
        "--auth-disable",
        dest="auth_enable",
        action="store_false",
        default=None,
        help="Disable Bearer token authentication for streamable-http mode.",
    )
    parser.add_argument(
        "--secret-key",
        dest="secret_key",
        help="Secret key for Bearer token authentication. Required when auth is enabled.",
    )
    # Allow future extension without breaking unknown args usage
    args = parser.parse_args(argv)

    # Determine log level: CLI arg > environment variable > default
    log_level = args.log_level or os.getenv("MCP_LOG_LEVEL", "INFO")
    
    # Set logging level
    logging.getLogger().setLevel(log_level)
    logger.setLevel(log_level)
    
    if args.log_level:
        logger.info("Log level set via CLI to %s", args.log_level)
    elif os.getenv("MCP_LOG_LEVEL"):
        logger.info("Log level set via environment variable to %s", log_level)
    else:
        logger.info("Using default log level: %s", log_level)

    # 우선순위: 실행옵션 > 환경변수 > 기본값
    # Transport type 결정
    transport_type = args.transport_type or os.getenv("FASTMCP_TYPE", "stdio")
    
    # Host 결정
    host = args.host or os.getenv("FASTMCP_HOST", "127.0.0.1")
    
    # Port 결정 (간결하게)
    port = args.port or int(os.getenv("FASTMCP_PORT", 8000))
    
    # Authentication 설정 결정
    if args.auth_enable is None:
        auth_enable = _parse_bool_env(os.getenv("REMOTE_AUTH_ENABLE", "false"))
    else:
        auth_enable = args.auth_enable
    secret_key = args.secret_key or os.getenv("REMOTE_SECRET_KEY", "")
    
    # Validation for streamable-http mode with authentication
    if transport_type == "streamable-http":
        if auth_enable:
            if not secret_key:
                logger.error("ERROR: Authentication is enabled but no secret key provided.")
                logger.error("Please set REMOTE_SECRET_KEY environment variable or use --secret-key argument.")
                return
            logger.info("Authentication enabled for streamable-http transport")
        else:
            logger.warning("WARNING: streamable-http mode without authentication enabled!")
            logger.warning("This server will accept requests without Bearer token verification.")
            logger.warning("Set REMOTE_AUTH_ENABLE=true and REMOTE_SECRET_KEY to enable authentication.")

    # Configure authentication provider before server startup.
    if auth_enable:
        mcp.auth = _build_static_token_auth(secret_key)
    else:
        mcp.auth = None

    # Transport 모드에 따른 실행
    if transport_type == "streamable-http":
        logger.info(f"Starting streamable-http server on {host}:{port}")
        # Stateless HTTP: no session IDs, so clients and proxies holding an old
        # session ID keep working after a server restart.
        mcp.run(
            transport="streamable-http", host=host, port=port, stateless_http=True
        )
    else:
        logger.info("Starting stdio transport for local usage")
        mcp.run(transport='stdio')


if __name__ == "__main__":
    main()