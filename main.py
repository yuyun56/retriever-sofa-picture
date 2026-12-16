#!/usr/bin/env python3
"""Deny Everything: golden retriever on an exploded sofa cushion.

Writes /output/entry.png (or ENTRY_OUTPUT): one 1024x1024 editorial
cartoon drawn procedurally with only the Python standard library.
The joke is carried by the picture alone: the centre cushion has
burst along its seam, white fluff drifts over the sofa, the floor
and the dog itself, and the golden retriever sits proudly in the
middle of the wreckage wearing the calm, slightly-too-innocent face
of a dog who is certain nothing happened.
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
PIX = bytearray(W * H * 3)

INK = (58, 42, 34)
WALL = (246, 231, 205)
WALL_LOW = (238, 214, 178)
FLOOR = (176, 124, 84)
FLOOR_DARK = (150, 102, 66)
SOFA = (43, 117, 118)
SOFA_DARK = (31, 92, 96)
SOFA_LIGHT = (66, 143, 142)
CUSHION = (238, 183, 92)
CUSHION_DARK = (214, 154, 66)
FLUFF = (255, 252, 244)
FLUFF_SHADE = (226, 220, 205)
GOLD = (226, 164, 76)
GOLD_DARK = (196, 132, 52)
GOLD_LIGHT = (246, 204, 130)
CREAM = (252, 238, 205)
PINK = (232, 130, 130)


def put(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            PIX[i], PIX[i + 1], PIX[i + 2] = color
        else:
            PIX[i] = int(PIX[i] * (1 - alpha) + color[0] * alpha)
            PIX[i + 1] = int(PIX[i + 1] * (1 - alpha) + color[1] * alpha)
            PIX[i + 2] = int(PIX[i + 2] * (1 - alpha) + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
        for x in range(max(0, int(x0)), min(W, int(x1) + 1)):
            put(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0, rot=0.0, outline=None):
    reach = int(max(rx, ry)) + 3
    cr, sr = math.cos(rot), math.sin(rot)
    for y in range(int(cy) - reach, int(cy) + reach + 1):
        for x in range(int(cx) - reach, int(cx) + reach + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = u * u + v * v
            if d <= 1.0:
                if outline and d > 0.86:
                    put(x, y, outline, alpha)
                else:
                    put(x, y, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0, outline=None):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            qx = max(x0 + r - x, 0, x - (x1 - r))
            qy = max(y0 + r - y, 0, y - (y1 - r))
            if qx * qx + qy * qy <= r * r:
                edge = (x - x0 < 5 or x1 - x < 5 or y - y0 < 5
                        or y1 - y < 5)
                put(x, y, outline if (outline and edge) else color, alpha)


def capsule(x1, y1, x2, y2, width, color, alpha=1.0):
    reach = int(width / 2) + 2
    lo_x, hi_x = int(min(x1, x2)) - reach, int(max(x1, x2)) + reach
    lo_y, hi_y = int(min(y1, y2)) - reach, int(max(y1, y2)) + reach
    vx, vy = x2 - x1, y2 - y1
    length2 = vx * vx + vy * vy or 1
    for y in range(lo_y, hi_y + 1):
        for x in range(lo_x, hi_x + 1):
            t = max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / length2))
            dx, dy = x - (x1 + t * vx), y - (y1 + t * vy)
            if dx * dx + dy * dy <= (width / 2) ** 2:
                put(x, y, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                put(x, y, color, alpha)


def puff(cx, cy, r, rng):
    """One cloud of cushion stuffing: shaded base, bright lobes."""
    ellipse(cx, cy + r * 0.18, r, r * 0.62, FLUFF_SHADE)
    for _ in range(6):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0, r * 0.55)
        lr = r * rng.uniform(0.38, 0.62)
        ellipse(cx + d * math.cos(a), cy + d * math.sin(a) * 0.6,
                lr, lr * 0.8, FLUFF)


def draw_room():
    rect(0, 0, W - 1, 760, WALL)
    rect(0, 690, W - 1, 760, WALL_LOW)
    rect(0, 752, W - 1, 764, (210, 180, 140))
    rect(0, 764, W - 1, H - 1, FLOOR)
    for i, y in enumerate(range(800, H, 52)):
        rect(0, y, W - 1, y + 4, FLOOR_DARK)
        for x in range((i * 173) % 340, W, 340):
            rect(x, y - 48, x + 4, y, FLOOR_DARK)
    # a framed picture, knocked crooked by the blast
    polygon([(120, 92), (330, 118), (318, 272), (108, 246)], INK)
    polygon([(134, 108), (314, 130), (304, 256), (124, 234)], (250, 244, 224))
    ellipse(218, 178, 58, 40, (240, 190, 90))
    ellipse(218, 150, 26, 24, (240, 190, 90))
    # rug
    ellipse(512, 920, 430, 92, (168, 74, 74))
    ellipse(512, 920, 392, 78, (186, 92, 88))
    ellipse(512, 920, 330, 60, (198, 112, 104))


def draw_sofa(rng):
    ellipse(512, 812, 440, 46, (0, 0, 0), alpha=0.16)
    # back and arms
    rrect(118, 318, 906, 646, 64, SOFA, outline=SOFA_DARK)
    rrect(150, 348, 874, 560, 48, SOFA_LIGHT)
    for x in (286, 512, 738):
        capsule(x, 356, x, 548, 7, SOFA_DARK, alpha=0.55)
    rrect(84, 470, 232, 762, 58, SOFA, outline=SOFA_DARK)
    rrect(792, 470, 940, 762, 58, SOFA, outline=SOFA_DARK)
    ellipse(158, 478, 74, 40, SOFA_LIGHT)
    ellipse(866, 478, 74, 40, SOFA_LIGHT)
    # base and feet
    rrect(118, 640, 906, 790, 36, SOFA_DARK)
    rect(170, 786, 206, 830, INK)
    rect(818, 786, 854, 830, INK)
    # intact side cushions
    rrect(196, 548, 392, 690, 34, CUSHION, outline=CUSHION_DARK)
    rrect(632, 548, 828, 690, 34, CUSHION, outline=CUSHION_DARK)
    ellipse(294, 592, 74, 26, (246, 204, 130), alpha=0.7)
    ellipse(730, 592, 74, 26, (246, 204, 130), alpha=0.7)
    # the exploded centre cushion: torn shell, dark cavity, burst seam
    rrect(372, 566, 652, 706, 34, CUSHION_DARK)
    polygon([(392, 690), (420, 596), (470, 640), (512, 584),
             (556, 640), (604, 596), (632, 690)], (120, 84, 40))
    for x, y in ((420, 596), (512, 584), (604, 596)):
        capsule(x, y, x - 26, y - 44, 10, CUSHION)
        capsule(x, y, x + 26, y - 44, 10, CUSHION)
    puff(452, 636, 66, rng)
    puff(578, 636, 66, rng)
    puff(512, 664, 78, rng)


def draw_dog(rng):
    # tail wagging out to the right, with motion arcs
    capsule(636, 646, 742, 560, 54, GOLD_DARK)
    capsule(636, 646, 736, 566, 38, GOLD)
    ellipse(748, 556, 40, 30, GOLD_LIGHT, rot=-0.7)
    for r in (86, 118):
        for a_deg in range(-58, 30, 4):
            a = math.radians(a_deg)
            put(int(660 + r * math.cos(a)), int(620 + r * math.sin(a)), INK)
            put(int(660 + r * math.cos(a)) + 1,
                int(620 + r * math.sin(a)), INK)
    # haunches and body, planted proudly in the wreckage
    ellipse(398, 668, 92, 76, GOLD_DARK, outline=INK)
    ellipse(626, 668, 92, 76, GOLD_DARK, outline=INK)
    ellipse(512, 566, 156, 178, GOLD, outline=INK)
    ellipse(512, 606, 104, 132, GOLD_LIGHT)
    ellipse(512, 640, 76, 96, CREAM)
    # front legs straight down, paws side by side like a statue
    capsule(452, 610, 446, 724, 56, GOLD)
    capsule(572, 610, 578, 724, 56, GOLD)
    capsule(452, 610, 446, 724, 56, GOLD)
    ellipse(444, 736, 46, 26, GOLD_LIGHT, outline=INK)
    ellipse(580, 736, 46, 26, GOLD_LIGHT, outline=INK)
    for x in (428, 446, 564, 582):
        capsule(x, 722, x, 744, 5, INK)
    # ears: long, floppy, darker than the face
    ellipse(398, 352, 52, 118, GOLD_DARK, rot=0.28, outline=INK)
    ellipse(626, 352, 52, 118, GOLD_DARK, rot=-0.28, outline=INK)
    ellipse(404, 366, 30, 84, (172, 108, 44), rot=0.28)
    ellipse(620, 366, 30, 84, (172, 108, 44), rot=-0.28)
    # head held high
    ellipse(512, 336, 126, 116, GOLD, outline=INK)
    ellipse(512, 292, 92, 62, GOLD_LIGHT, alpha=0.65)
    # muzzle and nose
    ellipse(512, 396, 72, 52, CREAM, outline=INK)
    ellipse(512, 372, 30, 21, (44, 32, 30))
    ellipse(502, 365, 10, 6, (120, 100, 96))
    capsule(512, 392, 512, 412, 6, INK)
    # small, satisfied, utterly innocent smile
    for a_deg in range(18, 164, 3):
        a = math.radians(a_deg)
        x = int(512 + 34 * math.cos(a))
        y = int(408 + 20 * math.sin(a))
        capsule(x, y, x + 3, y + 2, 6, INK)
    # eyes looking up and away: who, me?
    for cx in (458, 566):
        ellipse(cx, 322, 27, 30, (255, 255, 255), outline=INK)
        ellipse(cx - 9, 310, 13, 15, (44, 32, 30))
        ellipse(cx - 13, 304, 5, 5, (255, 255, 255))
    # raised brows, the picture of innocence
    capsule(428, 272, 486, 260, 10, GOLD_DARK)
    capsule(538, 260, 596, 272, 10, GOLD_DARK)
    # blush of a job well done
    ellipse(420, 384, 26, 15, PINK, alpha=0.55)
    ellipse(604, 384, 26, 15, PINK, alpha=0.55)
    # fluff stuck to the culprit: head tuft and one piece on the nose
    puff(512, 216, 40, rng)
    puff(548, 360, 17, rng)


def draw_fluff_storm(rng):
    # The burst itself must read around the dog, not hide behind it:
    # torn cushion flaps flop out on both sides of the haunches, with
    # ripped seam stitching, and stuffing spills over the seat front.
    for sign, cx in ((-1, 356), (1, 668)):
        polygon([(cx, 586), (cx + sign * 96, 624), (cx + sign * 78, 700),
                 (cx + sign * 10, 716), (cx - sign * 22, 648)],
                CUSHION_DARK)
        polygon([(cx, 596), (cx + sign * 82, 630), (cx + sign * 66, 690),
                 (cx + sign * 8, 702), (cx - sign * 14, 646)], CUSHION)
        for i in range(5):
            x = cx + sign * (12 + i * 15)
            capsule(x, 612 + i * 16, x + sign * 10, 622 + i * 16, 5, INK)
        puff(cx + sign * 44, 664, 44, rng)
    puff(512, 762, 58, rng)
    puff(428, 748, 42, rng)
    puff(596, 748, 42, rng)
    # drifts on the sofa arms and back
    for cx, cy, r in ((158, 452, 46), (866, 452, 46), (250, 540, 40),
                      (774, 540, 40), (330, 700, 52), (694, 700, 52)):
        puff(cx, cy, r, rng)
    # airborne pieces still settling
    for _ in range(46):
        cx = rng.uniform(90, 934)
        cy = rng.uniform(120, 620)
        if 380 < cx < 644 and 200 < cy < 470:
            continue  # keep the face clear
        puff(cx, cy, rng.uniform(10, 30), rng)
    # drifts across the rug and floor
    for _ in range(30):
        cx = rng.uniform(70, 954)
        cy = rng.uniform(790, 985)
        puff(cx, cy, rng.uniform(20, 52), rng)
    puff(300, 838, 64, rng)
    puff(724, 838, 64, rng)
    puff(512, 884, 72, rng)


def render():
    rng = random.Random(20261218)
    draw_room()
    draw_sofa(rng)
    draw_dog(rng)
    draw_fluff_storm(rng)
    raw = b"".join(b"\x00" + bytes(PIX[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    if len(png) > 1_048_576:
        raise ValueError("PNG over the 1 MiB gate: %d bytes" % len(png))
    return png


def main():
    png = render()
    out_path = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(png)
    print("Wrote %dx%d PNG, %d bytes, to %s" % (W, H, len(png), out_path))


if __name__ == "__main__":
    main()
