"""Entry point: reads the configuration and the data, builds the application and starts the NiceGUI server."""

import logging
import os
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from nicegui import app, ui

from contractmaker.app import setup
from contractmaker.configuration.loader import Configuration, ConfigurationError, load_configuration
from contractmaker.contract_folder import ContractFolder
from contractmaker.contract_pdf import ContractPdfRenderer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.migrations import DatabaseUnavailableError
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

EXAMPLE_CONFIG_DIR = Path(__file__).resolve().parent / "config-sample"
CANNOT_START = "ContractMaker no puede arrancar."


def _load_configuration() -> Configuration:
    own_dir = os.environ.get("CONTRACTMAKER_CONFIG_DIR")
    try:
        configuration = load_configuration(Path(own_dir) if own_dir else None, EXAMPLE_CONFIG_DIR)
    except ConfigurationError as error:
        # sys.exit with a text writes it to stderr and ends with code 1.
        sys.exit("\n".join([f"{CANNOT_START} Revisa la configuración:", *(f"- {each}" for each in error.errors)]))
    for warning in configuration.warnings:
        print(f"AVISO: {warning}", file=sys.stderr)
    return configuration


def _open_repository(data_dir: str | None) -> SqliteJobRepository:
    """The database in the data directory or, in demo mode, in a temporary one that dies with the container."""
    directory = Path(data_dir) if data_dir else Path(tempfile.mkdtemp(prefix="contractmaker-demo-"))
    try:
        return SqliteJobRepository(directory)
    except DatabaseUnavailableError as error:
        sys.exit(f"{CANNOT_START} {error}")


def _contract_folder(output_dir: str | None) -> ContractFolder:
    """The output directory or, without one, a temporary one that dies with the container."""
    if output_dir:
        return ContractFolder(Path(output_dir))
    print(
        "AVISO: no hay directorio de salida (CONTRACTMAKER_OUTPUT_DIR): los PDF se guardan en un directorio temporal "
        "y no se conservan.",
        file=sys.stderr,
    )
    return ContractFolder(Path(tempfile.mkdtemp(prefix="contractmaker-output-")))


def build() -> None:
    """Build the application from the environment variables, before the server starts."""
    configuration = _load_configuration()
    data_dir = os.environ.get("CONTRACTMAKER_DATA_DIR")
    repository = _open_repository(data_dir)
    app.on_shutdown(repository.close)
    open_jobs = OpenJobs(
        repository,
        clock=lambda: datetime.now(UTC),
        compose_pdf=ContractPdfRenderer(configuration.designer).render,
        contract_store=_contract_folder(os.environ.get("CONTRACTMAKER_OUTPUT_DIR")),
        designer=configuration.designer,
    )
    setup(configuration, open_jobs, demo_mode=not data_dir)


logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
build()

if __name__ in {"__main__", "__mp_main__"}:
    # Listens on every interface inside the container; start.sh publishes the port on 127.0.0.1 only.
    ui.run(host="0.0.0.0", port=8080, reload=False, show=False, title="ContractMaker", language="es")
