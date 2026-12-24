"""Checks a whole PNG image, with the standard library.

Pillow is not used: WeasyPrint, when imported, makes it accept truncated images, and it would paint them as they are.
"""

import struct
import zlib
from collections.abc import Iterator

_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# The length and the kind of a chunk come before its data, and its checksum after.
_START = struct.Struct(">I4s")
_CHECKSUM = struct.Struct(">I")
# Width, height, bit depth, color type, compression, filter and interlace.
_HEADER = struct.Struct(">IIBBBBB")
_GRAYSCALE = 0


class _BrokenPngError(Exception):
    pass


def is_complete_png(content: bytes) -> bool:
    """Whether it is a PNG image with every chunk up to the last one, none of them changed, and all of its image data.
    What comes after the last chunk does not matter."""
    image_data = zlib.decompressobj()
    try:
        chunks = _chunks(content)
        kind, header = next(chunks)
        if kind != b"IHDR" or len(header) != _HEADER.size or 0 in _HEADER.unpack(header)[:2]:
            return False
        for kind, data in chunks:
            if kind == b"IDAT":
                image_data.decompress(data)
    except _BrokenPngError, zlib.error:
        return False
    return image_data.eof


def is_16_bit_grayscale(content: bytes) -> bool:
    """Whether a complete PNG is grayscale of 16 bits without an alpha channel, the one kind that the PDF paints as a
    black blot, or not at all."""
    _, header = next(_chunks(content))
    _, _, bit_depth, color_type, *_ = _HEADER.unpack(header)
    return bit_depth == 16 and color_type == _GRAYSCALE


def _chunks(content: bytes) -> Iterator[tuple[bytes, bytes]]:
    """The kind and data of each chunk, up to IEND. Raises _BrokenPngError if the content ends before it or a chunk
    does not match its checksum."""
    if not content.startswith(_SIGNATURE):
        raise _BrokenPngError
    position = len(_SIGNATURE)
    kind = b""
    while kind != b"IEND":
        try:
            length, kind = _START.unpack_from(content, position)
            end = position + _START.size + length
            (checksum,) = _CHECKSUM.unpack_from(content, end)
        except struct.error as error:
            raise _BrokenPngError from error
        data = content[position + _START.size : end]
        if checksum != zlib.crc32(kind + data):
            raise _BrokenPngError
        yield kind, data
        position = end + _CHECKSUM.size
