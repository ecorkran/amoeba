# The hub's image: one release of Amoeba from PyPI. It copies nothing from this
# machine, so the build needs no checkout. compose.yaml gives the version.
FROM python:3.13-slim

ARG AMOEBA_VERSION
RUN pip install amoeba-ai==${AMOEBA_VERSION} --no-cache-dir

# compose.yaml chooses the user, and mounts a directory of that user's at each of the
# three places the hub writes. Without it the image runs as 1000, never as root.
RUN mkdir -p /home/amoeba/.config/amoeba /home/amoeba/.local/state/amoeba /backups \
    && chown -R 1000:1000 /home/amoeba /backups
USER 1000:1000

# Stderr lines (the serving line, a start-up failure) show up in the log at once.
ENV PYTHONUNBUFFERED=1

# Exec form, so `amoeba hub serve` is PID 1 and gets the SIGTERM `docker stop` sends.
ENTRYPOINT ["amoeba", "hub", "serve"]
