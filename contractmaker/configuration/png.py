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
# Twice PIL.Image.MAX_IMAGE_PIXELS: Pillow, which reads the images for WeasyPrint, does not open a larger one, and the
# PDF would be composed without it and without an error.
_MAX_PIXELS = 178_956_970
_GRAYSCALE, _COLOR, _PALETTE, _GRAYSCALE_ALPHA, _COLOR_ALPHA = 0, 2, 3, 4, 6
# The samples of a pixel and the bit depths that each color type has.
_FORMATS = {
    _GRAYSCALE: (1, (1, 2, 4, 8, 16)),
    _COLOR: (3, (8, 16)),
    _PALETTE: (1, (1, 2, 4, 8)),
    _GRAYSCALE_ALPHA: (2, (8, 16)),
    _COLOR_ALPHA: (4, (8, 16)),
}
# The passes that the image data goes through, without interlacing and with it (Adam7): first column, first row, and
# the steps between columns and between rows.
_PASSES = (
    ((0, 0, 1, 1),),
    ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2)),
)


class _BrokenPngError(Exception):
    pass


def is_complete_png(content: bytes) -> bool:
    """Whether it is a PNG image with every chunk up to the last one, none of them changed, a header of a kind that
    exists and the image data of every one of its pixels. What comes after the last chunk, and image data beyond what
    the pixels take, do not matter."""
    image_data = zlib.decompressobj()
    data_length = 0
    has_palette = False
    try:
        chunks = _chunks(content)
        kind, header = next(chunks)
        if kind != b"IHDR" or len(header) != _HEADER.size:
            return False
        needed_length = _image_data_length(header)
        for kind, data in chunks:
            if kind == b"PLTE":
                has_palette = True
            elif kind == b"IDAT":
                data_length += len(image_data.decompress(data))
    except _BrokenPngError, zlib.error:
        return False
    color_type = _HEADER.unpack(header)[3]
    return image_data.eof and data_length >= needed_length and (has_palette or color_type != _PALETTE)


def _image_data_length(header: bytes) -> int:
    """The bytes that the pixels of that header take once decompressed. Raises _BrokenPngError if it is not the header
    of any PNG."""
    width, height, bit_depth, color_type, compression, filtering, interlacing = _HEADER.unpack(header)
    samples, bit_depths = _FORMATS.get(color_type, (0, ()))
    if not width or not height or bit_depth not in bit_depths or compression or filtering or interlacing > 1:
        raise _BrokenPngError
    length = 0
    for column, row, column_step, row_step in _PASSES[interlacing]:
        columns = len(range(column, width, column_step))
        if columns:
            # Each row is its filter byte and its pixels, up to a whole byte.
            length += (1 + (columns * samples * bit_depth + 7) // 8) * len(range(row, height, row_step))
    return length


def is_too_large_png(content: bytes) -> bool:
    """Whether a complete PNG has more pixels than the PDF can take."""
    _, header = next(_chunks(content))
    width, height, *_ = _HEADER.unpack(header)
    return width * height > _MAX_PIXELS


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
