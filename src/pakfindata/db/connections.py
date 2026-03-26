from pakfindata import config
"""
Database connection factory — routes queries to the right engine.

Usage in Streamlit pages:
    from pakfindata.db.connections import duck, sqlite_query, jsonl

    # Fast analytics (DuckDB)
    df = duck("SELECT * FROM eod_ohlcv WHERE symbol = ?", ["HUBC"])

    # Reference data (SQLite — unchanged)
    df = sqlite_query("SELECT * FROM companies WHERE sector = ?", ["Banking"])

    # Tick data from cloud (DuckDB reads JSONL directly)
    df = jsonl("2026-03-18", symbol="HUBC")
"""

import duckdb
import sqlite3
import pandas as pd
import streamlit as st
from pathlib import Path

DUCKDB_PATH = config.DUCKDB_PATH
SQLITE_PATH = config.SQLITE_PSX_PATH
TICK_DB_PATH = config.SQLITE_TICK_PATH
JSONL_CLOUD_DIR = config.JSONL_CLOUD_DIR
JSONL_LOCAL_DIR = config.JSONL_LOCAL_DIR


@st.cache_resource
def _duck_con():
    """Shared DuckDB read-only connection for Streamlit."""
    return duckdb.connect(str(DUCKDB_PATH), read_only=True)


def duck(query: str, params: list = None) -> pd.DataFrame:
    """Run analytics query on DuckDB. Falls back to empty DataFrame on error."""
    try:
        con = _duck_con()
        if params:
            return con.execute(query, params).df()
        return con.execute(query).df()
    except Exception:
        return pd.DataFrame()


def duck_fetchone(query: str, params: list = None):
    """Run a DuckDB query and return first row as tuple, or None."""
    try:
        con = _duck_con()
        if params:
            return con.execute(query, params).fetchone()
        return con.execute(query).fetchone()
    except Exception:
        return None


def sqlite_query(query: str, params: list = None, db: str = "psx") -> pd.DataFrame:
    """Run query on SQLite (reference data, configs)."""
    path = SQLITE_PATH if db == "psx" else TICK_DB_PATH
    con = sqlite3.connect(str(path), timeout=10)
    con.row_factory = sqlite3.Row
    df = pd.read_sql_query(query, con, params=params)
    con.close()
    return df


def jsonl(date_str: str, symbol: str = None,
          columns: str = "*", where_extra: str = "") -> pd.DataFrame:
    """Query cloud JSONL tick files directly via DuckDB."""
    # Try ticks_YYYY-MM-DD.jsonl naming first
    for prefix in ("ticks_", ""):
        for base_dir in (JSONL_CLOUD_DIR, JSONL_LOCAL_DIR):
            path = base_dir / f"{prefix}{date_str}.jsonl"
            if path.exists():
                break
        else:
            continue
        break
    else:
        return pd.DataFrame()

    where_parts = []
    if symbol:
        where_parts.append(f"symbol = '{symbol}'")
    if where_extra:
        where_parts.append(where_extra)
    where = "WHERE " + " AND ".join(where_parts) if where_parts else ""

    con = duckdb.connect()
    try:
        df = con.execute(f"""
            SELECT {columns}
            FROM read_json_auto('{path}',
                 format='newline_delimited',
                 maximum_object_size=10485760)
            {where}
            ORDER BY timestamp
        """).df()
    except Exception:
        df = pd.DataFrame()
    con.close()
    return df


def has_duckdb() -> bool:
    """Check if DuckDB file exists and is usable."""
    return DUCKDB_PATH.exists()


# ═══════════════════════════════════════════════════════
# WRITE HELPERS (DuckDB primary + SQLite backup)
# ═══════════════════════════════════════════════════════

def duck_write() -> duckdb.DuckDBPyConnection:
    """Get DuckDB connection for writes. One writer at a time — close promptly."""
    return duckdb.connect(str(DUCKDB_PATH))


def duck_insert(table: str, df: pd.DataFrame) -> int:
    """Insert a DataFrame into DuckDB table. Ignores primary key conflicts."""
    if df is None or df.empty:
        return 0
    con = duck_write()
    try:
        con.register("_temp_df", df)
        con.execute(f"INSERT OR IGNORE INTO {table} SELECT * FROM _temp_df")
        con.unregister("_temp_df")
        count = len(df)
        con.close()
        return count
    except Exception as e:
        con.close()
        raise e


def duck_insert_columns(table: str, df: pd.DataFrame, columns: list[str]) -> int:
    """Insert a DataFrame into specific columns of a DuckDB table."""
    if df is None or df.empty:
        return 0
    con = duck_write()
    try:
        con.register("_temp_df", df)
        col_list = ", ".join(f'"{c}"' for c in columns)
        con.execute(f"INSERT OR IGNORE INTO {table} ({col_list}) SELECT {col_list} FROM _temp_df")
        con.unregister("_temp_df")
        count = len(df)
        con.close()
        return count
    except Exception as e:
        con.close()
        raise e


def duck_execute(sql: str, params: list = None):
    """Execute a write SQL statement on DuckDB."""
    con = duck_write()
    try:
        if params:
            con.execute(sql, params)
        else:
            con.execute(sql)
        con.close()
    except Exception as e:
        con.close()
        raise e
