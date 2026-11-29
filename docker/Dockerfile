FROM python:3.12.16-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS base
RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

FROM base AS package
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /build
COPY pyproject.toml README.md copier.yml distribution.yml ./
COPY code/src ./code/src
COPY code/template ./code/template
RUN python -m venv /opt/devblueprint \
    && /opt/devblueprint/bin/python -m pip install --no-cache-dir .

FROM base AS runtime
RUN useradd --create-home --shell /bin/bash blueprint
COPY --from=package /opt/devblueprint /opt/devblueprint
ENV PATH="/opt/devblueprint/bin:${PATH}" PYTHONUTF8=1
USER blueprint
WORKDIR /workspace
ENTRYPOINT ["blueprint"]
CMD ["--version"]
