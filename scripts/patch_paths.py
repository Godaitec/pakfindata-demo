"""
scripts/patch_paths.py — Replace hardcoded paths with config imports.

Scans all .py files in src/ and replaces /mnt/e/psxdata paths
with references to pakfindata.config constants.
"""

import re
from pathlib import Path

SRC_DIR = Path.home() / "pakfindata-demo" / "src" / "pakfindata"

# String literal replacements
REPLACEMENTS = {
    '"/mnt/e/psxdata/psx.sqlite"': 'str(config.SQLITE_PSX_PATH)',
    "'/mnt/e/psxdata/psx.sqlite'": 'str(config.SQLITE_PSX_PATH)',
    '"/mnt/e/psxdata/tick_bars.db"': 'str(config.SQLITE_TICK_PATH)',
    "'/mnt/e/psxdata/tick_bars.db'": 'str(config.SQLITE_TICK_PATH)',
    '"/mnt/e/psxdata/pakfindata.duckdb"': 'str(config.DUCKDB_PATH)',
    "'/mnt/e/psxdata/pakfindata.duckdb'": 'str(config.DUCKDB_PATH)',
    '"/mnt/e/psxdata/tick_logs_cloud"': 'str(config.JSONL_CLOUD_DIR)',
    "'/mnt/e/psxdata/tick_logs_cloud'": 'str(config.JSONL_CLOUD_DIR)',
    '"/mnt/e/psxdata/tick_logs"': 'str(config.JSONL_LOCAL_DIR)',
    "'/mnt/e/psxdata/tick_logs'": 'str(config.JSONL_LOCAL_DIR)',
    '"/mnt/e/psxdata/intraday"': 'str(config.INTRADAY_DIR)',
    "'/mnt/e/psxdata/intraday'": 'str(config.INTRADAY_DIR)',
    '"/mnt/e/psxdata/downloads"': 'str(config.DOWNLOADS_DIR)',
    "'/mnt/e/psxdata/downloads'": 'str(config.DOWNLOADS_DIR)',
    '"/mnt/e/psxdata/sbp_easydata"': 'str(config.SBP_DIR)',
    "'/mnt/e/psxdata/sbp_easydata'": 'str(config.SBP_DIR)',
    '"/mnt/e/psxdata"': 'str(config.DATA_ROOT)',
    "'/mnt/e/psxdata'": 'str(config.DATA_ROOT)',
}

# Path() construct replacements
PATH_REPLACEMENTS = {
    'Path("/mnt/e/psxdata/psx.sqlite")': 'config.SQLITE_PSX_PATH',
    "Path('/mnt/e/psxdata/psx.sqlite')": 'config.SQLITE_PSX_PATH',
    'Path("/mnt/e/psxdata/tick_bars.db")': 'config.SQLITE_TICK_PATH',
    "Path('/mnt/e/psxdata/tick_bars.db')": 'config.SQLITE_TICK_PATH',
    'Path("/mnt/e/psxdata/pakfindata.duckdb")': 'config.DUCKDB_PATH',
    "Path('/mnt/e/psxdata/pakfindata.duckdb')": 'config.DUCKDB_PATH',
    'Path("/mnt/e/psxdata/tick_logs_cloud")': 'config.JSONL_CLOUD_DIR',
    'Path("/mnt/e/psxdata/tick_logs")': 'config.JSONL_LOCAL_DIR',
    'Path("/mnt/e/psxdata/intraday")': 'config.INTRADAY_DIR',
    'Path("/mnt/e/psxdata/intradaytemp")': 'config.INTRADAY_DIR',
    'Path("/mnt/e/psxdata/downloads")': 'config.DOWNLOADS_DIR',
    'Path("/mnt/e/psxdata/sbp_easydata")': 'config.SBP_DIR',
    'Path("/mnt/e/psxdata")': 'config.DATA_ROOT',
}


def patch_file(filepath: Path):
    """Patch hardcoded paths in a single file."""
    content = filepath.read_text()
    original = content

    # Apply replacements (longer keys first to avoid partial matches)
    all_replacements = {**REPLACEMENTS, **PATH_REPLACEMENTS}
    for old in sorted(all_replacements, key=len, reverse=True):
        new = all_replacements[old]
        if old in content:
            content = content.replace(old, new)

    # Handle f-string patterns
    content = re.sub(
        r'f"/mnt/e/psxdata/tick_logs_cloud/\{',
        'f"{config.JSONL_CLOUD_DIR}/',
        content
    )
    content = re.sub(
        r'f"/mnt/e/psxdata/tick_logs/\{',
        'f"{config.JSONL_LOCAL_DIR}/',
        content
    )
    content = re.sub(
        r'f"/mnt/e/psxdata/downloads/\{',
        'f"{config.DOWNLOADS_DIR}/',
        content
    )
    content = re.sub(
        r'f"/mnt/e/psxdata/intraday/\{',
        'f"{config.INTRADAY_DIR}/',
        content
    )
    content = re.sub(
        r'f"/mnt/e/psxdata/\{',
        'f"{config.DATA_ROOT}/',
        content
    )
    # Catch remaining /mnt/e/psxdata references in strings
    content = re.sub(
        r'"/mnt/e/psxdata/([^"]*)"',
        lambda m: f'str(config.DATA_ROOT / "{m.group(1)}")',
        content
    )
    content = re.sub(
        r"'/mnt/e/psxdata/([^']*)'",
        lambda m: f"str(config.DATA_ROOT / '{m.group(1)}')",
        content
    )

    if content != original:
        # Add config import if not already present
        if "from pakfindata import config" not in content and "from pakfindata.config import" not in content:
            if "from pakfindata" in content or "import pakfindata" in content:
                content = re.sub(
                    r'(from pakfindata\.\w+ import .+?\n)',
                    r'\1from pakfindata import config\n',
                    content,
                    count=1
                )
            elif "import " in content:
                lines = content.split("\n")
                insert_idx = 0
                for i, line in enumerate(lines):
                    if line.startswith("import ") or line.startswith("from "):
                        insert_idx = i + 1
                lines.insert(insert_idx, "from pakfindata import config")
                content = "\n".join(lines)
            else:
                content = "from pakfindata import config\n" + content

        filepath.write_text(content)
        return True
    return False


def main():
    patched = 0
    for py_file in SRC_DIR.rglob("*.py"):
        if "__pycache__" in str(py_file):
            continue
        if patch_file(py_file):
            patched += 1
            print(f"  Patched: {py_file.relative_to(SRC_DIR)}")

    print(f"\n  Patched {patched} files")


if __name__ == "__main__":
    main()
