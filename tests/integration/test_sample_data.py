"""Only example data of the designer goes into the repository: emails, IBANs and the signature (ADR-0009)."""

import hashlib
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCANNED = [ROOT / "main.py", ROOT / "contractmaker", ROOT / "config-sample", ROOT / "tests"]
TEXT_SUFFIXES = {".py", ".toml"}

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
EXAMPLE_EMAIL_DOMAINS = ("example.com", "example.org", "example.net")
# The studio's public address, already published (see CLAUDE.md).
ALLOWED_EMAILS = {"3dmagister@gmail.com"}
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?: ?[0-9A-Z]{4}){3,7}(?: ?[0-9A-Z]{1,3})?\b")
# Checksum of the fictitious signature in config-sample/. Changing the example signature means changing this on purpose.
EXAMPLE_SIGNATURE_SHA256 = "a763e69451e5787e39c1a744517d9ebb787934536a84450b3c554c08da29e7b3"


def _is_example_email(email: str) -> bool:
    domain = email.rpartition("@")[2].lower()
    return email.lower() in ALLOWED_EMAILS or domain in EXAMPLE_EMAIL_DOMAINS


def _is_example_iban(iban: str) -> bool:
    return set(iban.replace(" ", "")[2:]) == {"0"}


def _suspicious(text: str) -> list[str]:
    emails = [email for email in EMAIL.findall(text) if not _is_example_email(email)]
    ibans = [match.group() for match in IBAN.finditer(text) if not _is_example_iban(match.group())]
    return emails + ibans


def _text_files() -> list[Path]:
    files: list[Path] = []
    for entry in SCANNED:
        candidates = [entry] if entry.is_file() else sorted(entry.rglob("*"))
        files.extend(path for path in candidates if path.is_file() and path.suffix in TEXT_SUFFIXES)
    # This file holds made-up real-looking data on purpose, to test the checks themselves.
    return [path for path in files if path != Path(__file__).resolve()]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ('email = "alex.ejemplo@example.com"', []),
        ("berta@example.org", []),
        ("3dmagister@gmail.com", []),
        ('email = "someone@gmail.com"', ["someone@gmail.com"]),
        ("someone@example.com.evil.es", ["someone@example.com.evil.es"]),
        ('iban = "ES00 0000 0000 0000 0000 0000"', []),
        ('iban = "ES12 3456 7890 1234 5678 9012"', ["ES12 3456 7890 1234 5678 9012"]),
        ("ES1234567890123456789012", ["ES1234567890123456789012"]),
        ("RF-15 and ADR-0016", []),
    ],
)
def test_only_example_emails_and_ibans_are_accepted(text: str, expected: list[str]) -> None:
    """ADR-0009: an email outside the example domains, or an IBAN that is not all zeros, is suspicious."""
    assert _suspicious(text) == expected


def test_code_tests_and_sample_configuration_hold_only_example_data() -> None:
    """ADR-0009: no code, test or sample configuration file holds a real email or IBAN of the designer."""
    files = _text_files()
    found = [f"{path.relative_to(ROOT)}: {value}" for path in files for value in _suspicious(path.read_text("utf-8"))]
    assert files
    assert not found, "\n".join(found)


def test_sample_signature_is_the_fictitious_one() -> None:
    """ADR-0009: config-sample/firma.png is still the fictitious signature, not a real one."""
    digest = hashlib.sha256((ROOT / "config-sample" / "firma.png").read_bytes()).hexdigest()
    assert digest == EXAMPLE_SIGNATURE_SHA256
