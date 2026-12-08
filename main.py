"""Entry point: builds the application and starts the NiceGUI server."""

from nicegui import ui

from contractmaker.app import setup

setup()

if __name__ in {"__main__", "__mp_main__"}:
    # Listens on every interface inside the container; start.sh publishes the port on 127.0.0.1 only.
    ui.run(host="0.0.0.0", port=8080, reload=False, show=False, title="ContractMaker", language="es")
