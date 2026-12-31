FROM python:3.12-slim

ARG RUNTIMES_RELEASE=https://github.com/ghuntley/blood-ouroboros/releases/download/v0.9-9502-runtimes
ARG GUESTS_SHA256=67b96de42f12c37a6f91396f53ecdd02853a6281e9c8aa70d95940288bd6da70
ARG TOOLS_SHA256=dea87399ef91703ddaab316faa4730f440bd9735c4b055984d455bac72546c63

ENV DEBIAN_FRONTEND=noninteractive \
    WASMER_DIR=/root/.wasmer \
    PATH="/root/.wasmer/bin:${PATH}" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
      bash \
      ca-certificates \
      curl \
      zstd \
    && curl -fsSL https://get.wasmer.io | sh -s -- v7.6.0 \
    && wasmer --version \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY relay/ /app/relay/
COPY web/ /app/web/

# Download, verify SHA-256, and unpack all 1,277 Wasm guest runtimes + interpreter tools
RUN curl -fsSL "${RUNTIMES_RELEASE}/guests.tar.zst" -o /tmp/guests.tar.zst \
    && curl -fsSL "${RUNTIMES_RELEASE}/tools.tar.zst" -o /tmp/tools.tar.zst \
    && echo "${GUESTS_SHA256}  /tmp/guests.tar.zst" | sha256sum -c - \
    && echo "${TOOLS_SHA256}  /tmp/tools.tar.zst" | sha256sum -c - \
    && zstd -dc /tmp/guests.tar.zst | tar -C /app/relay -xf - \
    && zstd -dc /tmp/tools.tar.zst | tar -C /app/relay -xf - \
    && rm -f /tmp/guests.tar.zst /tmp/tools.tar.zst \
    && ls /app/relay/guests/*.wasm | wc -l

EXPOSE 8764

CMD ["python3", "web/tools/serve.py", "8764"]
