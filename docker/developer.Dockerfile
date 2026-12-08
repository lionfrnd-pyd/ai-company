FROM node:22-bookworm-slim
ARG OPENCODE_VERSION
RUN test -n "$OPENCODE_VERSION" && apt-get update && apt-get install -y --no-install-recommends git python3 ca-certificates && rm -rf /var/lib/apt/lists/* && npm install -g "@opencode/cli@${OPENCODE_VERSION}"
WORKDIR /workspace
