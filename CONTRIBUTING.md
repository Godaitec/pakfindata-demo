# Contributing to pakfindata-demo

## Project Structure

```
pakfindata-demo/
├── Dockerfile              # Docker build
├── docker-compose.yml      # One-command run
├── requirements.txt        # Python deps
├── README.md               # User guide
├── CONTRIBUTING.md          # This file
├── .gitignore
├── scripts/
│   ├── create_demo_db.py   # Trims production DBs to demo size
│   ├── patch_paths.py      # Replaces hardcoded paths with config
│   ├── add_demo_tooltips.py
│   ├── gate_live_features.py
│   └── setup_data.sh       # One-command data setup
├── src/pakfindata/
│   ├── config.py            # Centralized path config (env vars)
│   ├── demo.py              # Demo mode helpers (badges, tooltips)
│   ├── ui/                  # Streamlit pages
│   ├── db/                  # Database connections (DuckDB + SQLite)
│   ├── engine/              # Analytics engines
│   └── sources/             # Data scrapers (disabled in demo)
└── data/                    # Demo data (not in Git — generate locally)
    ├── psx.sqlite
    ├── tick_bars.db
    ├── pakfindata.duckdb
    ├── tick_logs_cloud/
    └── ...
```

## Setup for Development

```bash
# Clone
git clone https://github.com/godaitec/pakfindata-demo.git
cd pakfindata-demo

# Generate demo data (requires production DBs)
bash scripts/setup_data.sh

# Run with Docker
docker compose up --build

# Or run locally
pip install -r requirements.txt
DEMO_MODE=1 PSX_DATA_ROOT=./data streamlit run src/pakfindata/ui/app.py
```

## Updating from Production

When the main pakfindata codebase changes:

```bash
# 1. Copy updated source
cp -r ~/pakfindata/src/pakfindata/* src/pakfindata/

# 2. Re-patch paths
python scripts/patch_paths.py

# 3. Re-add tooltips
python scripts/add_demo_tooltips.py

# 4. Re-gate live features
python scripts/gate_live_features.py

# 5. Rebuild
docker compose build
```

## LLM Integration

AI commentary supports OpenAI or Anthropic. Set in docker-compose.yml:

```yaml
environment:
  - LLM_PROVIDER=openai
  - LLM_API_KEY=sk-your-key
  - LLM_MODEL=gpt-4o-mini
```

Without an API key, AI features show placeholder text — all other features work.

## Data Notes

- Demo data is trimmed to top 50 symbols by volume
- 30 days of daily history
- 3 days of tick-level JSONL
- All live scraping/sync disabled
- Read-only mode — no writes to DBs
