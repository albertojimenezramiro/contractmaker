"""PNG images built in the tests, so that no image is added to the repository."""

import struct
import zlib

SIGNATURE = b"\x89PNG\r\n\x1a\n"
GRAYSCALE, COLOR, PALETTE, GRAYSCALE_ALPHA, COLOR_ALPHA = 0, 2, 3, 4, 6
_CHANNELS = {GRAYSCALE: 1, COLOR: 3, PALETTE: 1, GRAYSCALE_ALPHA: 2, COLOR_ALPHA: 4}


def chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def png(
    width: int = 360, height: int = 120, color_type: int = COLOR_ALPHA, bit_depth: int = 8, transparent: bool = False
) -> bytes:
    """A complete image, all of it in one dark tone. `transparent` declares that tone as the transparent one, which
    only grayscale and color images without an alpha channel can do."""
    header = struct.pack(">IIBBBBB", width, height, bit_depth, color_type, 0, 0, 0)
    row_bytes = (width * _CHANNELS[color_type] * bit_depth + 7) // 8
    # Each row starts with the byte of its filter: none.
    rows = (b"\x00" + bytes(row_bytes)) * height
    extra = chunk(b"PLTE", bytes(3)) if color_type == PALETTE else b""
    if transparent:
        extra += chunk(b"tRNS", bytes(2 * _CHANNELS[color_type]))
    return SIGNATURE + chunk(b"IHDR", header) + extra + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
