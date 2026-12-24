"""PNG images built in the tests, so that no image is added to the repository."""

import struct
import zlib

SIGNATURE = b"\x89PNG\r\n\x1a\n"
GRAYSCALE, COLOR, PALETTE, GRAYSCALE_ALPHA, COLOR_ALPHA = 0, 2, 3, 4, 6
# The seven passes of an interlaced image: first column, first row, and the steps between columns and rows.
_ADAM7 = ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2))
_CHANNELS = {GRAYSCALE: 1, COLOR: 3, PALETTE: 1, GRAYSCALE_ALPHA: 2, COLOR_ALPHA: 4}


def chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def png(
    width: int = 360,
    height: int = 120,
    color_type: int = COLOR_ALPHA,
    bit_depth: int = 8,
    transparent: bool = False,
    data_chunks: int = 1,
    interlaced: bool = False,
) -> bytes:
    """A complete image, all of it in one dark tone. `transparent` declares that tone as the transparent one, which
    only grayscale and color images without an alpha channel can do. `data_chunks` is the number of IDAT chunks that
    share the image data."""
    header = struct.pack(">IIBBBBB", width, height, bit_depth, color_type, 0, 0, int(interlaced))
    rows = b""
    for column, row, column_step, row_step in _ADAM7 if interlaced else ((0, 0, 1, 1),):
        columns = len(range(column, width, column_step))
        # A pass without pixels has no rows at all, not even their filter bytes.
        if not columns:
            continue
        row_bytes = (columns * _CHANNELS[color_type] * bit_depth + 7) // 8
        # Each row starts with the byte of its filter: none.
        rows += (b"\x00" + bytes(row_bytes)) * len(range(row, height, row_step))
    extra = chunk(b"PLTE", bytes(3)) if color_type == PALETTE else b""
    if transparent:
        extra += chunk(b"tRNS", bytes(2 * _CHANNELS[color_type]))
    compressed = zlib.compress(rows)
    size = -(-len(compressed) // data_chunks)
    data = b"".join(chunk(b"IDAT", compressed[start : start + size]) for start in range(0, len(compressed), size))
    return SIGNATURE + chunk(b"IHDR", header) + extra + data + chunk(b"IEND", b"")
