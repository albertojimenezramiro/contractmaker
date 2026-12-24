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
# The libraries that WeasyPrint needs to compose the PDF of a contract, and the fonts it is written with, the same on
# every computer (ADR-0023).
RUN apt-get update \
    && apt-get install --yes --no-install-recommends \
        libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0 fonts-liberation \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py .
COPY contractmaker/ contractmaker/
COPY config-sample/ config-sample/

# Test: adds the test and lint tools, the tool configuration and the tests.
FROM base AS test
COPY requirements-test.txt .
RUN pip install --no-cache-dir -r requirements-test.txt
COPY pyproject.toml start.sh components.sh docker-build.sh ./
COPY tests/ tests/
# The current contract template: a test compares the text of the contract with it, word for word.
COPY ["docs/flujo actual/plantillas/Contrato renderización arquitectónica.odt", "docs/flujo actual/plantillas/"]
# The state catalog is a development tool: only in this stage, never in production (ADR-0017).
COPY dev/ dev/

# Browser: the test stage plus Playwright and its Chromium, for the real-browser tests (ADR-0021).
# Only tests-browser.sh builds it: production does not come from it, and tests.sh does not need it.
FROM test AS browser
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
COPY requirements-browser.txt .
# The Node that Playwright brings needs libatomic, which python:slim does not have.
RUN apt-get update && apt-get install --yes --no-install-recommends libatomic1 \
    && pip install --no-cache-dir -r requirements-browser.txt \
    && python -m playwright install --with-deps chromium \
    && rm -rf /var/lib/apt/lists/*

# Production: the default target, used by start.sh. Last so that a plain `docker build` builds it.
FROM base AS production
EXPOSE 8080
CMD ["python", "main.py"]
