"""
scripts/gate_live_features.py — Disable live scraping/sync in demo mode.

Wraps sync buttons, scraper calls with demo mode checks.
"""

from pathlib import Path

SRC_DIR = Path.home() / "pakfindata-demo" / "src" / "pakfindata"

LIVE_FEATURES = [
    "sources/",
    "services/",
]


def gate_sources():
    """Add demo gate to all source/service files."""
    for pattern in LIVE_FEATURES:
        dir_path = SRC_DIR / pattern
        if not dir_path.exists():
            continue

        for py_file in dir_path.glob("*.py"):
            if "__pycache__" in str(py_file):
                continue

            content = py_file.read_text()

            if "if __name__" in content:
                content = content.replace(
                    'if __name__ == "__main__":',
                    '''if __name__ == "__main__":
    from pakfindata.config import DEMO_MODE
    if DEMO_MODE:
        print("Live features disabled in demo mode")
        import sys; sys.exit(0)'''
                )
                py_file.write_text(content)
                print(f"  Gated: {py_file.name}")


if __name__ == "__main__":
    gate_sources()
