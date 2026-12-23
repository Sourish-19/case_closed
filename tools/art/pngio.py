"""Indexed PNG writer with *stored* (uncompressed) deflate blocks, so the
Figma plugin can read pixels without an inflate implementation."""
import struct
import zlib


def _chunk(t, d):
    return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)


def write_indexed(path, w, h, idx_rows, palette_rgb, text=None):
    """idx_rows: list of bytes-like rows (index 0 = transparent)."""
    raw = b''.join(b'\x00' + bytes(r) for r in idx_rows)
    comp = zlib.compress(raw, 0)
    plte = b''.join(bytes(c) for c in palette_rgb)
    trns = b'\x00' + b'\xff' * (len(palette_rgb) - 1)
    data = (b'\x89PNG\r\n\x1a\n' + _chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 3, 0, 0, 0))
            + _chunk(b'PLTE', plte) + _chunk(b'tRNS', trns)
            + (_chunk(b'tEXt', b'cc\x00' + text.encode('ascii')) if text else b'') + _chunk(b'IDAT', comp) + _chunk(b'IEND', b''))
    open(path, 'wb').write(data)
