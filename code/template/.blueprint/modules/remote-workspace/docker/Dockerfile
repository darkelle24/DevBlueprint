ARG BASE_IMAGE
FROM ${BASE_IMAGE}
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends git patch ripgrep \
    && rm -rf /var/lib/apt/lists/*
ARG WHEEL_SHA256
COPY devblueprint-*.whl requirements.txt /build/
RUN printf "%s  %s\n" "$WHEEL_SHA256" /build/devblueprint-*.whl | sha256sum -c - \
    && python -m venv /opt/blueprint-remote \
    && /opt/blueprint-remote/bin/python -m pip install --no-cache-dir \
       -r /build/requirements.txt /build/devblueprint-*.whl \
    && rm -rf /build \
    && groupadd --gid 20001 blueprint-remote \
    && useradd --uid 20001 --gid 20001 --create-home --shell /bin/sh blueprint-remote \
    && install -d -o 20001 -g 20001 /workspace /workspace/project
ENV PATH="/opt/blueprint-remote/bin:${PATH}" PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /workspace/project
USER 20001:20001
ENTRYPOINT ["/opt/blueprint-remote/bin/python", "-I", "-m", "devblueprint.remote_server"]
