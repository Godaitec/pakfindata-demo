#!/bin/bash
# ═══════════════════════════════════════
# pakfindata-demo — Data Setup
# ═══════════════════════════════════════
#
# Run this ONCE after cloning to generate demo data
# from the production pakfindata databases.
#
# Prerequisites:
#   - Production DBs at /mnt/e/psxdata/ (or set PSX_PROD_DATA env var)
#   - Python 3.11+ with duckdb, pandas, openpyxl
#
# Usage:
#   bash scripts/setup_data.sh
# ═══════════════════════════════════════

set -e

PROD_DATA="${PSX_PROD_DATA:-/mnt/e/psxdata}"
DEMO_DIR="$(cd "$(dirname "$0")/.." && pwd)/data"

echo "═══════════════════════════════════════"
echo "  pakfindata-demo — Data Setup"
echo "═══════════════════════════════════════"
echo "  Production data: $PROD_DATA"
echo "  Demo output:     $DEMO_DIR"
echo ""

if [ ! -f "$PROD_DATA/psx.sqlite" ]; then
    echo "❌ Production data not found at $PROD_DATA"
    echo "   Set PSX_PROD_DATA env var to your psxdata path"
    exit 1
fi

echo "📦 Creating trimmed demo databases..."
python scripts/create_demo_db.py

echo ""
echo "✅ Demo data ready!"
echo "   Run: docker compose up --build"
echo "   Open: http://localhost:8501"
