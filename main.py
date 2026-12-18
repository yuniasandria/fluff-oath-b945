# Fluff Oath: a proud retriever swears it never touched the sofa.
# Stdlib-only indexed PNG renderer, deterministic.
import math, os, struct, zlib

W = H = 1024
PAL = [
    (247, 231, 199),  # 0 wall cream
    (38, 92, 96),     # 1 sofa teal dark
    (52, 128, 130),   # 2 sofa teal
    (255, 252, 244),  # 3 fluff white
    (232, 222, 200),  # 4 fluff shade
    (232, 164, 76),   # 5 golden
    (201, 124, 48),   # 6 golden dark
    (250, 222, 170),  # 7 muzzle cream
    (43, 32, 28),     # 8 ink
    (198, 62, 58),    # 9 red
    (120, 72, 44),    # 10 floor
    (150, 98, 60),    # 11 floor light
    (255, 255, 255),  # 12 white
    (244, 183, 197),  # 13 tongue pink
    (24, 52, 56),     # 14 crater dark
    (240, 196, 110),  # 15 golden light
]
px = bytearray(W * H)

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        px[y * W + x] = c

def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W
        for x in range(max(0, x0), min(W, x1)):
            px[row + x] = c

def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if y < 0 or y >= H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            put(x, y, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                put(x, y, c)

def line(x0, y0, x1, y1, wdt, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = wdt / 2
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i / steps
        y = y0 + (y1 - y0) * i / steps
        ellipse(x, y, r, r, c)

def puff(cx, cy, r):
    ellipse(cx, cy + r * 0.18, r, r * 0.72, 4)
    ellipse(cx - r * 0.45, cy, r * 0.62, r * 0.55, 3)
    ellipse(cx + r * 0.45, cy, r * 0.62, r * 0.55, 3)
    ellipse(cx, cy - r * 0.32, r * 0.68, r * 0.6, 3)
    ellipse(cx - r * 0.2, cy - r * 0.42, r * 0.28, r * 0.2, 12)

FONT = {
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'V': ["10001","10001","10001","10001","10001","01010","00100"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'U': ["10001","10001","10001","10001","10001","10001","01110"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'D': ["11100","10010","10001","10001","10001","10010","11100"],
    'I': ["11111","00100","00100","00100","00100","00100","11111"],
    '.': ["00000","00000","00000","00000","00000","01100","01100"],
    ' ': ["00000"] * 7,
}

def text(s, cx, y, scale, c):
    wdt = len(s) * 6 * scale - scale
    x = int(cx - wdt / 2)
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale
    return wdt

def draw():
    # wall and floor
    rect(0, 0, W, 760, 0)
    rect(0, 760, W, H, 10)
    for i in range(6):
        rect(0, 790 + i * 42, W, 796 + i * 42, 11)
    # crooked picture, knocked by the explosion
    poly([(58, 96), (252, 62), (286, 238), (92, 274)], 8)
    poly([(78, 112), (238, 84), (266, 224), (104, 254)], 7)
    ellipse(168, 150, 34, 34, 15)
    poly([(96, 246), (168, 168), (226, 232), (258, 218), (264, 240)], 2)
    # rug
    ellipse(512, 946, 470, 86, 9)
    ellipse(512, 946, 420, 68, 9)
    # sofa: two torn halves with a dark crater between them
    rect(70, 430, 954, 850, 1)
    rect(70, 430, 954, 500, 2)
    # armrests
    ellipse(128, 620, 78, 210, 1)
    ellipse(128, 500, 82, 62, 2)
    ellipse(896, 620, 78, 210, 1)
    ellipse(896, 500, 82, 62, 2)
    # back cushions, jagged torn inner edges
    poly([(150, 400), (430, 400), (468, 470), (424, 530), (472, 600),
          (420, 680), (150, 680)], 2)
    poly([(874, 400), (594, 400), (556, 470), (600, 530), (552, 600),
          (604, 680), (874, 680)], 2)
    # crater
    poly([(430, 400), (594, 400), (556, 470), (600, 530), (552, 600),
          (604, 680), (420, 680), (472, 600), (424, 530), (468, 470)], 14)
    # seat cushions split open
    poly([(150, 680), (470, 680), (430, 800), (150, 800)], 1)
    poly([(874, 680), (554, 680), (594, 800), (874, 800)], 1)
    # stuffing bursting from crater and seams
    for cx, cy, r in [(512, 430, 95), (430, 520, 80), (600, 520, 80),
                      (470, 640, 90), (560, 640, 90), (250, 690, 70),
                      (780, 690, 70), (512, 720, 110)]:
        puff(cx, cy, r)
    # explosion motion arcs
    for (x0, y0, x1, y1) in [(330, 300, 220, 180), (700, 300, 810, 180),
                             (260, 470, 120, 400), (770, 470, 910, 400)]:
        line(x0, y0, x1, y1, 10, 4)

    # ---- dog, sitting proudly in the crater ----
    # tail thumping, pleased with itself
    line(700, 830, 830, 760, 52, 6)
    ellipse(838, 752, 42, 34, 5)
    # haunches and body, chest out
    ellipse(360, 820, 130, 105, 6)
    ellipse(664, 820, 130, 105, 6)
    ellipse(512, 720, 185, 215, 5)
    ellipse(512, 760, 128, 168, 7)
    # hind paws
    ellipse(340, 918, 105, 44, 5)
    ellipse(684, 918, 105, 44, 5)
    for dx in (-46, 0, 46):
        line(340 + dx, 896, 340 + dx, 926, 7, 6)
        line(684 + dx, 896, 684 + dx, 926, 7, 6)
    # left front leg planted on a torn cushion chunk
    line(438, 720, 420, 900, 74, 5)
    poly([(330, 880), (510, 880), (480, 950), (360, 950)], 2)
    puff(420, 884, 52)
    ellipse(420, 912, 66, 36, 5)
    for dx in (-32, 0, 32):
        line(420 + dx, 894, 420 + dx, 922, 6, 6)
    # right front paw RAISED in oath, held clear of the ear
    line(600, 690, 812, 512, 76, 5)
    ellipse(828, 486, 62, 76, 5)
    for dx, dy in [(-42, -56), (0, -72), (42, -56)]:
        ellipse(828 + dx, 486 + dy, 24, 32, 5)
    ellipse(828, 500, 32, 26, 13)
    for dx, dy in [(-42, -56), (0, -72), (42, -56)]:
        ellipse(828 + dx, 486 + dy, 11, 14, 13)
    # collar
    poly([(398, 596), (626, 596), (606, 646), (418, 646)], 9)
    ellipse(512, 652, 30, 30, 15)
    ellipse(512, 652, 15, 15, 6)
    # ears, long retriever
    ellipse(352, 440, 72, 168, 6)
    ellipse(672, 440, 72, 168, 6)
    ellipse(360, 460, 44, 128, 5)
    ellipse(664, 460, 44, 128, 5)
    # head, chin high
    ellipse(512, 420, 178, 168, 5)
    ellipse(512, 352, 150, 96, 15)
    # muzzle
    ellipse(512, 500, 104, 78, 7)
    ellipse(512, 462, 46, 34, 8)
    ellipse(496, 450, 15, 10, 12)
    line(512, 494, 512, 526, 8, 8)
    # smug smirk: a pleased curve curling up on one side, fluff on the tooth
    for i in range(24):
        t0, t1 = i / 24, (i + 1) / 24
        x0 = 452 + 132 * t0
        x1 = 452 + 132 * t1
        y0 = 528 + 16 * math.sin(t0 * math.pi) - 22 * t0 * t0
        y1 = 528 + 16 * math.sin(t1 * math.pi) - 22 * t1 * t1
        line(int(x0), int(y0), int(x1), int(y1), 9, 8)
    poly([(548, 524), (574, 518), (560, 550)], 12)
    puff(600, 536, 30)
    # torn cushion chunks and a sprung spring flying from the crater
    poly([(196, 300), (268, 268), (292, 330), (224, 362)], 2)
    puff(248, 322, 34)
    poly([(872, 640), (940, 606), (956, 668), (892, 700)], 2)
    puff(918, 656, 32)
    for i in range(5):
        line(150 + i * 26, 470 - (i % 2) * 34, 176 + i * 26,
             470 - ((i + 1) % 2) * 34, 9, 8)
    # extra stuffing spilling over both armrests
    for cx, cy, r in [(150, 500, 66), (240, 800, 78), (800, 810, 74)]:
        puff(cx, cy, r)
    # half-lidded side-eye: looking away from the evidence
    for cx in (442, 582):
        ellipse(cx, 408, 40, 34, 12)
        ellipse(cx + 18, 412, 17, 20, 8)
        ellipse(cx + 24, 404, 6, 7, 12)
        # heavy lid
        poly([(cx - 44, 386), (cx + 44, 386), (cx + 40, 404), (cx - 40, 404)], 5)
        line(cx - 42, 402, cx + 42, 402, 8, 8)
    # raised brow on one side, flat on the other
    line(398, 348, 486, 330, 13, 6)
    line(540, 356, 626, 356, 13, 6)
    # blush of innocence
    ellipse(398, 486, 34, 22, 13)
    ellipse(626, 486, 34, 22, 13)
    # fluff wig perched on top, like a judge
    for cx, cy, r in [(430, 268, 62), (512, 238, 76), (594, 268, 62)]:
        puff(cx, cy, r)
    # flying puffs
    for cx, cy, r in [(180, 360, 46), (850, 340, 52), (120, 560, 40),
                      (912, 560, 44), (300, 180, 36), (760, 150, 34)]:
        puff(cx, cy, r)
    # foreground fluff mountain and paw-print trail to the culprit
    for cx, cy, r in [(150, 960, 92), (330, 982, 80), (700, 982, 84),
                      (880, 958, 94), (512, 992, 78)]:
        puff(cx, cy, r)
    for cx, cy in [(210, 900), (300, 930), (820, 900), (736, 932)]:
        ellipse(cx, cy, 20, 15, 4)
        for dx in (-24, -8, 8, 24):
            ellipse(cx + dx, cy - 20, 7, 9, 4)
    # speech bubble: the denial, huge and readable
    poly([(560, 210), (640, 128), (700, 200)], 12)
    rect(548, 36, 992, 196, 8)
    rect(560, 48, 980, 184, 12)
    text("NEVER", 770, 62, 9, 8)
    text("TOUCHED IT.", 770, 128, 6, 9)

def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W:(y + 1) * W]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    plte = b"".join(bytes(rgb) for rgb in PAL)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 3, 0, 0, 0))
    png += chunk(b"PLTE", plte)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

if __name__ == "__main__":
    draw()
    out_dir = os.environ.get("ENTRY_OUT", "/output")
    os.makedirs(out_dir, exist_ok=True)
    n = write_png(os.path.join(out_dir, "entry.png"))
    print("entry.png", n, "bytes")
