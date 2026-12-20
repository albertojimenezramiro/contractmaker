"""Starts the real application on the port given as argument, for the browser tests of the PoC."""

import sys

from nicegui import ui

import main  # noqa: F401  Builds the application from the environment variables on import.

ui.run(host="127.0.0.1", port=int(sys.argv[1]), reload=False, show=False, title="ContractMaker", language="es")
