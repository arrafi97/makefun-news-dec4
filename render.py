#!/usr/bin/env python3
"""Final renderer for the News Image 4 Dec 2026 entry (this session).

Layout: broadsheet DNA of the live top-10 (Concept B, won the head-to-head):
masthead + KPI strip + 3 hero cards + 10 medium cards + map + ALSO 19
= 32 stories, 12 regions. 1024x1024, target PNG <= 250 KB.
All facts from hidden_files/news04dec-facts/FACTS.md Run 7 (UTC day closed).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.dirname(os.path.abspath(__file__))

PAPER = (248, 244, 233)
PAPER2 = (242, 236, 220)
NAVY = (14, 42, 71)
INK = (26, 26, 26)
MUTED = (96, 96, 96)
LINE = (206, 198, 180)
RED = (178, 34, 28)
RED_DK = (140, 22, 18)
GREEN = (28, 110, 66)
AMBER = (166, 110, 10)
BLUE = (28, 76, 160)
CARD = (255, 255, 255)
SKY_DAY = (168, 205, 225)

FDIR = "/usr/share/fonts/truetype/dejavu"
def F(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)

SERIF_B = lambda s: F("DejaVuSerif-Bold.ttf", s)
SERIF_I = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", s)
SANS_B = lambda s: F("DejaVuSans-Bold.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)
SANS_I = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf", s)

BOXES = []

def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def text(draw, xy, s, font, fill=INK, anchor="la", track=True, max_w=None):
    x, y = xy
    if max_w is not None:
        lines = wrap(draw, s, font, max_w)
        lh = int(font.size * 1.18)
        for ln in lines:
            draw.text((x, y), ln, font=font, fill=fill, anchor=anchor)
            if track:
                w = draw.textlength(ln, font=font)
                BOXES.append((x, y, x + w, y + font.size, ln[:24]))
            y += lh
        return y
    draw.text((x, y), s, font=font, fill=fill, anchor=anchor)
    if track:
        w = draw.textlength(s, font=font)
        BOXES.append((x, y, x + w, y + font.size, s[:24]))
    return y + int(font.size * 1.18)

def text_c(draw, cx, y, s, font, fill=INK, track=True):
    draw.text((cx, y), s, font=font, fill=fill, anchor="ma")
    if track:
        w = draw.textlength(s, font=font)
        BOXES.append((cx - w / 2, y, cx + w / 2, y + font.size, s[:24]))
    return y + int(font.size * 1.18)

def text_r(draw, x, y, s, font, fill=INK, track=True):
    draw.text((x, y), s, font=font, fill=fill, anchor="ra")
    if track:
        w = draw.textlength(s, font=font)
        BOXES.append((x - w, y, x, y + font.size, s[:24]))
    return y + int(font.size * 1.18)

def tag(draw, x, y, label, color, font=None):
    f = font or SANS_B(9)
    w = int(draw.textlength(label, font=f)) + 12
    h = 15
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=color)
    draw.text((x + 6, y + 2), label, font=f, fill=(255, 255, 255))
    BOXES.append((x, y, x + w, y + h, "TAG:" + label))
    return w

TAG_COLORS = {"CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": RED, "OFFICIAL": BLUE}

def sky(d, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)

def buildings(d, x, y, w, h, base_y, color, seed=7):
    import random
    rnd = random.Random(seed)
    bx = x
    while bx < x + w - 8:
        bw = rnd.randint(14, 30)
        bh = rnd.randint(int(h * 0.35), int(h * 0.9))
        d.rectangle([bx, base_y - bh, bx + bw, base_y], fill=color)
        for wy in range(base_y - bh + 5, base_y - 4, 9):
            for wx in range(bx + 3, bx + bw - 3, 7):
                if rnd.random() < 0.55:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=(255, 214, 130))
        bx += bw + 3

def candles(d, x, y, w, h, n=7):
    import random
    rnd = random.Random(11)
    for i in range(n):
        cx = x + 8 + i * (w - 16) // max(n - 1, 1)
        ch = rnd.randint(14, 26)
        d.rectangle([cx - 3, y + h - ch - 8, cx + 3, y + h - 8], fill=(240, 235, 220))
        d.ellipse([cx - 3, y + h - ch - 14, cx + 3, y + h - ch - 8], fill=(255, 180, 40))
        d.ellipse([cx - 1, y + h - ch - 12, cx + 1, y + h - ch - 10], fill=(255, 240, 180))

def flame(d, cx, cy, s):
    d.polygon([(cx - s, cy + s), (cx, cy - s * 1.6), (cx + s, cy + s)], fill=(255, 140, 30))
    d.polygon([(cx - s * 0.55, cy + s * 0.7), (cx, cy - s * 0.9), (cx + s * 0.55, cy + s * 0.7)], fill=(255, 210, 80))

def chart_candles(d, x, y, w, h, closes, up_col=(30, 140, 80), dn_col=(200, 40, 30)):
    n = len(closes)
    cw = w / n
    lo, hi = min(closes), max(closes)
    span = max(hi - lo, 1)
    prev = None
    for i, c in enumerate(closes):
        px = x + i * cw + cw * 0.18
        pw = cw * 0.64
        o = prev if prev is not None else c * 1.01
        col = up_col if c >= o else dn_col
        yo = y + (hi - o) / span * h
        yc = y + (hi - c) / span * h
        top, bot = min(yo, yc), max(yo, yc)
        d.line([(px + pw / 2, y + (hi - max(o, c)) / span * h - 3),
                (px + pw / 2, y + (hi - min(o, c)) / span * h + 3)], fill=col, width=1)
        d.rectangle([px, top, px + pw, max(bot, top + 2)], fill=col)
        prev = c

def scene(d, key, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PAPER2)
    if key == "kyiv":
        sky(d, x, y, w, h, (24, 38, 68), (70, 60, 80))
        d.ellipse([x + w - 26, y + 8, x + w - 8, y + 26], fill=(235, 225, 190))
        # golden church dome (St Sophia silhouette) at left
        dx, dy = x + int(w * 0.16), y + int(h * 0.55)
        d.rectangle([dx - 8, dy, dx + 8, y + h], fill=(30, 45, 70))
        d.ellipse([dx - 12, dy - 18, dx + 12, dy + 2], fill=(230, 180, 60))
        d.line([(dx, dy - 26), (dx, dy - 18)], fill=(230, 180, 60), width=2)
        buildings(d, x, y, w, h, y + h, (12, 20, 36), seed=5)
        sx, sy = x + int(w * 0.62), y + int(h * 0.42)
        d.ellipse([sx - 26, sy - 18, sx + 26, sy + 18], fill=(255, 150, 40))
        flame(d, sx, sy, 12)
        flame(d, sx + 18, sy + 6, 8)
        for i, r in enumerate([8, 12, 16]):
            d.ellipse([sx - r + i * 5, sy - 30 - i * 7, sx + r + i * 5, sy - 16 - i * 7],
                      fill=(170, 170, 170))
        candles(d, x + 6, y + h - 30, w - 12, 26, n=6)
    elif key == "papua":
        sky(d, x, y, w, h, (120, 180, 200), (220, 220, 190))
        d.polygon([(x, y + h), (x + w * 0.3, y + h * 0.35), (x + w * 0.6, y + h),
                   (x + w * 0.75, y + h * 0.5), (x + w, y + h)], fill=(60, 120, 70))
        d.polygon([(x, y + h), (x + w * 0.2, y + h * 0.6), (x + w * 0.45, y + h)], fill=(40, 95, 55))
        for i, bx in enumerate([0.12, 0.32, 0.52, 0.72]):
            hx = x + int(w * bx)
            d.rectangle([hx, y + h - 26, hx + 18, y + h - 8], fill=(120, 70, 50))
            d.polygon([(hx, y + h - 26), (hx + 9, y + h - 34), (hx + 18, y + h - 26)], fill=(90, 50, 40))
            d.ellipse([hx + 2, y + h - 56, hx + 14, y + h - 40], fill=(190, 190, 190))
    elif key == "jobs":
        sky(d, x, y, w, h, (200, 220, 235), (240, 240, 235))
        d.rectangle([x + int(w * 0.08), y + int(h * 0.25), x + int(w * 0.42), y + h], fill=(60, 80, 110))
        for r in range(4):
            for c in range(3):
                d.rectangle([x + int(w * 0.12) + c * 16, y + int(h * 0.3) + r * 16,
                             x + int(w * 0.12) + c * 16 + 9, y + int(h * 0.3) + r * 16 + 9],
                            fill=(220, 225, 235))
        ax, ay = x + int(w * 0.62), y + int(h * 0.2)
        d.line([(ax, ay), (ax + 44, ay + 40)], fill=RED, width=5)
        d.polygon([(ax + 44, ay + 40), (ax + 30, ay + 40), (ax + 44, ay + 26)], fill=RED)
        d.polygon([(ax + 44, ay + 40), (ax + 44, ay + 26), (ax + 58, ay + 40)], fill=RED)
        d.rectangle([x + int(w * 0.55), y + h - 22, x + w - 6, y + h - 6], fill=(40, 40, 40))
        d.text((x + int(w * 0.55) + 4, y + h - 20), "PAYROLLS", font=SANS_B(8), fill=(255, 255, 255))
    elif key == "btc":
        d.rectangle([x, y, x + w, y + h], fill=(16, 28, 46))
        chart_candles(d, x + 6, y + 10, w - 12, h - 30,
                      [52, 54, 53, 55, 51, 50, 52, 49, 48, 48.3])
        d.line([(x + 4, y + 12), (x + w - 4, y + 12)], fill=(255, 255, 255), width=1)
        d.text((x + w - 52, y + h - 16), "$50,000", font=SANS_B(9), fill=(255, 210, 90))
    elif key == "nvidia":
        sky(d, x, y, w, h, (210, 225, 235), (240, 240, 240))
        cx, cy, s = x + w // 2, y + h // 2 + 4, min(w, h) // 3
        for k in range(-2, 3):
            d.line([(cx + k * 8, cy - s - 8), (cx + k * 8, cy - s)], fill=(40, 40, 40), width=2)
            d.line([(cx + k * 8, cy + s), (cx + k * 8, cy + s + 8)], fill=(40, 40, 40), width=2)
            d.line([(cx - s - 8, cy + k * 8), (cx - s, cy + k * 8)], fill=(40, 40, 40), width=2)
            d.line([(cx + s, cy + k * 8), (cx + s + 8, cy + k * 8)], fill=(40, 40, 40), width=2)
        d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=(20, 90, 50))
        d.rectangle([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2], fill=(120, 200, 140))
        d.line([(x + 6, y + 12), (x + w - 6, y + h - 14)], fill=RED, width=4)
    elif key == "gonzalez":
        sky(d, x, y, w, h, (140, 190, 220), (230, 235, 240))
        px, py = x + w // 2, y + int(h * 0.42)
        d.ellipse([px - 34, py - 7, px + 34, py + 7], fill=(240, 240, 240))
        d.polygon([(px + 10, py - 6), (px + 30, py - 22), (px + 36, py - 6)], fill=(200, 200, 200))
        d.polygon([(px - 30, py + 2), (px - 44, py + 12), (px - 34, py + 8)], fill=(200, 200, 200))
        for i, fx in enumerate([0.1, 0.3, 0.5, 0.7, 0.88]):
            hx = x + int(w * fx)
            d.rectangle([hx, y + h - 34, hx + 5, y + h - 8], fill=(60, 60, 90))
            d.ellipse([hx - 1, y + h - 42, hx + 6, y + h - 34], fill=(220, 190, 160))
            d.rectangle([hx - 8, y + h - 52, hx + 2, y + h - 40], fill=(255, 205, 0))
            d.rectangle([hx - 8, y + h - 48, hx + 2, y + h - 44], fill=(0, 60, 180))
            d.rectangle([hx - 8, y + h - 44, hx + 2, y + h - 40], fill=(200, 30, 30))
    elif key == "sarov":
        sky(d, x, y, w, h, (90, 90, 95), (170, 165, 155))
        d.rectangle([x + 8, y + int(h * 0.45), x + w - 8, y + h - 6], fill=(70, 75, 85))
        d.rectangle([x + int(w * 0.15), y + int(h * 0.2), x + int(w * 0.25), y + int(h * 0.45)], fill=(90, 95, 105))
        d.rectangle([x + int(w * 0.6), y + int(h * 0.3), x + int(w * 0.7), y + int(h * 0.45)], fill=(90, 95, 105))
        flame(d, x + int(w * 0.5), y + int(h * 0.42), 14)
        flame(d, x + int(w * 0.68), y + int(h * 0.5), 8)
        d.ellipse([x + int(w * 0.3), y + 6, x + int(w * 0.45), y + 22], outline=(90, 90, 90), width=2)
    elif key == "drones":
        sky(d, x, y, w, h, (150, 180, 205), (215, 225, 235))
        d.rectangle([x, y + int(h * 0.68), x + w, y + h], fill=(30, 90, 130))
        sx, sy = x + int(w * 0.2), y + int(h * 0.62)
        d.polygon([(sx, sy), (sx + 70, sy), (sx + 60, sy + 14), (sx + 8, sy + 14)], fill=(90, 40, 30))
        d.rectangle([sx + 22, sy - 12, sx + 46, sy], fill=(200, 200, 200))
        dx, dy = x + int(w * 0.68), y + int(h * 0.3)
        d.ellipse([dx - 12, dy - 5, dx + 12, dy + 5], fill=(40, 40, 40))
        d.line([(dx - 22, dy - 8), (dx + 22, dy - 8)], fill=(40, 40, 40), width=2)
        d.ellipse([dx - 26, dy - 11, dx - 18, dy - 5], outline=(40, 40, 40), width=2)
        d.ellipse([dx + 18, dy - 11, dx + 26, dy - 5], outline=(40, 40, 40), width=2)
        d.line([(dx - 8, dy + 5), (dx + 2, sy - 2)], fill=RED, width=2)
    elif key == "huang":
        sky(d, x, y, w, h, (200, 210, 225), (240, 240, 240))
        d.rectangle([x + 6, y + int(h * 0.62), x + w - 6, y + h - 6], fill=(110, 70, 40))
        d.rectangle([x + int(w * 0.36), y + int(h * 0.34), x + int(w * 0.64), y + int(h * 0.62)], fill=(30, 30, 30))
        d.ellipse([x + int(w * 0.40), y + int(h * 0.16), x + int(w * 0.60), y + int(h * 0.36)], fill=(220, 190, 160))
        d.line([(x + int(w * 0.26), y + int(h * 0.62)), (x + int(w * 0.34), y + int(h * 0.38))], fill=(40, 40, 40), width=3)
        d.ellipse([x + int(w * 0.30), y + int(h * 0.33), x + int(w * 0.38), y + int(h * 0.41)], fill=(40, 40, 40))
        d.rectangle([x + w - 42, y + 6, x + w - 8, y + 30], fill=(20, 90, 50))
        d.text((x + w - 38, y + 10), "AI", font=SANS_B(11), fill=(255, 255, 255))
        d.rectangle([x + int(w * 0.42), y + int(h * 0.70), x + int(w * 0.58), y + int(h * 0.82)], fill=(240, 240, 220))
        d.text((x + int(w * 0.44), y + int(h * 0.72)), "SENATE", font=SANS_B(7), fill=(60, 60, 60))
    elif key == "woolworths":
        sky(d, x, y, w, h, (190, 215, 230), (240, 240, 235))
        d.rectangle([x + 8, y + int(h * 0.35), x + w - 8, y + h - 6], fill=(30, 120, 60))
        d.rectangle([x + 8, y + int(h * 0.35), x + w - 8, y + int(h * 0.42)], fill=(240, 240, 240))
        d.text((x + 14, y + int(h * 0.36)), "FRESH FOOD", font=SANS_B(9), fill=(30, 120, 60))
        for i in range(3):
            d.rectangle([x + 16 + i * 26, y + int(h * 0.55), x + 34 + i * 26, y + h - 12], fill=(255, 255, 255))
        cx, cy = x + int(w * 0.78), y + int(h * 0.62)
        d.polygon([(cx - 12, cy - 12), (cx + 12, cy - 12), (cx + 12, cy + 2), (cx, cy + 14), (cx - 12, cy + 2)], fill=(255, 200, 40))
        d.line([(cx - 4, cy - 10), (cx + 2, cy - 2), (cx - 3, cy + 4), (cx + 5, cy + 10)], fill=RED, width=2)
    elif key == "gaza":
        sky(d, x, y, w, h, (220, 200, 160), (240, 225, 200))
        for i, tx in enumerate([0.08, 0.3, 0.52, 0.74]):
            hx = x + int(w * tx)
            d.polygon([(hx, y + h - 8), (hx + 12, y + h - 30), (hx + 26, y + h - 8)], fill=(235, 230, 210))
            d.polygon([(hx, y + h - 8), (hx + 12, y + h - 30), (hx + 14, y + h - 8)], fill=(200, 190, 165))
        d.rectangle([x + int(w * 0.42), y + int(h * 0.55), x + int(w * 0.62), y + h - 8], fill=(255, 255, 255))
        d.rectangle([x + int(w * 0.5) - 2, y + int(h * 0.62), x + int(w * 0.5) + 8, y + int(h * 0.72)], fill=RED)
        d.rectangle([x + int(w * 0.5) + 1, y + int(h * 0.65), x + int(w * 0.5) + 5, y + int(h * 0.69)], fill=(255, 255, 255))
        d.rectangle([x + int(w * 0.5) - 2, y + int(h * 0.62), x + int(w * 0.5) + 8, y + int(h * 0.72)], outline=RED, width=1)
    elif key == "italy":
        sky(d, x, y, w, h, (170, 200, 225), (235, 235, 230))
        tx, ty = x + 8, y + int(h * 0.45)
        d.rectangle([tx, ty, tx + 64, ty + 26], fill=(200, 30, 30))
        d.rectangle([tx + 64, ty + 6, tx + 88, ty + 26], fill=(180, 25, 25))
        for i in range(4):
            d.rectangle([tx + 6 + i * 14, ty + 6, tx + 16 + i * 14, ty + 16], fill=(200, 225, 240))
        d.ellipse([tx + 10, ty + 26, tx + 20, ty + 36], fill=(30, 30, 30))
        d.ellipse([tx + 66, ty + 26, tx + 76, ty + 36], fill=(30, 30, 30))
        d.line([(x, ty + 36), (x + w, ty + 36)], fill=(60, 60, 60), width=2)
        sx = x + w - 26
        d.rectangle([sx, y + 10, sx + 18, y + 34], fill=(255, 255, 255), outline=INK)
        d.text((sx + 4, y + 16), "24h", font=SANS_B(10), fill=RED)
        d.line([(sx + 9, y + 34), (sx + 9, y + h - 8)], fill=(60, 60, 60), width=2)
    elif key == "gambia":
        sky(d, x, y, w, h, (150, 200, 170), (235, 235, 220))
        bx, by = x + int(w * 0.2), y + int(h * 0.5)
        d.rectangle([bx, by, bx + 34, by + 26], fill=(40, 90, 160))
        d.rectangle([bx + 6, by - 8, bx + 28, by], fill=(30, 70, 130))
        d.line([(bx + 12, by - 16), (bx + 22, by - 8)], fill=(30, 30, 30), width=2)
        dx = x + int(w * 0.62)
        d.ellipse([dx, y + int(h * 0.55), dx + 26, y + int(h * 0.62)], fill=(200, 120, 40))
        d.rectangle([dx, y + int(h * 0.58), dx + 26, y + h - 10], fill=(150, 80, 30))
        d.ellipse([dx, y + h - 14, dx + 26, y + h - 7], fill=(200, 120, 40))
    else:
        sky(d, x, y, w, h, SKY_DAY, (240, 240, 235))
        d.ellipse([x + w - 24, y + 8, x + w - 8, y + 24], fill=(255, 210, 90))
        buildings(d, x, y, w, h, y + h, (70, 90, 120), seed=3)

# --- world map (simplified equirectangular continents, own schematic) ---
NA = [(-168,66),(-140,70),(-125,72),(-110,73),(-95,80),(-85,80),(-80,73),(-75,72),(-65,60),(-55,52),(-60,45),(-70,42),(-75,35),(-80,32),(-85,30),(-90,21),(-95,19),(-100,16),(-105,20),(-110,23),(-115,28),(-120,34),(-125,40),(-130,50),(-140,60),(-155,58),(-165,60)]
SA = [(-80,10),(-75,11),(-70,12),(-60,8),(-50,4),(-50,0),(-45,-5),(-35,-8),(-40,-20),(-48,-28),(-55,-35),(-65,-40),(-70,-50),(-73,-53),(-70,-45),(-72,-35),(-70,-20),(-75,-15),(-80,-5)]
AF = [(-17,15),(-10,30),(0,35),(10,37),(20,32),(30,31),(35,28),(40,15),(48,11),(51,10),(45,0),(40,-10),(35,-20),(30,-28),(20,-35),(15,-30),(12,-18),(9,-1),(4,6),(-8,4),(-15,10)]
EU = [(-10,36),(-9,43),(-2,48),(0,50),(5,53),(8,57),(10,59),(18,56),(21,55),(24,58),(28,60),(30,62),(25,65),(20,70),(15,70),(5,62),(0,55),(-5,50),(-8,43)]
AS = [(30,62),(40,68),(50,70),(60,70),(70,72),(80,73),(90,75),(100,77),(110,74),(120,73),(130,72),(140,72),(150,70),(160,66),(162,60),(158,55),(150,60),(142,55),(140,45),(135,43),(130,42),(127,40),(122,38),(120,32),(115,25),(110,20),(105,10),(100,8),(95,15),(90,22),(85,20),(80,15),(75,8),(70,20),(65,25),(60,25),(55,26),(50,28),(48,30),(45,30),(40,32),(35,36),(30,38),(28,40),(30,45),(32,50),(35,55),(38,60)]
OC = [(113,-22),(114,-30),(115,-35),(120,-34),(125,-33),(130,-32),(135,-35),(140,-38),(145,-38),(150,-37),(153,-32),(150,-25),(146,-19),(142,-11),(137,-12),(132,-12),(127,-14),(122,-17),(118,-20)]
CONTINENTS = [NA, SA, AF, EU, AS, OC]

def draw_map(d, x, y, w, h, pins):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    def proj(lon, lat):
        return (x + (lon + 180) / 360.0 * w, y + (90 - lat) / 180.0 * h)
    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(190, 205, 175), outline=(120, 140, 115))
    for lon, lat, num in pins:
        px, py = proj(lon, lat)
        r = 6
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=2)
        tw = d.textlength(str(num), font=SANS_B(8))
        d.text((px - tw / 2, py - 4), str(num), font=SANS_B(8), fill=(255, 255, 255))

# --- story data (FACTS.md Run 7, UTC day closed) ---
HEROES = [
    dict(num=1, region="UKRAINE", key="kyiv",
         headline="Kyiv mourns as strikes knock out power in eight regions",
         body="Strikes hit substations in Kyiv and Dnipro on the fourth straight day. Thirteen were killed in Kyiv over two days, eight more on Friday.",
         why="The UN calls three days of attacks among the most intense on Kyiv since 2022.",
         tag="CONFIRMED", source="AFP / Reuters", pin=(30.5, 50.4)),
    dict(num=2, region="INDONESIA", key="papua",
         headline="Papua unrest leaves at least 62 dead, police say",
         body="Riots spread after an attack on a Papuan students' dormitory in Kendari and a hoax that 18 students had died. Sixty-nine injured, 11,000+ displaced.",
         why="Wamena, the worst-hit city, counts 39 dead; the army is building a security post there.",
         tag="CONFIRMED", source="Antara / police", pin=(138.9, -4.1)),
    dict(num=3, region="UNITED STATES", key="jobs",
         headline="US sheds 6,000 jobs; unemployment falls to 4.0%",
         body="The first payrolls decline since July, against +86,000 expected. September and October were revised down 78,000 as the labour force shrank.",
         why="A quarter-point Fed hike on 9 December is still about 94% priced in.",
         tag="CONFIRMED", source="BLS / Reuters", pin=(-77.0, 38.9)),
]
MEDIUM = [
    dict(num=4, region="GLOBAL MARKETS", key="btc",
         headline="Bitcoin falls below $50,000",
         body="Closed near $48,264 (CMC), down 8% on the day.",
         tag="CONFIRMED", source="CoinMarketCap", pin=(-74.0, 40.7)),
    dict(num=5, region="UNITED STATES", key="nvidia",
         headline="Nvidia falls 7.8% as 10-Q delay is confirmed",
         body="Form 12b-25 cites a board probe; shares closed $138.81.",
         tag="CONFIRMED", source="SEC filing", pin=(-122.0, 37.35)),
    dict(num=6, region="VENEZUELA", key="gonzalez",
         headline="Gonzalez returns to Venezuela after two years",
         body="Machado and crowds chant 'elections now'.",
         tag="CONFIRMED", source="Reuters / AFP", pin=(-66.9, 10.5)),
    dict(num=7, region="RUSSIA", key="sarov",
         headline="Fire at Russia's Sarov nuclear lab kills five",
         body="Gunpowder charge detonated; no radiation threat, officials say.",
         tag="CONFIRMED", source="Rosatom / TASS", pin=(43.3, 54.9)),
    dict(num=8, region="MIDDLE EAST", key="drones",
         headline="US lost 69 drones in the Iran war, NYT reports",
         body="Fifty-one were Reapers; a Patriot radar was destroyed in Bahrain.",
         tag="REPORTED", source="NYT", pin=(56.5, 26.5)),
    dict(num=9, region="CHINA", key="huang",
         headline="Huang: Nvidia chips smuggled into China",
         body="Confirmed an affair with an alleged Chinese spy.",
         tag="CONFIRMED", source="Senate hearing", pin=(116.4, 39.9)),
    dict(num=10, region="AUSTRALIA", key="woolworths",
         headline="Woolworths breached 14m records",
         body="Faces a class action; a court ruled it misled customers.",
         tag="CONFIRMED", source="ABC / court", pin=(149.1, -35.3)),
    dict(num=11, region="GAZA", key="gaza",
         headline="Stabilisation force to send 500 troops to Gaza",
         body="Hospitals run out of fuel; 80 UK MPs demand aid action.",
         tag="CONFIRMED", source="Reuters / UN", pin=(34.5, 31.5)),
    dict(num=12, region="ITALY", key="italy",
         headline="Italy's 24-hour strike halts trains and flights",
         body="Protesting the budget; rail, air and public transport halted.",
         tag="CONFIRMED", source="Reuters", pin=(12.5, 41.9)),
    dict(num=13, region="GAMBIA", key="gambia",
         headline="Gambia votes tomorrow; Barrow seeks a third term",
         body="Campaigning ended Thursday; a third term is disputed.",
         tag="CONFIRMED", source="Reuters", pin=(-16.6, 13.45)),
]
ALSO = [
    (14, "Gaia maps 2bn stars; 23 new black holes found"),
    (15, "Abby Choi: ex-husband, two in-laws get life"),
    (16, "Yoon sentence cut to 23 years in drone case"),
    (17, "Kim Keon Hee's five-year term upheld (Seoul)"),
    (18, "SEC sues FIDE chief Turlov in $4bn fraud case"),
    (19, "TSMC to invest $100bn more in the US"),
    (20, "China fired a satellite weapon at a missile"),
    (21, "Lagarde elected next WEF chair (Davos)"),
    (22, "EU duties on China tyres and paper, up to 70.5%"),
    (23, "Serbia's ruling party to boycott the 27 Dec vote"),
    (24, "Estonia closes border over sabotage plots"),
    (25, "Denmark joins France's nuclear deterrence force"),
    (26, "Austria to extend military service to nine months"),
    (27, "Poverty in France hits record: 5.6m people"),
    (28, "England flu: record early-December hospital load"),
    (29, "Chess Game 9 drawn; Sindarov leads Gukesh 5.5-3.5"),
    (30, "Trump signs permitting overhaul; Keystone XL vow"),
    (31, "Bolton gets six months over classified files"),
    (32, "Hormuz standoff grinds on as ECO summit closes"),
]
KPIS = [
    ("62", "PAPUA DEAD", "police toll"),
    ("-6,000", "US PAYROLLS", "Nov, vs +86k exp."),
    ("$48,264", "BITCOIN", "below $50k (CMC)"),
    ("-7.81%", "NVIDIA", "to $138.81"),
    ("6.00%", "INDIA RATE", "RBI hikes +50bp"),
    ("10,976", "FTSE CLOSE", "record high"),
]
DATE_CHECK = ("DATE CHECK — Not 4 December, so left out: Warren Buffett died Tue 1 Dec "
              "· Myanmar bus crash was Sun 29 Nov · the UNGA vote and the EU €90bn deal were Dec 2025.")
HOW_SURE = ("HOW SURE — CONFIRMED: two or more sources · REPORTED: single source, attributed "
            "· CLAIM: disputed claim · All times UTC · Every story names its source.")

def masthead(d, y, h, n_stories, n_regions, sub):
    d.rectangle([10, y, W - 10, y + h], fill=NAVY)
    d.rectangle([10, y, W - 10, y + h], outline=(0, 0, 0), width=1)
    text(d, (26, y + 12), "THE WORLD IN ONE DAY", SANS_B(13), fill=(200, 210, 225))
    text(d, (26, y + 30), "Friday 4 December 2026", SERIF_B(44), fill=(255, 255, 255))
    text(d, (26, y + h - 20), sub, SERIF_I(15), fill=(200, 210, 225))
    text_r(d, W - 26, y + 14, f"{n_stories} STORIES · {n_regions} REGIONS", SANS_B(16), fill=(255, 210, 90))
    text_r(d, W - 26, y + h - 20, "ALL TIMES UTC", SANS_B(11), fill=(200, 210, 225))

def kpi_strip(d, y, h, kpis):
    x0, x1 = 10, W - 10
    d.rectangle([x0, y, x1, y + h], fill=PAPER2)
    d.line([(x0, y), (x1, y)], fill=LINE, width=1)
    d.line([(x0, y + h), (x1, y + h)], fill=LINE, width=1)
    cw = (x1 - x0) / len(kpis)
    for i, (num, label, note) in enumerate(kpis):
        cx = x0 + cw * i
        if i > 0:
            d.line([(cx, y + 6), (cx, y + h - 6)], fill=LINE, width=1)
        text_c(d, cx + cw / 2, y + 5, num, SERIF_B(24), fill=RED if i in (1, 3) else NAVY)
        text_c(d, cx + cw / 2, y + 31, label, SANS_B(10), fill=INK)
        text_c(d, cx + cw / 2, y + 43, note, SANS(9), fill=MUTED)

def hero_card(d, x, y, w, h, s):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    sh = 110
    scene(d, s["key"], x + 1, y + 1, w - 2, sh)
    d.rectangle([x + 1, y + 1, x + w - 1, y + 1 + sh], outline=LINE, width=1)
    d.ellipse([x + 10, y + sh - 18, x + 34, y + sh + 6], fill=RED, outline=(255, 255, 255), width=2)
    d.text((x + 22, y + sh - 14), str(s["num"]), font=SANS_B(13), fill=(255, 255, 255), anchor="ma")
    text(d, (x + 10, y + sh + 10), s["region"], SANS_B(10), fill=RED)
    yy = text(d, (x + 10, y + sh + 26), s["headline"], SANS_B(16), fill=INK, max_w=w - 20)
    yy = text(d, (x + 10, yy + 2), s["body"], SANS(11), fill=(60, 60, 60), max_w=w - 20)
    yy = text(d, (x + 10, yy + 4), "WHY IT MATTERS: " + s["why"], SERIF_I(11), fill=INK, max_w=w - 20)
    tag(d, x + 10, y + h - 22, s["tag"], TAG_COLORS[s["tag"]])
    text_r(d, x + w - 10, y + h - 21, s["source"], SANS(9), fill=MUTED)

def medium_card(d, x, y, w, h, s):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    sh = 64
    scene(d, s["key"], x + 1, y + 1, w - 2, sh)
    d.rectangle([x + 1, y + 1, x + w - 1, y + 1 + sh], outline=LINE, width=1)
    d.ellipse([x + 6, y + sh - 11, x + 24, y + sh + 7], fill=RED, outline=(255, 255, 255), width=2)
    d.text((x + 15, y + sh - 8), str(s["num"]), font=SANS_B(10), fill=(255, 255, 255), anchor="ma")
    text(d, (x + 8, y + sh + 8), s["region"], SANS_B(9), fill=RED)
    yy = text(d, (x + 8, y + sh + 22), s["headline"], SANS_B(12), fill=INK, max_w=w - 16)
    yy = text(d, (x + 8, yy + 1), s["body"], SANS(9), fill=(60, 60, 60), max_w=w - 16)
    tag(d, x + 8, y + h - 18, s["tag"], TAG_COLORS[s["tag"]], font=SANS_B(8))
    text_r(d, x + w - 8, y + h - 17, s["source"], SANS(8), fill=MUTED)

def bottom_band(d, y, h):
    map_x, map_w = 10, 342
    also_x = 360
    also_w = W - 10 - also_x
    d.rectangle([map_x, y, map_x + map_w, y + h], fill=CARD, outline=LINE, width=1)
    text(d, (map_x + 10, y + 8), "WHERE IT HAPPENED", SANS_B(11), fill=NAVY)
    draw_map(d, map_x + 10, y + 28, map_w - 20, h - 62,
             [(s["pin"][0], s["pin"][1], s["num"]) for s in HEROES + MEDIUM])
    text(d, (map_x + 10, y + h - 30), "Pins match story numbers 1-13.", SANS_I(10), fill=MUTED)
    d.rectangle([also_x, y, also_x + also_w, y + h], fill=CARD, outline=LINE, width=1)
    text(d, (also_x + 12, y + 8), "ALSO ON FRIDAY 4 DECEMBER — 19 MORE STORIES", SANS_B(11), fill=NAVY)
    col_w = (also_w - 24 - 12) // 2
    for i, (num, item) in enumerate(ALSO):
        col = i % 2
        row = i // 2
        cx = also_x + 12 + col * (col_w + 12)
        cy = y + 28 + row * 13
        d.text((cx, cy), f"{num}.", font=SANS_B(9), fill=RED)
        text(d, (cx + 22, cy), item, SANS(9), fill=INK, max_w=col_w - 22)

def footer_bars(d, y):
    d.rectangle([10, y, W - 10, y + 26], fill=RED_DK)
    text(d, (18, y + 6), DATE_CHECK, SANS_B(10), fill=(255, 255, 255), max_w=W - 36)
    text(d, (18, y + 30), HOW_SURE, SANS(9), fill=MUTED, max_w=W - 36)

def build():
    global BOXES
    BOXES = []
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    masthead(d, 10, 98, 32, 12,
             "Kyiv mourns 13 · Papua toll 62 · US sheds 6,000 jobs")
    kpi_strip(d, 112, 54, KPIS)
    hx, hy, hw, hh, gap = 10, 170, 328, 272, 8
    for i, s in enumerate(HEROES):
        hero_card(d, hx + i * (hw + gap), hy, hw, hh, s)
    mx, my, mw, mh = 10, 450, 196, 160
    for i, s in enumerate(MEDIUM):
        col, row = i % 5, i // 5
        medium_card(d, mx + col * (mw + gap), my + row * (mh + gap), mw, mh, s)
    bottom_band(d, 782, 168)
    footer_bars(d, 956)
    d.rectangle([10, 10, W - 10, H - 10], outline=NAVY, width=2)
    return img

def check_overlaps():
    bad = []
    for i in range(len(BOXES)):
        for j in range(i + 1, len(BOXES)):
            a, b = BOXES[i], BOXES[j]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                bad.append((a, b))
    return bad

if __name__ == "__main__":
    img = build()
    path = os.path.join(OUT, "entry.png")
    img.save(path, optimize=True)
    size = os.path.getsize(path)
    overlaps = check_overlaps()
    print(f"entry: {path} {size} B, text boxes {len(BOXES)}, overlaps {len(overlaps)}")
    for a, b in overlaps[:10]:
        print("  OVERLAP:", a, "x", b)
    thumb = img.resize((300, 300), Image.LANCZOS)
    thumb.save(os.path.join(OUT, "entry-300.jpg"), quality=88)
