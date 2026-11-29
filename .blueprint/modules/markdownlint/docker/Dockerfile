FROM node:22.16.0-bookworm-slim@sha256:048ed02c5fd52e86fda6fbd2f6a76cf0d4492fd6c6fee9e2c463ed5108da0e34
RUN apt-get update && apt-get install -y --no-install-recommends python3 && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/markdownlint
COPY --chown=node:node package.json package-lock.json install.py smoke.md ./
RUN mkdir /opt/markdownlint/tool && chown node:node /opt/markdownlint/tool
USER node
RUN python3 install.py /opt/markdownlint /opt/markdownlint/tool 0.24.2
WORKDIR /workspace
ENTRYPOINT ["node", "/opt/markdownlint/tool/node_modules/markdownlint-cli2/markdownlint-cli2-bin.mjs"]
CMD ["/opt/markdownlint/smoke.md"]
