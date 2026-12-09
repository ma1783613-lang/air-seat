FROM python:3.11-slim

WORKDIR /app

# OCI 건강검진(Healthcheck) 및 네트워크 도구 설치
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN useradd --create-home --shell /bin/bash appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8300

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8300/health || exit 1

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8300"]
