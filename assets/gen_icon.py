"""Generates neon green-on-obsidian-black multi-resolution icons (16..256 px) using stdlib only:
  - fefcon9000.ico       (App icon, taskbar, minimized window, desktop & Start Menu)
  - fefcon9000_file.ico  (Archive file icon for .feff/.fefAI/.fefM/.fefV/.fefI/.fefD/.fefX/.zip/.gz)
"""
import math
import pathlib
import struct
import zlib


def encode_png_rgba(size: int, rows_rgba: bytearray) -> bytes:
    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I4s", len(data), tag) + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(rows_rgba), 9)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def in_f9_glyph(nx: float, ny: float, ox: float = 0.0, oy: float = 0.0, sc: float = 1.0) -> bool:
    x = (nx - ox) / sc
    y = (ny - oy) / sc
    if x < 0.0 or x > 1.0 or y < 0.0 or y > 1.0:
        return False
    # 'F'
    if 0.21 <= x <= 0.295 and 0.26 <= y <= 0.74:
        return True
    if 0.21 <= x <= 0.465 and 0.26 <= y <= 0.34:
        return True
    if 0.21 <= x <= 0.425 and 0.46 <= y <= 0.535:
        return True
    # '9'
    if 0.525 <= x <= 0.79 and 0.26 <= y <= 0.535:
        if x <= 0.605 or x >= 0.71 or y <= 0.335 or y >= 0.46:
            return True
    if 0.71 <= x <= 0.79 and 0.46 <= y <= 0.74:
        return True
    if 0.53 <= x <= 0.79 and 0.665 <= y <= 0.74:
        return True
    return False


def make_app_png(size: int) -> bytes:
    raw = bytearray()
    cx = (size - 1) / 2.0
    cy = (size - 1) / 2.0
    half = size * 0.31
    r_lim = size * 0.16
    border = max(1.2, size * 0.075)
    for y in range(size):
        raw.append(0)
        ny = y / float(size)
        for x in range(size):
            nx = x / float(size)
            dx = x - cx
            dy = y - cy
            rx = max(abs(dx) - half, 0.0)
            ry = max(abs(dy) - half, 0.0)
            dist = math.hypot(rx, ry)
            if dist > r_lim + 1.0:
                raw.extend((0, 0, 0, 0))
                continue
            alpha = 255
            if dist > r_lim:
                alpha = int(max(0, min(255, (r_lim + 1.0 - dist) * 255)))

            t = max(0.0, min(1.0, (nx + ny) * 0.5))
            # Neon green (#00FF88 -> #10B981) outer rim
            gr = int(0 + 16 * t)
            gg = int(255 + (198 - 255) * t)
            gb = int(136 + (116 - 136) * t)

            if dist < r_lim - border:
                # Deep obsidian-black interior with subtle emerald radial glow
                r_c = math.hypot(nx - 0.5, ny - 0.5)
                glow = max(0.0, 1.0 - r_c * 2.1)
                cr = int(5 + glow * 8)
                cg = int(10 + glow * 28)
                cb = int(12 + glow * 16)
                # Subtle inner tech grid lines on larger icons
                if size >= 48 and ((x % max(4, size // 8) == 0) or (y % max(4, size // 8) == 0)):
                    cg = min(255, cg + 10)
                    cb = min(255, cb + 6)
            else:
                cr, cg, cb = gr, gg, gb

            if in_f9_glyph(nx, ny):
                cr = int(110 * (1.0 - t) + 16 * t)
                cg = 255
                cb = int(185 * (1.0 - t) + 140 * t)
            raw.extend((cr, cg, cb, alpha))
    return encode_png_rgba(size, raw)


def make_file_png(size: int) -> bytes:
    """Obsidian-black folded document silhouette with neon green border, zipper accent & F9 badge."""
    raw = bytearray()
    bw = max(1.1, size * 0.055)
    for y in range(size):
        raw.append(0)
        ny = y / float(size)
        for x in range(size):
            nx = x / float(size)
            # Document bounds: x in [0.14, 0.86], y in [0.07, 0.93], top-right fold at x+y > 1.31?
            left, right, top, bot = 0.14, 0.86, 0.07, 0.93
            fold_x, fold_y = 0.64, 0.29
            in_doc = (left <= nx <= right) and (top <= ny <= bot)
            if in_doc and nx > fold_x and ny < fold_y:
                # Diagonal cut: keep only lower-left of corner square
                diag = (nx - fold_x) / (right - fold_x) - (ny - top) / (fold_y - top)
                if diag > 0.02:
                    in_doc = False
            if not in_doc:
                raw.extend((0, 0, 0, 0))
                continue

            # Border detection
            d_edge = min(nx - left, right - nx, ny - top, bot - ny)
            is_border = d_edge < (bw / float(size))
            if nx >= fold_x - 0.01 and ny <= fold_y + 0.01:
                # Folded flap line
                if abs((nx - fold_x) / (right - fold_x) - (ny - top) / (fold_y - top)) < (bw / float(size)) * 1.4:
                    is_border = True
            is_flap = (nx >= fold_x and ny <= fold_y)

            t = max(0.0, min(1.0, ny))
            if is_border:
                cr = int(0 + 16 * t)
                cg = int(255 - 45 * t)
                cb = int(136 - 24 * t)
            elif is_flap:
                cr, cg, cb = 14, 58, 38
            else:
                cr = 6
                cg = int(12 + 12 * (1.0 - t))
                cb = int(14 + 8 * (1.0 - t))

            # Neon-green zipper stripe along left side
            if 0.21 <= nx <= 0.265 and 0.14 <= ny <= 0.86 and not is_border:
                slot = int((ny - 0.14) * 14)
                if slot % 2 == 0:
                    cr, cg, cb = 0, 225, 118
                else:
                    cr, cg, cb = 12, 46, 30

            # Bottom neon-green badge bar
            if 0.30 <= nx <= 0.80 and 0.72 <= ny <= 0.85 and not is_border:
                cr, cg, cb = 0, 210, 110

            # Crisp 'F9' emblem centered inside upper-right body
            if in_f9_glyph(nx, ny, ox=0.22, oy=0.20, sc=0.66):
                cr, cg, cb = 120, 255, 180

            raw.extend((cr, cg, cb, 255))
    return encode_png_rgba(size, raw)


def write_ico(path: pathlib.Path, maker):
    sizes = [16, 32, 48, 64, 128, 256]
    pngs = [maker(s) for s in sizes]
    out = bytearray(struct.pack("<HHH", 0, 1, len(sizes)))
    offset = 6 + 16 * len(sizes)
    for s, data in zip(sizes, pngs):
        wb = 0 if s == 256 else s
        hb = 0 if s == 256 else s
        out.extend(struct.pack("<BBBBHHII", wb, hb, 0, 0, 1, 32, len(data), offset))
        offset += len(data)
    for data in pngs:
        out.extend(data)
    path.write_bytes(bytes(out))
    print(f"Generated {path} ({len(out)} bytes, sizes={sizes})")


if __name__ == "__main__":
    here = pathlib.Path(__file__).resolve().parent
    write_ico(here / "fefcon9000.ico", make_app_png)
    write_ico(here / "fefcon9000_file.ico", make_file_png)
