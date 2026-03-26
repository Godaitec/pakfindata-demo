FROM python:3.11-slim

WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app code
COPY src/ ./src/
COPY .streamlit/ ./.streamlit/

# Copy demo data
# COPY data/ ./data/

# Streamlit config
RUN mkdir -p ~/.streamlit && \
    printf '[server]\nheadless = true\nport = 8501\n\n[theme]\nprimaryColor = "#C8A96E"\nbackgroundColor = "#0B0E11"\nsecondaryBackgroundColor = "#141821"\ntextColor = "#E0E0E0"\nfont = "monospace"\n' > ~/.streamlit/config.toml

# Environment
ENV DEMO_MODE=1
ENV PSX_DATA_ROOT=/app/data
ENV PYTHONPATH=/app/src
ENV STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

EXPOSE 8501

ENTRYPOINT ["streamlit", "run", "src/pakfindata/ui/app.py", \
            "--server.address=0.0.0.0", \
            "--server.port=8501", \
            "--browser.gatherUsageStats=false"]
