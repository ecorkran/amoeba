# The hub's image: one release of Amoeba from PyPI. It copies nothing from this
# machine, so the build needs no checkout. compose.yaml gives the version.
FROM python:3.13-slim

ARG AMOEBA_VERSION
RUN pip install amoeba-ai==${AMOEBA_VERSION} --no-cache-dir

# compose.yaml chooses the user, which is not known here: the home and the three mount
# points are writable by any user.
RUN mkdir -p /home/amoeba/.config/amoeba /home/amoeba/.local/state/amoeba /backups \
    && chmod -R 0777 /home/amoeba /backups

# Stderr lines (the serving line, a start-up failure) show up in the log at once.
ENV PYTHONUNBUFFERED=1

# Exec form, so `amoeba hub serve` is PID 1 and gets the SIGTERM `docker stop` sends.
ENTRYPOINT ["amoeba", "hub", "serve"]
