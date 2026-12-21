"""The fixtures of the browser layer, which no browser test would notice failing (ADR-0021)."""

from pathlib import Path

import pytest

CONFTEST = Path(__file__).with_name("conftest.py")
ROOT = Path(__file__).resolve().parents[2]


def test_a_console_error_ends_the_test_with_an_error_that_says_which_one(
    pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR-0021: a test whose page logs a console error passes its own checks but ends with an error at teardown."""
    pytester.makeconftest(CONFTEST.read_text(encoding="utf-8"))
    pytester.makepyfile(
        """
        def test_a_page_that_logs_an_error(new_page):
            page = new_page()
            page.set_content("<script>console.error('boom')</script>")
        """
    )
    # The conftest of the layer imports the application, which is not in the directory of the inner run.
    monkeypatch.setenv("PYTHONPATH", str(ROOT))

    result = pytester.runpytest_subprocess("-p", "no:cacheprovider")

    result.assert_outcomes(passed=1, errors=1)
    result.stdout.fnmatch_lines(["*errors in the browser console*", "*boom*"])
