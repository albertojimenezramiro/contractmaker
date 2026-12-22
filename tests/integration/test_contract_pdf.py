"""The contract in PDF: its text, its layout and what the image needs to make it."""

import os
import subprocess
import sys

# The user of the computer is not one of the image (ADR-0015).
ARBITRARY_ID = 54321

# Uncompressed, so that the names of the embedded fonts can be read in the file.
MINIMAL_PDF = """
import sys
from weasyprint import HTML

serif, sans = "font-family: 'Liberation Serif'", "font-family: 'Liberation Sans'"
html = f'<h1 style="{sans}">Condiciones</h1><p style="{serif}">Contrato</p>'
sys.stdout.buffer.write(HTML(string=html).write_pdf(uncompressed_pdf=True))
"""


def test_an_arbitrary_user_composes_a_pdf_with_the_liberation_fonts() -> None:
    """ADR-0023: the image has the libraries and the fonts of the contract, for the user of any computer."""
    as_root = os.getuid() == 0
    result = subprocess.run(
        [sys.executable, "-c", MINIMAL_PDF],
        user=ARBITRARY_ID if as_root else None,
        group=ARBITRARY_ID if as_root else None,
        extra_groups=[] if as_root else None,
        env={"HOME": "/tmp"},
        capture_output=True,
        timeout=60,
        check=False,
    )

    assert result.returncode == 0, result.stderr.decode()
    assert result.stdout.startswith(b"%PDF-")
    assert b"Liberation-Serif" in result.stdout
    assert b"Liberation-Sans" in result.stdout
