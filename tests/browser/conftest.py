"""Fixtures of the browser tests: the real application in its own process and a real Chromium."""

import os
import socket
import subprocess
import sys
import time
import urllib.request
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from playwright.sync_api import Browser, Page, sync_playwright

from contractmaker.domain.job import Job
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

# pytester runs a pytest in a subprocess to check the fixtures themselves (test_fixtures.py).
pytest_plugins = ["pytester"]

ROOT = Path(__file__).resolve().parents[2]
SERVE = Path(__file__).with_name("serve.py")
VIEWPORT = {"width": 1366, "height": 768}


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch()
        yield chromium
        chromium.close()


@pytest.fixture
def data_dir(tmp_path: Path) -> Path:
    directory = tmp_path / "data"
    directory.mkdir()
    return directory


@pytest.fixture
def output_dir(tmp_path: Path) -> Path:
    directory = tmp_path / "output"
    directory.mkdir()
    return directory


def _free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def _wait_until_it_answers(url: str, process: subprocess.Popen[bytes]) -> None:
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        assert process.poll() is None, "the application stopped while starting"
        try:
            with urllib.request.urlopen(url, timeout=1):
                return
        except OSError:
            time.sleep(0.1)
    raise TimeoutError(url)


@pytest.fixture
def start_server(data_dir: Path, output_dir: Path) -> Iterator[Callable[..., str]]:
    """Start serve.py with those arguments on a free port, in its own process, and return its address."""
    processes: list[subprocess.Popen[bytes]] = []

    def start(*args: str) -> str:
        port = _free_port()
        # Without PYTEST_CURRENT_TEST: NiceGUI would take the application for one of its own screen tests.
        env = {k: v for k, v in os.environ.items() if k != "PYTEST_CURRENT_TEST"}
        env |= {
            "CONTRACTMAKER_DATA_DIR": str(data_dir),
            "CONTRACTMAKER_OUTPUT_DIR": str(output_dir),
            "PYTHONPATH": str(ROOT),
        }
        process = subprocess.Popen([sys.executable, str(SERVE), str(port), *args], env=env, cwd=ROOT)
        processes.append(process)
        _wait_until_it_answers(f"http://localhost:{port}/", process)
        return f"http://localhost:{port}"

    yield start
    for process in processes:
        process.terminate()
        process.wait(10)


@pytest.fixture
def start_app(data_dir: Path, start_server: Callable[..., str]) -> Callable[..., str]:
    """Store the jobs, start the application and return its address."""

    def start(*jobs: Job) -> str:
        repository = SqliteJobRepository(data_dir)
        for job in jobs:
            repository.add(job)
        repository.close()
        return start_server()

    return start


@pytest.fixture
def new_page(browser: Browser) -> Iterator[Callable[..., Page]]:
    """A page in a window of 1366 x 768 and in the given browser language. At the end, it fails if the console had errors."""
    errors: list[str] = []
    contexts = []

    def make(locale: str = "es-ES") -> Page:
        context = browser.new_context(locale=locale, viewport=VIEWPORT)
        contexts.append(context)
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
        return page

    yield make
    for context in contexts:
        context.close()
    assert errors == [], "errors in the browser console"
