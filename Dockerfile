# Base: runtime dependencies and application code, shared by every stage.
FROM python:3.14-slim AS base
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY contractmaker/ contractmaker/

# Test: adds the test and lint tools, the tool configuration and the tests.
FROM base AS test
COPY requirements-test.txt .
RUN pip install --no-cache-dir -r requirements-test.txt
COPY pyproject.toml .
COPY tests/ tests/
