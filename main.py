"""Render a one-day world news summary image (5 December 2026) as PNG.

Standard library only. A newspaper-style collage: date header plus
eight labelled panels for the day's biggest stories.
"""

import os  # MAKEFUN_OUTPUT_DIR overrides /output for local tests
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

F = {
    'A': '010 101 111 101 101', 'B': '110 101 110 101 110', 'C': '011 100 100 100 011',
    'D': '110 101 101 101 110', 'E': '111 100 110 100 111', 'F': '111 100 110 100 100',
    'G': '011 100 101 101 011', 'H': '101 101 111 101 101', 'I': '111 010 010 010 111',
    'J': '001 001 001 101 010', 'K': '101 110 100 110 101', 'L': '100 100 100 100 111',
    'M': '101 111 111 101 101', 'N': '101 111 111 111 101', 'O': '010 101 101 101 010',
    'P': '110 101 110 100 100', 'Q': '010 101 101 110 011', 'R': '110 101 110 101 101',
    'S': '011 100 010 001 110', 'T': '111 010 010 010 010', 'U': '101 101 101 101 111',
    'V': '101 101 101 101 010', 'W': '101 101 111 111 101', 'X': '101 101 010 101 101',
    'Y': '101 101 010 010 010', 'Z': '111 001 010 100 111',
    '0': '111 101 101 101 111', '1': '010 110 010 010 111', '2': '110 001 010 100 111',
    '3': '110 001 010 001 110', '4': '101 101 111 001 001', '5': '111 100 110 001 110',
    '6': '011 100 110 101 010', '7': '111 001 010 010 010', '8': '010 101 010 101 010',
    '9': '010 101 011 001 110', ':': '000 010 000 010 000', '.': '000 000 000 000 010',
    ',': '000 000 000 010 100', "'": '010 010 000 000 000', '$': '011 110 010 011 110',
    '-': '000 000 111 000 000', '/': '001 001 010 100 100', '!': '010 010 010 000 010',
    ' ': '000 000 000 000 000',
}


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_px(xx, yy, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                set_px(x, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def tri(x1, y1, x2, y2, x3, y3, c):
    d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
    for y in range(min(y1, y2, y3), max(y1, y2, y3) + 1):
        for x in range(min(x1, x2, x3), max(x1, x2, x3) + 1):
            w1 = ((y2 - y3) * (x - x3) + (x3 - x2) * (y - y3)) / d
            w2 = ((y3 - y1) * (x - x3) + (x1 - x3) * (y - y3)) / d
            if w1 >= 0 and w2 >= 0 and w1 + w2 <= 1:
                set_px(x, y, c)


def line(x1, y1, x2, y2, c, w=4):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    for i in range(steps + 1):
        circle(int(x1 + (x2 - x1) * i / steps), int(y1 + (y2 - y1) * i / steps), w, c)


def text(x, y, s, c, scale=4):
    cx = x
    for ch in s.upper():
        g = F.get(ch, F[' ']).split()
        for r, row in enumerate(g):
            for k, bit in enumerate(row):
                if bit == '1':
                    rect(cx + k * scale, y + r * scale, scale, scale, c)
        cx += 4 * scale
    return cx


def text_w(s, scale):
    return len(s) * 4 * scale - scale


def center_text(cx, y, s, c, scale=4):
    text(cx - text_w(s, scale) // 2, y, s, c, scale)


INK = (24, 28, 40)
PAPER = (246, 242, 232)
RED = (198, 52, 48)
GOLD = (232, 176, 60)
BLUE = (52, 96, 160)
GREEN = (52, 140, 84)
GREY = (110, 116, 128)

rect(0, 0, W, H, PAPER)
rect(0, 0, W, 128, INK)
center_text(512, 26, 'SATURDAY 5 DECEMBER 2026', (255, 255, 255), 7)
center_text(512, 78, 'THE WORLD IN ONE DAY', GOLD, 5)

panels = [
    ('KYIV UNDER FIRE', 'MISSILES KILL 12'),
    ('FUJIAN TUNNEL FIRE', '26 DEAD IN CHINA'),
    ('REKO DIQ SIEGE ENDS', 'PAKISTAN MINE FREED'),
    ('F-16 DOWN AT HORMUZ', 'PILOT RESCUED'),
    ('SAROV BLAST', '5 DEAD AT NUCLEAR SITE'),
    ('GAMBIA VOTES', 'MARBLE BALLOTS COUNTED'),
    ('CHINA SAMPLES ASTEROID', 'TIANWEN-2 SCOOPS ROCK'),
    ('$40 HIV SHIELD', 'DRUG REACHES ZAMBIA'),
]


def icon(i, x, y):
    cx, cy = x + 112, y + 58
    if i == 0:  # missile over skyline
        for k, h in enumerate((34, 52, 28, 44)):
            rect(x + 40 + k * 36, cy + 34 - h, 26, h, INK)
        line(cx - 60, cy - 44, cx + 30, cy + 6, RED, 7)
        tri(cx + 30, cy + 6, cx + 52, cy - 8, cx + 44, cy + 16, RED)
        circle(cx - 66, cy - 48, 12, GOLD)
    elif i == 1:  # tunnel fire
        rect(x + 30, cy - 30, 164, 66, GREY)
        ellipse(cx, cy + 36, 56, 52, INK)
        rect(cx - 56, cy + 30, 112, 8, INK)
        tri(cx - 20, cy + 34, cx + 20, cy + 34, cx, cy - 26, RED)
        tri(cx - 10, cy + 34, cx + 10, cy + 34, cx, cy - 6, GOLD)
    elif i == 2:  # mine mountain
        tri(cx - 80, cy + 36, cx + 80, cy + 36, cx, cy - 46, (140, 110, 80))
        tri(cx - 18, cy - 28, cx + 18, cy - 28, cx, cy - 46, PAPER)
        line(cx - 30, cy + 10, cx + 30, cy - 14, INK, 6)
        line(cx + 30, cy - 14, cx + 44, cy - 2, INK, 6)
    elif i == 3:  # jet and sea
        tri(cx - 70, cy + 6, cx + 60, cy - 16, cx + 20, cy + 22, BLUE)
        tri(cx - 20, cy + 4, cx + 6, cy - 30, cx + 22, cy + 2, BLUE)
        for k in range(3):
            line(x + 36 + k * 56, cy + 38, x + 76 + k * 56, cy + 38, BLUE, 5)
    elif i == 4:  # blast
        for a in range(0, 360, 30):
            import math
            r = 52 if a % 60 == 0 else 34
            line(cx, cy, cx + int(r * math.cos(math.radians(a))), cy + int(r * math.sin(math.radians(a))), RED, 7)
        circle(cx, cy, 18, GOLD)
    elif i == 5:  # marble ballot
        rect(cx - 44, cy - 6, 88, 44, GREEN)
        rect(cx - 44, cy - 14, 88, 10, INK)
        circle(cx, cy - 30, 15, GOLD)
        line(cx - 30, cy + 14, cx + 30, cy + 14, PAPER, 5)
    elif i == 6:  # asteroid
        circle(cx - 20, cy, 34, GREY)
        circle(cx - 32, cy - 10, 8, INK)
        circle(cx - 6, cy + 12, 6, INK)
        line(cx + 14, cy - 4, cx + 66, cy - 30, GOLD, 5)
        rect(cx + 60, cy - 40, 26, 18, GOLD)
    else:  # shield
        tri(cx - 36, cy - 34, cx + 36, cy - 34, cx, cy + 42, GREEN)
        rect(cx - 36, cy - 34, 72, 26, GREEN)
        rect(cx - 6, cy - 24, 12, 34, PAPER)
        rect(cx - 17, cy - 13, 34, 12, PAPER)


for i, (t1, t2) in enumerate(panels):
    col, row = i % 2, i // 2
    x, y = 24 + col * 496, 148 + row * 216
    rect(x, y, 480, 200, (255, 255, 255))
    rect(x, y, 480, 6, RED if i % 2 == 0 else BLUE)
    icon(i, x + 16, y + 18)
    center_text(x + 340, y + 52, t1, INK, 4 if len(t1) <= 15 else 3)
    center_text(x + 340, y + 96, t2, GREY, 3)

rect(0, 996, W, 28, INK)
center_text(512, 1004, 'ONE DAY - EIGHT STORIES - 5 DEC 2026', (255, 255, 255), 3)


def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)


raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = (b'\x89PNG\r\n\x1a\n'
       + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
       + chunk(b'IDAT', zlib.compress(raw, 9))
       + chunk(b'IEND', b''))

out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'entry.png'), 'wb') as f:
    f.write(png)
