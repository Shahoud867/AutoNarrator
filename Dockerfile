FROM python:3.11-slim AS base

# espeak-ng is pyttsx3's Linux TTS backend; without it, narration silently
# has no audio backend to render to. libsndfile1 supports pydub/audio I/O.
RUN apt-get update \
    && apt-get install -y --no-install-recommends espeak-ng libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY autonarrator/ ./autonarrator/
COPY app.py sample_data.csv ./

RUN useradd --create-home appuser \
    && mkdir -p /app/output /app/plots \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')" || exit 1

ENTRYPOINT ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
