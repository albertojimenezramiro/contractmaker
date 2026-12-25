"""Starts the application, or the module given as second argument, with its own `ui.run`, moved to this host and to the
port given as first argument, so what it passes there (the language, for one) is what the tests see."""

import runpy
import sys

from nicegui import ui

run = ui.run


def run_for_tests(**options: object) -> None:
    run(**options | {"host": "127.0.0.1", "port": int(sys.argv[1])})


ui.run = run_for_tests
runpy.run_module(sys.argv[2] if len(sys.argv) > 2 else "main", run_name="__main__")
