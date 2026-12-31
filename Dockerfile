FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive \
    WASMER_DIR=/root/.wasmer \
    PATH="/root/.wasmer/bin:${PATH}" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
      bash \
      ca-certificates \
      curl \
    && curl -fsSL https://get.wasmer.io | sh -s -- v7.6.0 \
    && wasmer --version \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY relay/ /app/relay/
COPY web/ /app/web/

EXPOSE 8764

CMD ["python3", "web/tools/serve.py", "8764"]
