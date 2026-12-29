"""One image: the cat who definitely didn't touch the sofa.

A wide-eyed orange cat sits bolt upright beside a teal sofa, paws neatly
together, halo-level innocence -- while the cushion beside it is shredded:
claw slashes, stuffing bursting out, a cat-shaped dent, orange fur tufts
everywhere and one cushion toppled onto the floor. Pure stdlib PNG,
written to /output/entry.png (MAKEFUN_OUTPUT_DIR honoured), no text.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def box(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    if x1 <= x0:
        return
    row = bytes(c) * (x1 - x0)
    for y in range(max(0, int(y0)), min(H, int(y1))):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def oval(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        box(cx - dx, y, cx + dx + 1, y + 1, c)


def disc(cx, cy, r, c):
    oval(cx, cy, r, r, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            box(xs[i], y, xs[i + 1] + 1, y + 1, c)


def line(x0, y0, x1, y1, c, w=4):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        disc(x, y, w // 2, c)


def rrect(x0, y0, x1, y1, r, c):
    box(x0 + r, y0, x1 - r, y1, c)
    box(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        disc(cx, cy, r, c)


# palette
WALL = (246, 231, 205)
FLOOR = (196, 150, 105)
FLOOR_D = (172, 128, 86)
RUG = (178, 84, 72)
RUG_D = (150, 66, 58)
SOFA = (38, 128, 128)
SOFA_D = (28, 102, 104)
SOFA_L = (62, 156, 154)
STUFF = (250, 244, 224)
CAT = (240, 148, 52)
CAT_D = (214, 116, 36)
CREAM = (255, 240, 214)
PINK = (244, 150, 160)
INK = (40, 34, 30)
WHITE = (255, 255, 255)
GOLD = (250, 204, 64)

# room
box(0, 0, W, 760, WALL)
box(0, 760, W, H, FLOOR)
for x in range(0, W, 128):
    box(x, 760, x + 4, H, FLOOR_D)
oval(512, 905, 470, 105, RUG)
oval(512, 905, 400, 82, RUG_D)
oval(512, 905, 330, 60, RUG)
# picture frame on the wall (a fish, naturally)
rrect(120, 90, 330, 280, 10, (120, 84, 52))
box(140, 110, 310, 260, (214, 236, 240))
oval(215, 185, 55, 26, (90, 170, 200))
poly([(262, 185), (300, 158), (300, 212)], (70, 150, 185))
disc(185, 178, 6, INK)

# sofa: back, arms, seat cushions, legs
box(180, 800, 215, 855, (90, 62, 40))
box(800, 800, 835, 855, (90, 62, 40))
rrect(150, 330, 880, 640, 55, SOFA_D)          # backrest
rrect(175, 355, 505, 600, 40, SOFA)            # left back cushion
rrect(525, 355, 855, 600, 40, SOFA)            # right back cushion
rrect(120, 470, 250, 810, 45, SOFA_D)          # left arm
rrect(790, 470, 920, 810, 45, SOFA_D)          # right arm
rrect(235, 590, 525, 745, 35, SOFA_L)          # left seat cushion (pristine)
rrect(530, 590, 800, 745, 35, SOFA)            # right seat cushion (crime scene)
box(150, 735, 880, 815, SOFA_D)                # base

# the evidence on the right cushion: cat-shaped dent
oval(665, 668, 118, 52, SOFA_D)
oval(665, 662, 100, 42, (24, 88, 90))
# claw slashes with stuffing bursting out
for i, (x, y) in enumerate(((575, 420), (640, 405), (705, 425), (770, 410))):
    for k in range(3):
        line(x + k * 16, y, x + k * 16 - 26, y + 95, STUFF, 9)
        line(x + k * 16, y, x + k * 16 - 26, y + 95, (210, 196, 160), 3)
for (x, y, r) in ((600, 520, 26), (690, 500, 32), (775, 535, 24),
                  (645, 565, 20), (735, 575, 18)):
    # fluffy stuffing: a cluster of small puffs, not one smooth ball
    for (dx, dy, rr) in ((0, 0, r), (-r, r // 3, r * 2 // 3),
                         (r, r // 3, r * 2 // 3), (-r // 2, -r // 2, r // 2),
                         (r // 2, -r // 2, r // 2), (0, r // 2, r * 3 // 4)):
        disc(x + dx, y + dy, rr, STUFF)
    disc(x - r // 3, y - r // 3, r // 3, WHITE)
# slashes on the right arm too
for k in range(3):
    line(845 + k * 18, 520, 825 + k * 18, 610, STUFF, 8)
# orange fur tufts on cushion, sofa and floor
for (x, y) in ((585, 640), (640, 700), (720, 645), (770, 700), (560, 470),
               (820, 660), (470, 880), (620, 905), (760, 875), (880, 920),
               (330, 915), (540, 845)):
    for a in (-0.7, -0.25, 0.2, 0.65):
        line(x, y, x + int(26 * math.sin(a)), y - int(20 * math.cos(a)), CAT, 5)
# toppled cushion on the floor, also shredded
poly([(845, 845), (985, 800), (1005, 905), (870, 950)], SOFA_L)
poly([(865, 850), (970, 818), (985, 895), (885, 928)], SOFA)
for k in range(3):
    line(905 + k * 22, 845, 895 + k * 22, 915, STUFF, 8)
disc(935, 880, 20, STUFF)

# the cat: sitting bolt upright at the left end, halo of innocence
cx, base = 335, 880
oval(cx, base - 8, 130, 26, (140, 96, 64))            # shadow
poly([(cx - 105, base), (cx - 78, base - 235), (cx + 78, base - 235),
      (cx + 105, base)], CAT)                          # body
oval(cx, base - 95, 58, 95, CREAM)                     # chest
for sx in (-62, 62):                                   # haunches
    oval(cx + sx, base - 45, 52, 62, CAT)
for sx in (-30, 30):                                   # front legs, paws together
    rrect(cx + sx - 17, base - 150, cx + sx + 17, base - 12, 16, CAT)
    oval(cx + sx, base - 14, 24, 15, CREAM)
# tail curled neatly around, tip twitching (the only tell)
for t in range(0, 181, 6):
    a = math.radians(t)
    disc(cx + int(128 * math.cos(a)), base - 18 - int(34 * math.sin(a)), 17, CAT_D)
disc(cx + 128, base - 52, 19, CREAM)
# stripes
for i, y in enumerate((base - 205, base - 175, base - 145)):
    line(cx - 70, y, cx - 38, y + 8, CAT_D, 9)
    line(cx + 70, y, cx + 38, y + 8, CAT_D, 9)
# head
hy = base - 320
poly([(cx - 88, hy - 55), (cx - 70, hy - 150), (cx - 18, hy - 88)], CAT)
poly([(cx + 88, hy - 55), (cx + 70, hy - 150), (cx + 18, hy - 88)], CAT)
poly([(cx - 76, hy - 72), (cx - 66, hy - 128), (cx - 34, hy - 88)], PINK)
poly([(cx + 76, hy - 72), (cx + 66, hy - 128), (cx + 34, hy - 88)], PINK)
disc(cx, hy, 96, CAT)
oval(cx, hy + 42, 52, 38, CREAM)                       # muzzle
for dx in (-46, -16, 16, 46):                          # forehead stripes
    line(cx + dx, hy - 92, cx + dx, hy - 62, CAT_D, 8)
# huge innocent eyes, looking up and away from the sofa
for sx in (-42, 42):
    oval(cx + sx, hy - 18, 27, 34, WHITE)
    oval(cx + sx - 7, hy - 30, 15, 21, (52, 120, 70))
    oval(cx + sx - 7, hy - 30, 7, 13, INK)
    disc(cx + sx - 12, hy - 40, 5, WHITE)
    line(cx + sx - 26, hy - 62, cx + sx + 24, hy - 70, CAT_D, 7)  # raised brows
# tiny nose, small o mouth, whiskers
poly([(cx - 11, hy + 30), (cx + 11, hy + 30), (cx, hy + 43)], PINK)
oval(cx, hy + 60, 9, 11, INK)
for s in (-1, 1):
    for dy in (-6, 8, 22):
        line(cx + s * 48, hy + 38 + dy // 2, cx + s * 118, hy + 30 + dy,
             (120, 100, 84), 3)
# halo, slightly tilted, because of course
for t in range(360):
    a = math.radians(t)
    x = cx + int(72 * math.cos(a))
    y = hy - 168 + int(20 * math.sin(a)) + int(10 * math.cos(a))
    disc(x, y, 7, GOLD)


def main():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    try:
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "entry.png"), "wb") as fh:
            fh.write(png)
    except OSError:
        pass
    print(len(png))


if __name__ == "__main__":
    main()
