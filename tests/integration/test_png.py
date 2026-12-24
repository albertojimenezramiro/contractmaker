"""The check of the PNG of the signature, made on the whole file (RF-30)."""

import struct
import zlib
from pathlib import Path

import pytest

# Importing WeasyPrint makes Pillow accept truncated images for the whole process: the check must not depend on it.
import contractmaker.contract_pdf  # noqa: F401
from contractmaker.configuration.png import is_16_bit_grayscale, is_complete_png
from tests.png_files import (
    COLOR,
    COLOR_ALPHA,
    GRAYSCALE,
    GRAYSCALE_ALPHA,
    PALETTE,
    SIGNATURE,
    chunk,
    png,
)

SAMPLE = (Path(__file__).resolve().parents[2] / "config-sample" / "firma.png").read_bytes()
IEND = chunk(b"IEND", b"")


def _header(width: int = 360, height: int = 120) -> bytes:
    return chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, COLOR_ALPHA, 0, 0, 0))


def _without_the_second_data_chunk(content: bytes) -> bytes:
    start = content.index(b"IDAT", content.index(b"IDAT") + 4) - 4
    (length,) = struct.unpack_from(">I", content, start)
    return content[:start] + content[start + 12 + length :]


def _with_a_changed_width(content: bytes) -> bytes:
    """The header says one more pixel and keeps the checksum it had."""
    position = content.index(b"IHDR") + 7
    return content[:position] + bytes([content[position] + 1]) + content[position + 1 :]


def _with_a_changed_image_byte(content: bytes) -> bytes:
    position = content.index(b"IDAT") + 10
    return content[:position] + bytes([content[position] ^ 0xFF]) + content[position + 1 :]


@pytest.mark.parametrize(
    "content",
    [
        pytest.param(SAMPLE, id="sample signature"),
        pytest.param(png(360, 120), id="360x120"),
        pytest.param(png(4000, 1000), id="4000x1000"),
        pytest.param(png(600, 1200), id="600x1200"),
        pytest.param(png(color_type=PALETTE), id="palette"),
        pytest.param(png(color_type=GRAYSCALE, bit_depth=1), id="grayscale"),
        pytest.param(png(color_type=COLOR), id="no transparency"),
        pytest.param(png() + b"anything after the end", id="bytes after the end"),
        pytest.param(png(data_chunks=3), id="image data in several chunks"),
    ],
)
def test_complete_png_is_accepted(content: bytes) -> None:
    """RF-30: a signature of any size and any usual kind of PNG can be used."""
    assert is_complete_png(content)


@pytest.mark.parametrize(
    "content",
    [
        pytest.param(b"", id="empty"),
        pytest.param(b"a text with the name of a signature", id="text"),
        pytest.param(b"\xff\xd8\xff\xe0\x00\x10JFIF\x00" + bytes(100), id="jpg"),
        pytest.param(SIGNATURE, id="only the mark"),
        pytest.param(SAMPLE[: len(SAMPLE) // 2], id="cut in half"),
        pytest.param(SAMPLE[: -len(IEND)], id="without its last chunk"),
        pytest.param(SAMPLE[:-1], id="without its last byte"),
        pytest.param(_with_a_changed_image_byte(SAMPLE), id="a byte of the image changed"),
        pytest.param(_without_the_second_data_chunk(png(data_chunks=3)), id="a chunk of image data missing"),
        pytest.param(_with_a_changed_width(png()), id="a byte of the header changed"),
        pytest.param(png(width=0), id="no width"),
        pytest.param(png(height=0), id="no height"),
        pytest.param(b"\x89PNX" + png()[4:], id="wrong mark"),
        pytest.param(SIGNATURE + IEND, id="no header"),
        pytest.param(SIGNATURE + chunk(b"tEXt", b"x") + png()[len(SIGNATURE) :], id="header not first"),
        pytest.param(SIGNATURE + chunk(b"IHDR", bytes(4)) + IEND, id="short header"),
        pytest.param(SIGNATURE + _header() + IEND, id="no image data"),
        pytest.param(
            SIGNATURE + _header() + chunk(b"IDAT", zlib.compress(bytes(1000))[:-4]) + IEND, id="image data unfinished"
        ),
        pytest.param(SIGNATURE + _header() + chunk(b"IDAT", b"not compressed") + IEND, id="image data not compressed"),
    ],
)
def test_file_that_is_not_a_complete_png_is_rejected(content: bytes) -> None:
    """RF-30: the whole file is checked, not only how it starts."""
    assert not is_complete_png(content)


@pytest.mark.parametrize("transparent", [False, True])
def test_16_bit_grayscale_is_told_apart(transparent: bool) -> None:
    """RF-30: the only kind of complete PNG that the PDF would paint wrong."""
    content = png(color_type=GRAYSCALE, bit_depth=16, transparent=transparent)

    assert is_complete_png(content)
    assert is_16_bit_grayscale(content)


@pytest.mark.parametrize(
    ("color_type", "bit_depth"), [(GRAYSCALE, 8), (COLOR, 16), (GRAYSCALE_ALPHA, 16), (COLOR_ALPHA, 16)]
)
def test_other_kinds_are_not_16_bit_grayscale(color_type: int, bit_depth: int) -> None:
    """RF-30: the rest of the PNG images come out well."""
    content = png(color_type=color_type, bit_depth=bit_depth)

    assert is_complete_png(content)
    assert not is_16_bit_grayscale(content)
