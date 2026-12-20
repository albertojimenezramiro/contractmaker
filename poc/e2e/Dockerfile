# PoC: the test image plus Playwright and its Chromium. The tests are mounted, not copied.
FROM contractmaker:test
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
# The Node that Playwright brings needs libatomic, which python:slim does not have.
RUN apt-get update && apt-get install --yes --no-install-recommends libatomic1 \
    && pip install --no-cache-dir playwright==1.66.1 \
    && python -m playwright install --with-deps chromium \
    && rm -rf /var/lib/apt/lists/*
