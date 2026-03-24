# pakfindata Demo

Bloomberg Terminal-style analytics for Pakistan Stock Exchange (PSX).

## Quick Start

```bash
docker compose up --build
```

Open: http://localhost:8502

## Features

| Page | Description |
|------|-------------|
| Live Market | Real-time market data with circuit breaker limits |
| Tick Analytics | 5-second OHLCV bars, microstructure metrics |
| Tick Replay | 60fps client-side tick playback (TradingView charts) |
| Microstructure | Bid-ask spreads, VPIN, volume profiles, order flow |
| Derivatives | Futures OI, basis analysis, rollover tracker |
| Signal Dashboard | Multi-factor composite scoring, batch scanner |
| Sector Analysis | KSE100-weighted treemap |
| Fund Explorer | Mutual fund NAV tracking (MUFAP) |
| Intraday | DPS intraday bars with resampling |

## Demo Data

- Top 50 PSX symbols by volume
- 30 days of daily OHLCV
- 3 days of tick-level JSONL data
- Sample SBP EasyData (KIBOR, exchange rates, CPI)
- Sample PSX downloads (OI, circuit limits, index weights)

## AI Commentary (Optional)

Edit `docker-compose.yml`:

```yaml
environment:
  - LLM_PROVIDER=openai          # or "anthropic"
  - LLM_API_KEY=sk-your-key-here
  - LLM_MODEL=gpt-4o-mini        # or "claude-sonnet-4-20250514"
```

## Built by Godaitec (godai.tech)
