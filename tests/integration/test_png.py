"""The check of the PNG of the signature, made on the whole file (RF-30)."""

import struct
import zlib
from pathlib import Path

import pytest
from PIL import Image

# Importing WeasyPrint makes Pillow accept truncated images for the whole process: the check must not depend on it.
import contractmaker.contract_pdf  # noqa: F401
from contractmaker.configuration.png import is_16_bit_grayscale, is_complete_png, is_too_large_png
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


# The image data of 360 x 120 pixels in color with alpha: a filter byte and four bytes per pixel in each row.
ROW = bytes(1 + 360 * 4)
ROWS = ROW * 120


def _header(
    width: int = 360,
    height: int = 120,
    color_type: int = COLOR_ALPHA,
    bit_depth: int = 8,
    compression: int = 0,
    filtering: int = 0,
    interlacing: int = 0,
) -> bytes:
    fields = (width, height, bit_depth, color_type, compression, filtering, interlacing)
    return chunk(b"IHDR", struct.pack(">IIBBBBB", *fields))


def _image(header: bytes, data: bytes = ROWS) -> bytes:
    """A file with every chunk in its place and with its checksum, whatever its header and data say."""
    return SIGNATURE + header + chunk(b"IDAT", zlib.compress(data)) + IEND


def _without_the_second_data_chunk(content: bytes) -> bytes:
    start = content.index(b"IDAT", content.index(b"IDAT") + 4) - 4
    (length,) = struct.unpack_from(">I", content, start)
    return content[:start] + content[start + 12 + length :]


def _with_a_changed_width(content: bytes) -> bytes:
    """The header says one pixel less and keeps the checksum it had. The image data is more than enough for that
    width, so only the checksum tells."""
    position = content.index(b"IHDR") + 7
    return content[:position] + bytes([content[position] - 1]) + content[position + 1 :]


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
        pytest.param(png(interlaced=True), id="interlaced"),
        pytest.param(png(3, 2, interlaced=True), id="interlaced with empty passes"),
        pytest.param(png(13, 11, color_type=PALETTE, bit_depth=2, interlaced=True), id="interlaced palette"),
        pytest.param(png(7, 3, color_type=GRAYSCALE, bit_depth=1), id="rows that do not fill their last byte"),
        pytest.param(_image(_header(), ROWS + ROW), id="more image data than needed"),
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
        pytest.param(SIGNATURE + _header() + chunk(b"IDAT", zlib.compress(ROWS)[:-4]) + IEND, id="data unfinished"),
        pytest.param(_image(_header(), b""), id="no rows"),
        pytest.param(_image(_header(), ROW), id="one row"),
        pytest.param(_image(_header(), ROWS[:-1]), id="a byte short"),
        pytest.param(_image(_header(interlacing=1)), id="interlaced without the filter bytes of its passes"),
        pytest.param(_image(_header(color_type=5)), id="unknown color type"),
        pytest.param(_image(_header(bit_depth=3)), id="bit depth that does not exist"),
        pytest.param(_image(_header(color_type=COLOR, bit_depth=4)), id="bit depth that the color type does not have"),
        pytest.param(_image(_header(color_type=PALETTE)), id="palette image without a palette"),
        pytest.param(_image(_header(compression=1)), id="unknown compression"),
        pytest.param(_image(_header(filtering=1)), id="unknown filtering"),
        pytest.param(_image(_header(interlacing=2)), id="unknown interlacing"),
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


def _header_of(width: int, height: int) -> bytes:
    """The start of a PNG of that size, which is all that its size is read from."""
    return SIGNATURE + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, COLOR_ALPHA, 0, 0, 0))


@pytest.mark.parametrize(
    ("width", "height", "too_large"),
    [
        (178_956_970, 1, False),
        (178_956_971, 1, True),
        (1, 178_956_971, True),
        (20_000, 10_000, True),
        (13_000, 13_000, False),
    ],
)
def test_a_signature_with_more_pixels_than_the_pdf_can_take_is_too_large(
    width: int, height: int, too_large: bool
) -> None:
    """RF-30: the maximum is taken, and one pixel more is not."""
    assert is_too_large_png(_header_of(width, height)) is too_large


def test_the_maximum_is_that_of_the_library_that_reads_the_image_for_the_pdf() -> None:
    """RF-30: Pillow refuses to open an image above twice its warning limit, and WeasyPrint leaves it out."""
    assert Image.MAX_IMAGE_PIXELS is not None
    maximum = 2 * Image.MAX_IMAGE_PIXELS

    assert not is_too_large_png(_header_of(maximum, 1))
    assert is_too_large_png(_header_of(maximum + 1, 1))
