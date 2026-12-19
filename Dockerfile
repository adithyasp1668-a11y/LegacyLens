FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends gnucobol3 gcc libc6-dev && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --chown=10001:10001 . .
ENV HOST=0.0.0.0 PYTHONDONTWRITEBYTECODE=1
USER 10001
RUN python -m unittest
EXPOSE 8765
CMD ["python","server.py"]
