"""
scripts/create_demo_db.py — Create trimmed demo databases from full production data.

Keeps top 50 symbols by volume, last 30 days of data.
Output: ~/pakfindata-demo/data/

Run: python scripts/create_demo_db.py
"""

import sqlite3
import shutil
import json
from pathlib import Path
from datetime import datetime, timedelta

FULL_PSX = Path("/mnt/e/psxdata/psx.sqlite")
FULL_TICK = Path("/mnt/e/psxdata/tick_bars.db")
FULL_DUCK = Path("/mnt/e/psxdata/pakfindata.duckdb")
JSONL_DIR = Path("/mnt/e/psxdata/tick_logs_cloud")
INTRADAY_DIR = Path("/mnt/e/psxdata/intraday")
DOWNLOADS_DIR = Path("/mnt/e/psxdata/downloads")
SBP_DIR = Path("/mnt/e/psxdata/sbp_easydata")

DEMO_DIR = Path.home() / "pakfindata-demo" / "data"
TOP_N = 50
DAYS = 30
TICK_DAYS = 3


def main():
    DEMO_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 40)
    print("  Creating Demo Data")
    print("=" * 40)

    # 1. Find top 50 symbols by volume
    print("\nFinding top 50 symbols...")
    con = sqlite3.connect(str(FULL_PSX))
    cutoff = (datetime.now() - timedelta(days=DAYS)).strftime("%Y-%m-%d")

    top_symbols = [row[0] for row in con.execute(f"""
        SELECT symbol FROM eod_ohlcv
        WHERE date >= '{cutoff}'
        GROUP BY symbol
        ORDER BY SUM(volume) DESC
        LIMIT {TOP_N}
    """).fetchall()]
    con.close()

    if not top_symbols:
        con = sqlite3.connect(str(FULL_PSX))
        top_symbols = [row[0] for row in con.execute(f"""
            SELECT symbol FROM daily_ohlcv
            WHERE date >= '{cutoff}'
            GROUP BY symbol
            ORDER BY SUM(volume) DESC
            LIMIT {TOP_N}
        """).fetchall()]
        con.close()

    placeholders = ",".join(f"'{s}'" for s in top_symbols)
    print(f"  Top {len(top_symbols)}: {', '.join(top_symbols[:10])}...")

    # 2. Trim psx.sqlite
    print("\nCreating demo psx.sqlite...")
    demo_psx = DEMO_DIR / "psx.sqlite"
    if demo_psx.exists():
        demo_psx.unlink()

    src = sqlite3.connect(str(FULL_PSX))
    dst = sqlite3.connect(str(demo_psx))

    tables = [row[0] for row in src.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()]

    for table in tables:
        schema = src.execute(
            f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'"
        ).fetchone()[0]

        try:
            dst.execute(schema)
        except Exception:
            continue

        cols = [row[1] for row in src.execute(f"PRAGMA table_info({table})").fetchall()]

        if "symbol" in cols:
            if "date" in cols:
                rows = src.execute(f"""
                    SELECT * FROM {table}
                    WHERE symbol IN ({placeholders}) AND date >= '{cutoff}'
                """).fetchall()
            else:
                rows = src.execute(f"""
                    SELECT * FROM {table}
                    WHERE symbol IN ({placeholders})
                """).fetchall()
        else:
            rows = src.execute(f"SELECT * FROM {table}").fetchall()

        if rows:
            dst.executemany(
                f"INSERT OR IGNORE INTO {table} VALUES ({','.join('?' * len(rows[0]))})",
                rows
            )
            print(f"  {table}: {len(rows)} rows")

    dst.commit()
    dst.close()
    src.close()
    # VACUUM outside transaction
    v = sqlite3.connect(str(demo_psx))
    v.execute("VACUUM")
    v.close()

    demo_size = demo_psx.stat().st_size / 1024 / 1024
    print(f"  -> demo psx.sqlite: {demo_size:.1f} MB")

    # 3. Trim tick_bars.db
    print("\nCreating demo tick_bars.db...")
    demo_tick = DEMO_DIR / "tick_bars.db"
    if demo_tick.exists():
        demo_tick.unlink()

    if FULL_TICK.exists():
        src = sqlite3.connect(str(FULL_TICK))
        dst = sqlite3.connect(str(demo_tick))

        tables = [row[0] for row in src.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()]

        for table in tables:
            schema = src.execute(
                f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'"
            ).fetchone()[0]

            try:
                dst.execute(schema)
            except Exception:
                continue

            cols = [row[1] for row in src.execute(f"PRAGMA table_info({table})").fetchall()]

            if "symbol" in cols:
                rows = src.execute(f"""
                    SELECT * FROM {table} WHERE symbol IN ({placeholders})
                    ORDER BY ROWID DESC LIMIT 100000
                """).fetchall()
            else:
                rows = src.execute(f"SELECT * FROM {table} LIMIT 100000").fetchall()

            if rows:
                dst.executemany(
                    f"INSERT OR IGNORE INTO {table} VALUES ({','.join('?' * len(rows[0]))})",
                    rows
                )
                print(f"  {table}: {len(rows)} rows")

        dst.commit()
        dst.close()
        src.close()
        v = sqlite3.connect(str(demo_tick))
        v.execute("VACUUM")
        v.close()

    # 4. Create demo DuckDB
    print("\nCreating demo DuckDB...")
    demo_duck = DEMO_DIR / "pakfindata.duckdb"
    if demo_duck.exists():
        demo_duck.unlink()

    try:
        import duckdb

        src_con = duckdb.connect(str(FULL_DUCK), read_only=True)
        dst_con = duckdb.connect(str(demo_duck))

        tables = src_con.execute("""
            SELECT table_name FROM information_schema.tables
            WHERE table_schema = 'main'
        """).fetchall()

        for (table,) in tables:
            schema = src_con.execute(f"DESCRIBE {table}").df()
            has_symbol = "symbol" in schema["column_name"].values
            has_date = "date" in schema["column_name"].values

            if has_symbol:
                where = f"WHERE symbol IN ({placeholders})"
                if has_date:
                    where += f" AND date >= '{cutoff}'"
                df = src_con.execute(f"SELECT * FROM {table} {where}").df()
            else:
                df = src_con.execute(f"SELECT * FROM {table} LIMIT 50000").df()

            if not df.empty:
                dst_con.execute(f"CREATE TABLE IF NOT EXISTS {table} AS SELECT * FROM df")
                print(f"  {table}: {len(df)} rows")

        dst_con.close()
        src_con.close()
    except ImportError:
        print("  DuckDB not available - skipping")

    # 5. Copy sample JSONL tick files
    print("\nCopying sample tick JSONL...")
    demo_jsonl = DEMO_DIR / "tick_logs_cloud"
    demo_jsonl.mkdir(parents=True, exist_ok=True)

    if JSONL_DIR.exists():
        jsonl_files = sorted(JSONL_DIR.glob("*.jsonl"), reverse=True)[:TICK_DAYS]
        for f in jsonl_files:
            out_path = demo_jsonl / f.name
            count = 0
            with open(f) as src_f, open(out_path, "w") as dst_f:
                for line in src_f:
                    try:
                        rec = json.loads(line.strip())
                        if rec.get("symbol") in top_symbols:
                            dst_f.write(line)
                            count += 1
                    except Exception:
                        continue
            size = out_path.stat().st_size / 1024 / 1024
            print(f"  {f.name}: {count} ticks ({size:.1f} MB)")

    # 6. Copy sample downloads
    print("\nCopying sample downloads...")
    demo_downloads = DEMO_DIR / "downloads"
    if DOWNLOADS_DIR.exists():
        daily_dirs = sorted(DOWNLOADS_DIR.glob("daily/*/"), reverse=True)[:3]
        for d in daily_dirs:
            dest = demo_downloads / "daily" / d.name
            if d.is_dir():
                shutil.copytree(d, dest, dirs_exist_ok=True)
                print(f"  daily/{d.name}/")

        ref_dir = DOWNLOADS_DIR / "reference"
        if ref_dir.exists():
            shutil.copytree(ref_dir, demo_downloads / "reference", dirs_exist_ok=True)
            print(f"  reference/")

    # 7. Copy sample SBP data
    print("\nCopying sample SBP data...")
    demo_sbp = DEMO_DIR / "sbp_easydata"
    if SBP_DIR.exists():
        catalog = SBP_DIR / "catalog.json"
        if catalog.exists():
            demo_sbp.mkdir(parents=True, exist_ok=True)
            shutil.copy2(catalog, demo_sbp / "catalog.json")

        series_dir = SBP_DIR / "series"
        if series_dir.exists():
            demo_series = demo_sbp / "series"
            demo_series.mkdir(parents=True, exist_ok=True)
            for f in sorted(series_dir.glob("*.json"))[:50]:
                shutil.copy2(f, demo_series / f.name)
            for f in sorted(series_dir.glob("*.csv"))[:50]:
                shutil.copy2(f, demo_series / f.name)
            print(f"  {len(list(demo_series.glob('*.json')))} series files")

    # 8. Summary
    total = sum(f.stat().st_size for f in DEMO_DIR.rglob("*") if f.is_file())
    print(f"\nDemo data created: {total / 1024 / 1024:.0f} MB total")
    print(f"   Location: {DEMO_DIR}")
    print(f"   Symbols: {len(top_symbols)}")
    print(f"   Top symbols: {', '.join(top_symbols[:10])}...")


if __name__ == "__main__":
    main()
