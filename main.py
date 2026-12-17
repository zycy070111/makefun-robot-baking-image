#!/usr/bin/env python3
"""One Image: A Friendly Robot Trying to Bake Bread.

A tiny, earnest kitchen robot, dusted head to toe in flour, proudly
hoists a hilariously lopsided sourdough loaf that leans like it is
about to slide off the board. Drawn from scratch with flat shapes
into a 1024x1024 PNG using only the standard library, and written
to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
Deterministic: same bytes on every run.
"""
import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * (W * H))

    def span(self, y, x0, x1, c):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1) + 1):
            self.span(y, x0, x1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def ring(self, cx, cy, r, thick, c):
        for y in range(int(cy - r), int(cy + r) + 1):
            t = (y - cy) / r
            if abs(t) > 1:
                continue
            dx = r * math.sqrt(1 - t * t)
            inner = r - thick
            ti = (y - cy) / inner if inner > 0 else 2
            if abs(ti) < 1:
                di = inner * math.sqrt(1 - ti * ti)
                self.span(y, cx - dx, cx - di, c)
                self.span(y, cx + di, cx + dx, c)
            else:
                self.span(y, cx - dx, cx + dx, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, xs[i], xs[i + 1], c)

    def line(self, x0, y0, x1, y1, thick, c):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0)))
        for i in range(n + 1):
            t = i / n
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, c)

    def rrect(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, c)

    def splat(self, cx, cy, r, c):
        # Irregular flour splat: overlapping blobs of shrinking size.
        for dx, dy, rr in ((0, 0, 1.0), (-0.8, 0.3, 0.55), (0.85, 0.25, 0.5),
                           (-0.4, -0.6, 0.45), (0.5, -0.55, 0.4),
                           (0.1, 0.75, 0.45), (-1.3, -0.2, 0.28),
                           (1.35, -0.35, 0.25)):
            self.circle(cx + dx * r, cy + dy * r, rr * r, c)

    def png(self):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
                       for y in range(H))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# Palette: warm bakery cream, teal robot, golden crust.
CREAM = (252, 238, 214)
WALL = (250, 222, 182)
ARCH = (244, 197, 141)
COUNTER = (176, 113, 72)
COUNTER_D = (143, 86, 52)
TEAL = (64, 165, 164)
TEAL_D = (38, 118, 122)
TEAL_L = (140, 216, 208)
FACE = (32, 48, 64)
EYE = (255, 214, 90)
CRUST = (214, 138, 62)
CRUST_D = (172, 98, 40)
CRUMB = (250, 224, 168)
FLOUR = (255, 252, 245)
CHEEK = (250, 150, 130)
RED = (216, 74, 62)
WOOD = (196, 144, 92)
WOOD_D = (158, 108, 62)


def draw():
    cv = Canvas(CREAM)
    # Bakery wall with a big arched window glow behind the robot.
    cv.rect(0, 0, W - 1, 800, WALL)
    cv.ellipse(512, 430, 400, 400, ARCH)
    cv.ellipse(512, 430, 352, 352, CREAM)
    # Bunting flags across the top.
    for i, col in enumerate((RED, TEAL, EYE, CRUST, TEAL_L, RED, EYE)):
        x = 70 + i * 140
        sag = 26 * math.sin(i / 6 * math.pi)
        cv.poly([(x, 40 + sag), (x + 96, 52 + sag), (x + 48, 138 + sag)], col)
    # Counter the robot stands behind.
    cv.rect(0, 800, W - 1, H - 1, COUNTER)
    cv.rect(0, 800, W - 1, 836, COUNTER_D)
    cv.ellipse(512, 812, 330, 26, (198, 132, 84))

    # --- The lopsided loaf, hoisted high and leaning hard right. ---
    # Board first, tilted: left end up, right end dipping.
    cv.poly([(238, 352), (800, 428), (788, 470), (230, 394)], WOOD)
    cv.poly([(238, 352), (800, 428), (796, 446), (234, 370)], WOOD_D)
    # Loaf body: a fat blob whose crown has slumped to one side.
    cv.ellipse(470, 300, 235, 118, CRUST)
    cv.ellipse(640, 322, 150, 96, CRUST)          # the slumped shoulder
    cv.ellipse(430, 262, 180, 84, (228, 158, 80))  # baked highlight
    cv.ellipse(716, 368, 62, 44, CRUST_D)          # drooping tip
    # Scoring slashes, sliding downhill with the lean.
    for i in range(4):
        x = 330 + i * 105
        y = 238 + i * 30
        cv.line(x, y + 34, x + 62, y - 18, 17, CRUMB)
    # One brave flour handprint on the crust.
    cv.splat(560, 330, 30, FLOUR)
    # The slumped shoulder droops right over the board's edge.
    cv.ellipse(742, 420, 44, 58, CRUST)
    cv.ellipse(742, 462, 30, 26, CRUST_D)
    # Proud sparkles around the loaf: it may lean, but it is bread.
    for x, y, r in ((196, 210, 26), (838, 196, 30), (512, 118, 22)):
        cv.poly([(x, y - r), (x + r * 0.3, y - r * 0.3), (x + r, y),
                 (x + r * 0.3, y + r * 0.3), (x, y + r),
                 (x - r * 0.3, y + r * 0.3), (x - r, y),
                 (x - r * 0.3, y - r * 0.3)], EYE)

    # --- Robot arms reaching up to hold the board. ---
    cv.line(392, 640, 300, 430, 52, TEAL_D)
    cv.line(640, 640, 724, 478, 52, TEAL_D)
    cv.circle(296, 414, 40, TEAL)   # hands gripping under the board
    cv.circle(730, 462, 40, TEAL)
    cv.splat(296, 414, 26, FLOUR)
    cv.splat(730, 462, 22, FLOUR)

    # --- Robot body: little teal barrel with an apron. ---
    cv.rrect(372, 600, 652, 880, 70, TEAL)
    cv.rrect(372, 600, 652, 660, 30, TEAL_L)
    cv.poly([(428, 668), (596, 668), (624, 872), (400, 872)], FLOUR)  # apron
    cv.rect(428, 668, 596, 692, (238, 228, 208))
    cv.rrect(462, 756, 562, 838, 18, (240, 231, 212))                  # pocket
    cv.circle(512, 640, 17, EYE)                                       # chest light
    cv.ring(512, 640, 26, 7, TEAL_D)
    # Feet peeking below the counter line.
    cv.ellipse(448, 892, 62, 24, TEAL_D)
    cv.ellipse(584, 892, 62, 24, TEAL_D)

    # --- Head: dome, ear caps, antenna with a proud red bulb. ---
    cv.line(512, 470, 512, 402, 16, TEAL_D)
    cv.circle(512, 388, 30, RED)
    cv.circle(500, 376, 10, (255, 170, 155))
    cv.rrect(356, 470, 668, 640, 84, TEAL)
    cv.circle(356, 556, 42, TEAL_D)
    cv.circle(668, 556, 42, TEAL_D)
    cv.circle(356, 556, 20, EYE)
    cv.circle(668, 556, 20, EYE)
    cv.rrect(396, 502, 628, 616, 56, FACE)
    # Eyes gazing up at the loaf, wide with pride.
    cv.ellipse(466, 548, 34, 42, EYE)
    cv.ellipse(562, 548, 34, 42, EYE)
    cv.circle(466, 530, 15, FACE)
    cv.circle(562, 530, 15, FACE)
    cv.circle(460, 522, 6, FLOUR)
    cv.circle(556, 522, 6, FLOUR)
    # Open, delighted smile.
    cv.ellipse(514, 592, 30, 20, FLOUR)
    cv.rect(484, 572, 544, 592, FACE)
    cv.ellipse(514, 596, 17, 10, RED)
    # Rosy cheeks.
    cv.ellipse(424, 590, 24, 14, CHEEK)
    cv.ellipse(606, 590, 24, 14, CHEEK)

    # --- Flour everywhere: the battle was lost, the bread was won. ---
    cv.splat(430, 486, 34, FLOUR)    # across the dome
    cv.splat(596, 478, 24, FLOUR)
    cv.splat(512, 396, 16, FLOUR)    # on the antenna bulb
    cv.splat(404, 700, 30, FLOUR)    # body
    cv.splat(626, 742, 26, FLOUR)
    cv.splat(512, 820, 34, (255, 255, 255))
    for x, y, r in ((210, 640, 12), (812, 600, 14), (168, 470, 10),
                    (858, 440, 11), (262, 250, 9), (780, 240, 10),
                    (512, 170, 8), (120, 760, 13), (904, 730, 12)):
        cv.splat(x, y, r, FLOUR)     # drifting flour puffs

    # Flour sack slumped on the counter, still spilling.
    cv.poly([(96, 800), (128, 688), (238, 688), (262, 800)], (232, 205, 164))
    cv.ellipse(183, 692, 58, 20, FLOUR)
    cv.splat(183, 806, 40, FLOUR)
    cv.rrect(146, 726, 222, 776, 10, RED)
    cv.ellipse(184, 751, 22, 15, CRUMB)   # tiny loaf logo on the sack
    # Rolling pin resting on the right.
    cv.line(742, 792, 916, 760, 40, WOOD)
    cv.line(716, 797, 748, 791, 20, WOOD_D)
    cv.line(910, 761, 944, 755, 20, WOOD_D)
    cv.splat(830, 812, 30, FLOUR)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = draw().png()
    assert len(data) <= 1024 * 1024, "entry.png must stay under 1 MiB"
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
