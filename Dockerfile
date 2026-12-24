# The dependencies of each image go in stages without any code of the project. If they came after the code, every change in
# it would install them again and leave another copy in the build cache, over 1 GB each time with the browser.

# Dependencies: what the application needs to run, shared by every stage.
FROM python:3.14-slim AS dependencies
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

# Test dependencies: adds the test and lint tools.
FROM dependencies AS test-dependencies
COPY requirements-test.txt .
RUN pip install --no-cache-dir -r requirements-test.txt

# Browser dependencies: adds Playwright and its Chromium (ADR-0021).
FROM test-dependencies AS browser-dependencies
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
COPY requirements-browser.txt .
# The Node that Playwright brings needs libatomic, which python:slim does not have.
RUN apt-get update && apt-get install --yes --no-install-recommends libatomic1 \
    && pip install --no-cache-dir -r requirements-browser.txt \
    && python -m playwright install --with-deps chromium \
    && rm -rf /var/lib/apt/lists/*

# Base: the application code, on its dependencies.
FROM dependencies AS base
COPY main.py .
COPY contractmaker/ contractmaker/
COPY config-sample/ config-sample/

# Test: the application, the tool configuration and the tests, on the test dependencies.
FROM test-dependencies AS test
COPY --from=base /app /app
COPY pyproject.toml start.sh components.sh docker-build.sh ./
COPY tests/ tests/
# The current contract template: a test compares the text of the contract with it, word for word.
COPY ["docs/flujo actual/plantillas/Contrato renderización arquitectónica.odt", "docs/flujo actual/plantillas/"]
# The state catalog is a development tool: only in this stage, never in production (ADR-0017).
COPY dev/ dev/

# Browser: what the test stage has, plus Playwright and its Chromium, for the real-browser tests (ADR-0021).
# Only tests-browser.sh builds it: production does not come from it, and tests.sh does not need it.
FROM browser-dependencies AS browser
COPY --from=test /app /app

# Production: the default target, used by start.sh. Last so that a plain `docker build` builds it.
FROM base AS production
EXPOSE 8080
CMD ["python", "main.py"]
