# Base: runtime dependencies and application code, shared by every stage.
FROM python:3.14-slim AS base
# Spain's time on every computer: contract dates and numbers use it (ADR-0015).
ENV TZ=Europe/Madrid
# start.sh runs the container as the computer's user, who cannot write in the image:
# anything Python or NiceGUI writes goes to /tmp or to the mounted directories (ADR-0015).
ENV HOME=/tmp \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py .
COPY contractmaker/ contractmaker/
COPY config-sample/ config-sample/

# Test: adds the test and lint tools, the tool configuration and the tests.
FROM base AS test
COPY requirements-test.txt .
RUN pip install --no-cache-dir -r requirements-test.txt
COPY pyproject.toml start.sh components.sh ./
COPY tests/ tests/
# The state catalog is a development tool: only in this stage, never in production (ADR-0017).
COPY dev/ dev/

# Production: the default target, used by start.sh. Last so that a plain `docker build` builds it.
FROM base AS production
EXPOSE 8080
CMD ["python", "main.py"]
