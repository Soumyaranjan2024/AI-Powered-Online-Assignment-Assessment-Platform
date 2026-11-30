# Sandbox base image for isolated student-code execution.
# One short-lived container is started per submission by the execution worker.
# Network is disabled and resources are limited at run time (docker run flags).
FROM python:3.13-slim

# Keep the image minimal and non-root.
RUN apt-get update \
    && apt-get install -y --no-install-recommends nodejs ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Unprivileged user used to run untrusted code.
RUN useradd --create-home --shell /usr/sbin/nologin runner
USER runner
WORKDIR /home/runner/work

CMD ["sh", "-c", "echo 'sandbox image - no default entrypoint'"]
