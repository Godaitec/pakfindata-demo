"""
scripts/add_demo_tooltips.py — Add guided tooltips to demo pages.
"""

import re
from pathlib import Path

SRC_DIR = Path.home() / "pakfindata-demo" / "src" / "pakfindata"

TOOLTIPS = {
    "ui/page_views/live_market.py": {
        "feature": "Live Market",
        "tip": "Real-time market data for PSX equities. In demo mode, showing last trading day's closing data.",
    },
    "ui/page_views/tick_analytics.py": {
        "feature": "Tick Analytics",
        "tip": "Quant-grade microstructure analysis from 5-second OHLCV bars. Demo includes 3 days of tick data for top 50 symbols.",
    },
    "ui/page_views/tick_replay.py": {
        "feature": "Tick Replay",
        "tip": "Play back any trading day tick-by-tick at variable speed. Uses TradingView Lightweight Charts at 60fps.",
    },
    "ui/page_views/microstructure.py": {
        "feature": "Microstructure Analytics",
        "tip": "Bid-ask spread analysis, VPIN toxicity, volume profiles, trade size distribution, and order flow imbalance.",
    },
    "ui/page_views/futures.py": {
        "feature": "Derivatives Analytics",
        "tip": "Futures open interest from PSX DFC XLS files, basis analysis, OI buildup/unwind matrix, and rollover tracking.",
    },
    "ui/page_views/signal_dashboard.py": {
        "feature": "Signal Dashboard",
        "tip": "Multi-factor signal scoring across symbols. Composite score combines momentum, volume, VPIN, VAR margins.",
    },
    "ui/page_views/sector_analysis.py": {
        "feature": "Sector Analysis",
        "tip": "Treemap visualization sized by KSE100 index weights. Toggle between volume-weighted and index-weight views.",
    },
    "ui/page_views/fund_explorer.py": {
        "feature": "Fund Explorer",
        "tip": "Mutual fund NAV tracking from MUFAP. Compare funds, see risk metrics, track performance.",
    },
    "ui/page_views/intraday.py": {
        "feature": "Intraday Analysis",
        "tip": "Intraday OHLCV from DPS timeseries API. Supports bar resampling (5s to 1h). KSE100 index overlay available.",
    },
}


def add_tooltips():
    for filepath, info in TOOLTIPS.items():
        full_path = SRC_DIR / filepath
        if not full_path.exists():
            print(f"  Not found: {filepath}")
            continue

        content = full_path.read_text()

        if "demo_tooltip" in content or "demo.demo_tooltip" in content:
            continue

        tooltip_code = f"""
    # Demo tooltip
    from pakfindata.demo import demo_tooltip, demo_badge, gate_live_feature
    demo_badge()
    demo_tooltip("{info['feature']}", "{info['tip']}")
"""

        match = re.search(r'(st\.(title|header|markdown)\(.+?\))', content)
        if match:
            insert_pos = match.end()
            content = content[:insert_pos] + "\n" + tooltip_code + content[insert_pos:]
            full_path.write_text(content)
            print(f"  Tooltip added: {filepath}")
        else:
            print(f"  No title found: {filepath}")


if __name__ == "__main__":
    add_tooltips()
