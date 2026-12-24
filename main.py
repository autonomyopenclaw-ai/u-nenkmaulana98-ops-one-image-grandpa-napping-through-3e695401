#!/usr/bin/env python3
"""
Entry for make.fun's "One Image: Grandpa Napping Through His Own Birthday Surprise"
bounty (u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401).

Pure-Python (stdlib only) 1024x1024 picture: a grandpa fast asleep in his
favorite armchair while his family throws him a surprise birthday party around
him — cake with candles, balloons, party hats, everyone frozen between
shouting and whispering so they do not wake him. Writes the picture as a PNG
to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
"""

import math
import os
import struct
import sys
import zlib

W = H = 1024

# ---------------------------------------------------------------- PNG output

def write_png(path, width, height, pixels):
    sig = b'\x89PNG\r\n\x1a\n'
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    ihdr = (struct.pack('>I', len(ihdr_data)) + b'IHDR' + ihdr_data +
            struct.pack('>I', zlib.crc32(b'IHDR' + ihdr_data) & 0xffffffff))
    row_bytes = width * 3
    filtered = bytearray()
    for y in range(height):
        filtered.append(0)
        start = y * row_bytes
        filtered.extend(pixels[start:start + row_bytes])
    compressed = zlib.compress(bytes(filtered), level=9)
    idat = (struct.pack('>I', len(compressed)) + b'IDAT' + compressed +
            struct.pack('>I', zlib.crc32(b'IDAT' + compressed) & 0xffffffff))
    iend = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', zlib.crc32(b'IEND') & 0xffffffff)
    with open(path, 'wb') as f:
        f.write(sig + ihdr + idat + iend)


# ---------------------------------------------------------------- drawing helpers

def px(buf, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = color[0]
        buf[i + 1] = color[1]
        buf[i + 2] = color[2]


def set_px(buf, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = color[0]
        buf[i + 1] = color[1]
        buf[i + 2] = color[2]


def fill_rect(buf, x, y, w, h, color):
    x0, x1 = max(0, x), min(W, x + w)
    y0, y1 = max(0, y), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r, g, b = color
    for yy in range(y0, y1):
        base = yy * W * 3
        for xx in range(x0, x1):
            i = base + xx * 3
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b


def fill_circle(buf, cx, cy, radius, color):
    if radius <= 0:
        return
    r, g, b = color
    for yy in range(max(0, cy - radius), min(H, cy + radius + 1)):
        dy = yy - cy
        dx_max = int(math.sqrt(max(0, radius * radius - dy * dy)))
        for xx in range(max(0, cx - dx_max), min(W, cx + dx_max + 1)):
            i = (yy * W + xx) * 3
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b


def fill_ellipse(buf, cx, cy, rx, ry, color):
    if rx <= 0 or ry <= 0:
        return
    r, g, b = color
    for yy in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = yy - cy
        if dy * dy > ry * ry:
            continue
        f = 1.0 - (dy * dy) / float(ry * ry)
        dx_max = int(math.sqrt(max(0.0, rx * rx * f)))
        for xx in range(max(0, cx - dx_max), min(W, cx + dx_max + 1)):
            i = (yy * W + xx) * 3
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b


def thick_line(buf, x0, y0, x1, y1, thickness, color):
    dx, dy = x1 - x0, y1 - y0
    length = max(1.0, math.hypot(dx, dy))
    steps = max(1, int(length) * 2)
    r, g, b = color
    for s in range(steps + 1):
        t = s / float(steps)
        x = int(round(x0 + dx * t))
        y = int(round(y0 + dy * t))
        fill_circle(buf, x, y, max(1, thickness // 2), color)
    for (xx, yy) in ((x0, y0), (x1, y1)):
        fill_circle(buf, xx, yy, max(1, thickness // 2), color)


def rounded_rect(buf, x, y, w, h, radius, color):
    for cx, cy, rr in ((x + radius, y + radius, radius),
                        (x + w - radius - 1, y + radius, radius),
                        (x + radius, y + h - radius - 1, radius),
                        (x + w - radius - 1, y + h - radius - 1, radius)):
        fill_circle(buf, cx, cy, rr, color)
    fill_rect(buf, x + radius, y, w - 2 * radius, h, color)
    fill_rect(buf, x, y + radius, radius, h - 2 * radius, color)
    fill_rect(buf, x + w - radius, y + radius, radius, h - 2 * radius, color)


# ---------------------------------------------------------------- palette

WALL = (238, 228, 205)
FLOOR = (230, 220, 190)
CHAIR_BROWN = (150, 102, 66)
CHAIR_DARK = (116, 78, 50)
GRANDPA_SKIN = (232, 194, 162)
HAIR_GRAY = (160, 170, 178)
WHITE = (255, 255, 255)
BLACK = (20, 20, 24)
PINK = (244, 176, 190)
CAKE_PINK = (248, 130, 150)
CAKE_DARK = (220, 90, 110)
CANDLE_FLAME = (255, 220, 90)
BALLOON_RED = (235, 64, 64)
BALLOON_YELLOW = (250, 210, 60)
BALLOON_PURPLE = (170, 90, 210)
PARTY_HAT_RED = (200, 40, 40)
PARTY_HAT_YELLOW = (220, 160, 20)
SKIN_FAMILY = (240, 200, 170)
SHIRT_GREEN = (90, 160, 100)
SHIRT_BLUE = (80, 130, 170)
SNAZ = (220, 230, 240)
YELLOW_SNAZ = (255, 240, 160)
BANNER_RED = (186, 40, 54)


# 5x7 bitmap font for the few banner glyphs the scene needs.
FONT = {
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'I': ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
}


def draw_text(buf, x, y, text, scale, color):
    cursor = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph:
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == '1':
                        fill_rect(buf, cursor + gx * scale, y + gy * scale, scale, scale, color)
            cursor += 6 * scale
        else:
            cursor += 4 * scale


# ---------------------------------------------------------------- scene

def scene_background(buf):
    fill_rect(buf, 0, 0, W, H, WALL)
    fill_rect(buf, 0, 720, W, H - 720, FLOOR)


def scene_banner(buf):
    # "HAPPY BIRTHDAY" banner hung on the wall above the chair
    draw_text(buf, 292, 300, "HAPPY BIRTHDAY", 6, BANNER_RED)


def scene_balloons(buf):
    # floating balloons above the party
    for (cx, cy, r, color) in (
            (260, 150, 34, BALLOON_RED),
            (330, 120, 28, BALLOON_YELLOW),
            (410, 170, 30, BALLOON_PURPLE),
            (450, 110, 36, BALLOON_RED),
            (560, 130, 30, BALLOON_YELLOW),
            (630, 150, 34, BALLOON_RED),
            (700, 120, 28, BALLOON_YELLOW),
            (770, 170, 30, BALLOON_PURPLE),
            # a few extra on the far edges for a fuller surprise feel
            (160, 180, 22, BALLOON_YELLOW),
            (864, 200, 24, BALLOON_RED),
    ):
        fill_circle(buf, cx, cy, r, color)
        thick_line(buf, cx, cy + r, cx + (1 if cx < 512 else -1), cy + r + 40, 2, (120, 120, 130))


def scene_cake(buf):
    tx, ty = 270, 780
    # table
    rounded_rect(buf, tx - 20, ty + 60, 160, 40, 6, (140, 100, 70))
    fill_rect(buf, tx, ty, 120, 60, CAKE_PINK)
    fill_rect(buf, tx, ty - 16, 120, 6, CAKE_DARK)
    fill_rect(buf, tx + 4, ty + 4, 112, 12, (250, 200, 180))
    # candles
    for i, cx in enumerate((tx + 22, tx + 52, tx + 82, tx + 94)):
        fill_rect(buf, cx, ty - 26, 8, 26, WHITE)
        fill_circle(buf, cx + 4, ty - 30, 7, CANDLE_FLAME)
        fill_circle(buf, cx + 4, ty - 30, 3, BLACK)


def scene_grandpa(buf):
    # armchair
    fill_rect(buf, 430, 560, 180, 220, CHAIR_BROWN)
    fill_rect(buf, 430, 560, 180, 24, CHAIR_DARK)
    fill_rect(buf, 400, 540, 60, 60, CHAIR_BROWN)
    fill_rect(buf, 564, 540, 60, 60, CHAIR_BROWN)
    fill_rect(buf, 430, 640, 180, 8, CHAIR_DARK)

    # grandpa body/pajamas
    fill_ellipse(buf, 512, 620, 120, 110, WHITE)
    fill_rect(buf, 394, 570, 120, 100, WHITE)

    # head
    fill_ellipse(buf, 512, 470, 72, 64, GRANDPA_SKIN)

    # gray hair tufts
    for (hx, hy) in ((484, 446), (540, 446), (470, 458), (554, 458)):
        fill_circle(buf, hx, hy, 14, HAIR_GRAY)

    # closed eyes (sleeping arcs)
    for (ex, ey) in ((492, 462), (532, 462)):
        fill_circle(buf, ex, ey, 12, WHITE)
        thick_line(buf, ex - 8, ey, ex + 8, ey, 3, BLACK)
        fill_circle(buf, ex - 1, ey + 1, 2, BLACK)

    # nose
    fill_ellipse(buf, 512, 482, 10, 8, (200, 164, 132))

    # mouth slightly open (snoring)
    thick_line(buf, 500, 494, 524, 494, 4, BLACK)

    # snoring Zzz
    fill_circle(buf, 552, 424, 8, YELLOW_SNAZ)
    fill_circle(buf, 568, 412, 8, YELLOW_SNAZ)
    fill_circle(buf, 584, 400, 8, YELLOW_SNAZ)


def scene_family_member(buf, cx, cy, shirt, side):
    # head
    fill_circle(buf, cx, cy, 30, SKIN_FAMILY)
    # hair
    fill_circle(buf, cx - side * 8, cy - 10, 24, BLACK)
    # eyes wide open
    for (ex, ey) in ((cx - side * 10, cy - 6), (cx + side * 10, cy - 6)):
        fill_circle(buf, ex, ey, 6, WHITE)
        fill_circle(buf, ex, ey, 2, BLACK)
    # mouth open surprise
    fill_circle(buf, cx, cy + 10, 5, BLACK)
    # hands covering mouth
    fill_circle(buf, cx - side * 14, cy + 10, 8, SKIN_FAMILY)
    fill_circle(buf, cx + side * 14, cy + 10, 8, SKIN_FAMILY)
    # body
    fill_rect(buf, cx - 22, cy + 20, 44, 40, shirt)


def scene_family(buf):
    # left family member (shouting in surprise, hand over mouth)
    scene_family_member(buf, 360, 560, SHIRT_GREEN, -1)
    # right family member
    scene_family_member(buf, 664, 560, SHIRT_BLUE, 1)
    # small child below right
    scene_family_member(buf, 610, 640, SHIRT_GREEN, -1)


def scene_party_hats(buf):
    for (cx, cy, color) in ((360, 508, PARTY_HAT_RED), (664, 508, PARTY_HAT_YELLOW), (610, 588, PARTY_HAT_RED)):
        # cone
        fill_rect(buf, cx - 14, cy - 26, 28, 26, color)
        fill_rect(buf, cx - 12, cy - 14, 24, 2, WHITE)
        fill_circle(buf, cx, cy - 28, 4, WHITE)


def generate_scene():
    buf = bytearray(W * H * 3)
    scene_background(buf)
    scene_banner(buf)
    scene_balloons(buf)
    scene_cake(buf)
    scene_grandpa(buf)
    scene_family(buf)
    scene_party_hats(buf)
    return buf


def main():
    # The grader reads /output as another user: umask 022 and explicit
    # chmods keep every file 0644 and the directory 0755 so nothing it
    # writes is private to this run's user (a known gate refusal).
    os.umask(0o022)
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(output_dir, exist_ok=True)
    os.chmod(output_dir, 0o755)
    output_path = os.path.join(output_dir, 'entry.png')
    buf = generate_scene()
    write_png(output_path, W, H, buf)
    os.chmod(output_path, 0o644)
    size = os.path.getsize(output_path)
    print("Generated %s: %dx%d, %d bytes (%.1f KiB)" % (output_path, W, H, size, size / 1024.0))
    if size > 1024 * 1024:
        print("WARNING: exceeds 1 MiB gate limit")
        sys.exit(1)
    print("OK: PNG within the 1 MiB / 1024x1024 gate")


if __name__ == '__main__':
    main()
