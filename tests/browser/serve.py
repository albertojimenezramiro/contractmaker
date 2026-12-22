"""Starts the real application, or the module given as second argument, on the port given as first argument."""

import importlib
import sys

from nicegui import ui

# The application, and the state catalog, are built on import.
importlib.import_module(sys.argv[2] if len(sys.argv) > 2 else "main")

ui.run(host="127.0.0.1", port=int(sys.argv[1]), reload=False, show=False, title="ContractMaker", language="es")
