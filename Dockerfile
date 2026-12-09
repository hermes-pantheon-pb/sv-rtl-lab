FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive \
    OSS_CAD_SUITE_TAG=2026-12-09 \
    OSS_CAD_SUITE_DATE=20261209 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 python3-venv curl ca-certificates tar xz-utils make g++ \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install pinned YosysHQ oss-cad-suite into /app/.toolchain/oss-cad-suite
RUN mkdir -p /app/.toolchain \
    && curl -fL "https://github.com/YosysHQ/oss-cad-suite-build/releases/download/${OSS_CAD_SUITE_TAG}/oss-cad-suite-linux-x64-${OSS_CAD_SUITE_DATE}.tgz" \
       -o /tmp/oss-cad-suite.tgz \
    && tar -xzf /tmp/oss-cad-suite.tgz -C /app/.toolchain \
    && rm -f /tmp/oss-cad-suite.tgz \
    && python3 -m venv /app/.venv

ENV PATH="/app/.toolchain/oss-cad-suite/bin:/app/.venv/bin:${PATH}"

COPY . /app

EXPOSE 8095

CMD ["/app/.venv/bin/python", "/app/web_server.py", "--host", "0.0.0.0", "--port", "8095"]
