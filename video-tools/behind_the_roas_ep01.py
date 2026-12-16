"""Render 'Behind the ROAS - Episode 01' as a 1080x1920 30fps video.

Usage: python3 render.py <images_dir> <fonts_dir> <out.mp4> [start end]
"""
import math
import subprocess
import sys
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

IMG_DIR, FONT_DIR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
T0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
T1 = float(sys.argv[5]) if len(sys.argv) > 5 else 40.0
W, H, FPS = 1080, 1920, 30
DUR = 40.0

INTER = "/usr/share/fonts/opentype/inter/"
PIXEL = f"{FONT_DIR}/PressStart2P.ttf"

BG = (13, 15, 20)
PANEL = (24, 27, 35)
PANEL2 = (32, 36, 46)
LINE = (48, 53, 66)
TXT = (232, 234, 240)
MUTED = (140, 146, 160)
RED = (239, 68, 68)
GREEN = (34, 197, 94)
BLUE = (59, 130, 246)
GOLD = (240, 206, 140)


@lru_cache(None)
def font(name, size):
    path = PIXEL if name == "pixel" else INTER + name
    return ImageFont.truetype(path, size)


def load(n):
    return Image.open(f"{IMG_DIR}/{n}.webp").convert("RGB")


AAYUSH, RED_J, GIRL, BLACK_J = load(1), load(2), load(3), load(4)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def lerp(a, b, x):
    return a + (b - a) * x


# ---------------------------------------------------------------- camera
def cover(img, zoom=1.0, cx=0.5, cy=0.5, out=(W, H)):
    """Crop img to fill `out`, zoomed in by `zoom`, centred on (cx, cy)."""
    ow, oh = out
    iw, ih = img.size
    s = max(ow / iw, oh / ih) * zoom
    bw, bh = ow / s, oh / s
    x0 = min(max(cx * iw - bw / 2, 0), iw - bw)
    y0 = min(max(cy * ih - bh / 2, 0), ih - bh)
    return img.resize(out, Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh))


def vignette():
    y, x = np.ogrid[:H, :W]
    d = np.sqrt(((x - W / 2) / (W / 2))**2 + ((y - H / 2) / (H / 2))**2)
    return np.clip(1.0 - 0.45 * np.clip(d - 0.55, 0, None), 0.55, 1.0)[..., None]


VIG = vignette()


# ---------------------------------------------------------------- text
def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def mixed_runs(s, f, fallback):
    """Split s into runs, using fallback font for glyphs f lacks (e.g. ₹)."""
    runs = []
    for ch in s:
        ff = fallback if ch == "₹" else f
        if runs and runs[-1][1] is ff:
            runs[-1][0] += ch
        else:
            runs.append([ch, ff])
    return runs


def wrap(draw, s, f, maxw, fallback=None):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if line_w(draw, t, f, fallback) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def line_w(draw, s, f, fallback=None):
    if not fallback:
        return text_w(draw, s, f)
    return sum(text_w(draw, r, ff) for r, ff in mixed_runs(s, f, fallback))


@lru_cache(None)
def caption_layer(s, speaker=None, box=False):
    """Pixel-font dialogue caption, like the reference video."""
    img = Image.new("RGBA", (W, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font("pixel", 34)
    fb = font("Inter-Black.otf", 40)
    lines = wrap(d, s, f, 900, fb)
    lh = 54
    y = 40
    if box:
        bw = max(line_w(d, ln, f, fb) for ln in lines)
        d.rounded_rectangle((W / 2 - bw / 2 - 30, 52 if speaker else 20,
                             W / 2 + bw / 2 + 30,
                             (64 if speaker else 40) + lh * len(lines) + 14),
                            18, fill=(0, 0, 0, 185))
    if speaker:
        sf = font("Inter-Bold.otf", 26)
        sw = d.textlength(speaker, font=sf)
        d.rounded_rectangle((W / 2 - sw / 2 - 16, 0, W / 2 + sw / 2 + 16, 40),
                            8, fill=(0, 0, 0, 170))
        d.text((W / 2, 20), speaker, font=sf, fill=GOLD, anchor="mm")
        y = 64
    for ln in lines:
        x = W / 2 - line_w(d, ln, f, fb) / 2
        for r, ff in mixed_runs(ln, f, fb):
            dy = -4 if ff is fb else 0
            d.text((x + 3, y + 4 + dy), r, font=ff, fill=(0, 0, 0, 200))
            d.text((x, y + dy), r, font=ff, fill="white", stroke_width=4,
                   stroke_fill="black")
            x += d.textlength(r, font=ff)
        y += lh
    return img


@lru_cache(None)
def top_grad():
    a = np.linspace(200, 0, 260).astype(np.uint8)
    arr = np.zeros((260, W, 4), np.uint8)
    arr[..., 3] = a[:, None]
    return Image.fromarray(arr, "RGBA")


@lru_cache(None)
def title_layer():
    img = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for txt, f, y in (("behind the roas · episode 01",
                       font("Inter-SemiBold.otf", 36), 60),
                      ("the ₹5,000/day problem",
                       font("Inter-SemiBold.otf", 36), 106)):
        d.text((W / 2 + 2, y + 3), txt, font=f, fill=(0, 0, 0, 190),
               anchor="mm")
        d.text((W / 2, y), txt, font=f, fill="white", anchor="mm",
               stroke_width=2, stroke_fill=(0, 0, 0, 160))
    return img


@lru_cache(None)
def punch_layer(lines, colors):
    """Big on-screen text in highlight boxes (the script's ON-SCREEN TEXT)."""
    img = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font("Inter-Black.otf", 64)
    y = 20
    for ln, col in zip(lines, colors):
        tw = d.textlength(ln, font=f)
        d.rounded_rectangle((W / 2 - tw / 2 - 26, y, W / 2 + tw / 2 + 26,
                             y + 92), 14, fill=col)
        d.text((W / 2, y + 46), ln, font=f, fill="white", anchor="mm")
        y += 112
    return img


def paste(frame, layer, y, alpha=1.0, x=0):
    if alpha <= 0:
        return
    if alpha < 1:
        layer = layer.copy()
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer.putalpha(a)
    frame.alpha_composite(layer, (int(x), int(y)))


def fade(t, a, b, f=0.15):
    return min(ease((t - a) / f), ease((b - t) / f))


# ---------------------------------------------------------------- dashboards
@lru_cache(None)
def thumb(img_id, w, h):
    img = {2: RED_J, 3: GIRL, 4: BLACK_J, 1: AAYUSH}[img_id]
    return cover(img, 1.0, 0.5, 0.35, (w, h)).convert("RGBA")


def card(d, box, title=None):
    d.rounded_rectangle(box, 22, fill=PANEL, outline=LINE, width=2)
    if title:
        d.text((box[0] + 30, box[1] + 26), title, font=font("Inter-Medium.otf",
                                                             30), fill=MUTED)


def header(d, w, sub="Campaign overview · Today"):
    d.text((50, 40), "Ads Dashboard", font=font("Inter-Bold.otf", 46),
           fill=TXT)
    d.text((50, 102), sub, font=font("Inter-Regular.otf", 30), fill=MUTED)
    d.rounded_rectangle((w - 230, 46, w - 50, 104), 29, fill=PANEL2)
    d.ellipse((w - 210, 66, w - 192, 84), fill=GREEN)
    d.text((w - 180, 75), "Active", font=font("Inter-SemiBold.otf", 28),
           fill=TXT, anchor="lm")


def chart(d, box, series, colors, labels=None):
    x0, y0, x1, y1 = box
    for i in range(5):
        y = y0 + (y1 - y0) * i / 4
        d.line((x0, y, x1, y), fill=LINE, width=2)
    for s, c in zip(series, colors):
        if len(s) < 2:
            continue
        pts = [(x0 + (x1 - x0) * i / (len(s) - 1) * (len(s) - 1) / 23,
                y1 - (y1 - y0) * v) for i, v in enumerate(s)]
        d.line(pts, fill=c, width=7, joint="curve")
        d.ellipse((pts[-1][0] - 10, pts[-1][1] - 10, pts[-1][0] + 10,
                   pts[-1][1] + 10), fill=c)
    if labels:
        x = x0
        for lab, c in zip(labels, colors):
            d.rounded_rectangle((x, y1 + 26, x + 22, y1 + 48), 5, fill=c)
            d.text((x + 34, y1 + 37), lab, font=font("Inter-Medium.otf", 28),
                   fill=MUTED, anchor="lm")
            x += 60 + d.textlength(lab, font=font("Inter-Medium.otf", 28))


SHIFT = 170


def shifted(im):
    out = Image.new("RGBA", (W, H), BG)
    out.alpha_composite(im.crop((0, 0, W, H - SHIFT)), (0, SHIFT))
    return out


def dash_problem(t):
    """Scene 1: spend climbing, sales flat."""
    im = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, W)
    spend = int(5000 * ease(t / 2.6))
    card(d, (50, 170, 530, 420), "Amount spent")
    d.text((80, 250), f"₹{spend:,}", font=font("Inter-Bold.otf", 84), fill=TXT)
    d.text((80, 360), "today", font=font("Inter-Regular.otf", 28), fill=MUTED)
    card(d, (550, 170, 1030, 420), "Sales")
    d.text((580, 250), "Barely any", font=font("Inter-Bold.otf", 62), fill=RED)
    d.text((580, 360), "▼ flat all week", font=font("DejaVuSans-Bold.ttf", 26)
           if False else font("Inter-Regular.otf", 28), fill=MUTED)
    card(d, (50, 440, 1030, 1060), "Spend vs sales · 24h")
    n = max(2, int(24 * ease(t / 3.0)) + 1)
    spend_s = [0.08 + 0.8 * (i / 23)**1.1 for i in range(n)]
    sales_s = [0.05 + 0.02 * math.sin(i * 1.7) for i in range(n)]
    chart(d, (90, 530, 990, 960), [spend_s, sales_s], [BLUE, RED],
          ["Spend", "Sales"])
    return shifted(im)


@lru_cache(None)
def dash_investigation_canvas():
    """Scene 3: one tall dashboard the camera moves over (2x resolution)."""
    S = 2
    cw, ch = W * S, 2700 * S
    im = Image.new("RGBA", (cw, ch), BG)
    d = ImageDraw.Draw(im)

    def F(n, s):
        return font(n, s * S)

    d.text((50 * S, 40 * S), "Account audit", font=F("Inter-Bold.otf", 46),
           fill=TXT)
    d.text((50 * S, 102 * S), "Creatives · Costs · Audiences",
           font=F("Inter-Regular.otf", 30), fill=MUTED)
    # creatives
    d.rounded_rectangle((50 * S, 170 * S, 1030 * S, 900 * S), 22 * S,
                        fill=PANEL, outline=LINE, width=2 * S)
    d.text((80 * S, 196 * S), "Ad creatives", font=F("Inter-Medium.otf", 30),
           fill=MUTED)
    tags = [("Weak hook", RED), ("Low CTR", RED), ("No reason to buy", RED)]
    for i, (img_id, (tag, col)) in enumerate(zip((2, 3, 4), tags)):
        x = (80 + i * 320) * S
        th = cover({2: RED_J, 3: GIRL, 4: BLACK_J}[img_id], 1.0, 0.5, 0.35,
                   (290 * S, 400 * S)).convert("L").convert("RGBA")
        im.alpha_composite(th, (x, 260 * S))
        d.rectangle((x, 260 * S, x + 290 * S, 660 * S), outline=LINE,
                    width=2 * S)
        d.text((x, 690 * S), f"Ad {i + 1}", font=F("Inter-SemiBold.otf", 32),
               fill=TXT)
        d.rounded_rectangle((x, 745 * S, x + 290 * S, 805 * S), 12 * S,
                            fill=(60, 30, 34))
        d.text((x + 145 * S, 775 * S), tag, font=F("Inter-SemiBold.otf", 27),
               fill=col, anchor="mm")
    # metrics
    for i, (lab, val, sub) in enumerate(
        (("Cost per purchase", "HIGH ▲", "Rising every day"),
         ("Click-through rate", "LOW ▼", "People scroll past"))):
        x0 = (50 + i * 500) * S
        d.rounded_rectangle((x0, 940 * S, x0 + 480 * S, 1260 * S), 22 * S,
                            fill=PANEL, outline=LINE, width=2 * S)
        d.text((x0 + 30 * S, 966 * S), lab, font=F("Inter-Medium.otf", 30),
               fill=MUTED)
        d.text((x0 + 30 * S, 1040 * S), val.replace(" ▲", "").replace(" ▼",
                                                                       ""),
               font=F("Inter-Black.otf", 80), fill=RED)
        ax, ay = x0 + 360 * S, 1090 * S
        if "▲" in val:
            d.polygon([(ax, ay + 30 * S), (ax + 60 * S, ay + 30 * S),
                       (ax + 30 * S, ay - 25 * S)], fill=RED)
        else:
            d.polygon([(ax, ay - 25 * S), (ax + 60 * S, ay - 25 * S),
                       (ax + 30 * S, ay + 30 * S)], fill=RED)
        d.text((x0 + 30 * S, 1180 * S), sub, font=F("Inter-Regular.otf", 28),
               fill=MUTED)
    # audiences
    d.rounded_rectangle((50 * S, 1300 * S, 1030 * S, 1900 * S), 22 * S,
                        fill=PANEL, outline=LINE, width=2 * S)
    d.text((80 * S, 1326 * S), "Audiences", font=F("Inter-Medium.otf", 30),
           fill=MUTED)
    for i, (lab, v) in enumerate((("Broad", 0.34), ("Interest: fashion", 0.22),
                                  ("Lookalike", 0.28), ("Retargeting",
                                                        0.41))):
        y = (1410 + i * 115) * S
        d.text((80 * S, y), lab, font=F("Inter-SemiBold.otf", 32), fill=TXT)
        d.rounded_rectangle((470 * S, y + 4 * S, 990 * S, y + 40 * S), 18 * S,
                            fill=PANEL2)
        d.rounded_rectangle((470 * S, y + 4 * S, (470 + 520 * v) * S,
                             y + 40 * S), 18 * S, fill=(120, 90, 50))
    # campaigns
    d.rounded_rectangle((50 * S, 1940 * S, 1030 * S, 2600 * S), 22 * S,
                        fill=PANEL, outline=LINE, width=2 * S)
    d.text((80 * S, 1966 * S), "Campaigns", font=F("Inter-Medium.otf", 30),
           fill=MUTED)
    for i, lab in enumerate(("Sales · Jackets", "Sales · New drop",
                             "Retargeting · 7d", "Awareness")):
        y = (2050 + i * 130) * S
        d.text((80 * S, y), lab, font=F("Inter-SemiBold.otf", 34), fill=TXT)
        d.text((80 * S, y + 48 * S), "Same creatives as every campaign",
               font=F("Inter-Regular.otf", 26), fill=MUTED)
        d.rounded_rectangle((800 * S, y, 990 * S, y + 54 * S), 14 * S,
                            fill=(60, 30, 34))
        d.text((895 * S, y + 27 * S), "Weak", font=F("Inter-SemiBold.otf",
                                                      28),
               fill=RED, anchor="mm")
    return im


# camera keyframes for scene 3: (time, cx, cy, zoom) in canvas px @1x
INV_KEYS = [(10.0, 540, 1000, 0.78), (10.6, 540, 540, 1.15),
            (12.4, 540, 540, 1.15), (13.0, 540, 1100, 1.6),
            (14.6, 540, 1100, 1.6), (15.2, 540, 1700, 1.2),
            (16.0, 540, 2150, 1.2), (17.0, 540, 2200, 1.05)]


def dash_investigation(t):
    canvas = dash_investigation_canvas()
    for (ta, xa, ya, za), (tb, xb, yb, zb) in zip(INV_KEYS, INV_KEYS[1:]):
        if ta <= t <= tb:
            k = ease((t - ta) / (tb - ta))
            cx, cy, z = lerp(xa, xb, k), lerp(ya, yb, k), lerp(za, zb, k)
            break
    else:
        _, cx, cy, z = INV_KEYS[-1]
    S = 2
    bw, bh = W / z, H / z
    x0 = min(max(cx - bw / 2, 0), 1080 - bw) if bw < 1080 else (1080 - bw) / 2
    y0 = min(max(cy - bh / 2, 0), 2700 - bh)
    im = Image.new("RGBA", (W, H), BG)
    box = (max(x0, 0) * S, y0 * S, min(x0 + bw, 1080) * S, (y0 + bh) * S)
    crop = canvas.resize((int(min(bw, 1080) * z), H), Image.BILINEAR, box=box)
    im.alpha_composite(crop, (int(max(-x0, 0) * z), 0))
    # red "found it" rings drawing on the problem areas
    d = ImageDraw.Draw(im)
    rings = [(10.7, 540, 760, 470, 70), (13.1, 290, 1100, 200, 130),
             (13.4, 790, 1100, 200, 130)]
    for ts, rx, ry, rw, rh in rings:
        if t >= ts and t < 15.0:
            k = ease((t - ts) / 0.5)
            sx, sy = (rx - x0) * z, (ry - y0) * z
            d.arc((sx - rw * z, sy - rh * z, sx + rw * z, sy + rh * z), -90,
                  -90 + 360 * k, fill=RED, width=9)
    return im


def dash_turnaround(t):
    """Scene 5: refreshed dashboard, purchases coming in."""
    lt = t - 25.0
    im = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, W, "New creatives · Live")
    # refresh spinner for the first 0.8s
    if lt < 0.8:
        a = lt * 720
        d.arc((480, 700, 600, 820), a, a + 270, fill=BLUE, width=10)
        d.text((540, 880), "Refreshing…", font=font("Inter-Medium.otf", 34),
               fill=MUTED, anchor="mm")
        return shifted(im)
    k = ease((lt - 0.8) / 4.0)
    card(d, (50, 170, 530, 420), "Purchases")
    d.text((80, 250), "Climbing", font=font("Inter-Bold.otf", 70), fill=GREEN)
    d.text((80, 360), "since the new creatives", font=font(
        "Inter-Regular.otf", 28), fill=MUTED)
    card(d, (550, 170, 1030, 420), "Return on ad spend")
    d.text((580, 250), "Up", font=font("Inter-Bold.otf", 70), fill=GREEN)
    ax, ay = 720, 290
    d.polygon([(ax, ay + 28), (ax + 56, ay + 28), (ax + 28, ay - 24)],
              fill=GREEN)
    d.text((580, 360), "vs. old creatives", font=font("Inter-Regular.otf", 28),
           fill=MUTED)
    card(d, (50, 440, 1030, 900), "Purchases · 24h")
    n = max(2, int(23 * k) + 1)
    sales = [0.05 + 0.85 * (i / 23)**1.6 + 0.03 * math.sin(i * 1.3)
             for i in range(n)]
    old = [0.05 + 0.02 * math.sin(i * 1.7) for i in range(n)]
    chart(d, (90, 520, 990, 800), [old, sales], [(90, 60, 64), GREEN],
          ["Old creatives", "New creatives"])
    # new purchase toasts
    for i, ts in enumerate((1.4, 2.6, 3.6)):
        if lt >= ts:
            y = 930 + i * 145 - 40 * (1 - ease((lt - ts) / 0.3))
            al = int(255 * ease((lt - ts) / 0.3))
            tile = Image.new("RGBA", (980, 130), (0, 0, 0, 0))
            td = ImageDraw.Draw(tile)
            td.rounded_rectangle((0, 0, 979, 129), 22, fill=PANEL2 + (al, ),
                                 outline=(34, 120, 70, al), width=3)
            th = thumb((2, 4, 3, 2, 4)[i], 90, 90).copy()
            th.putalpha(al)
            tile.alpha_composite(th, (22, 20))
            td.text((140, 38), "New purchase", font=font("Inter-SemiBold.otf",
                                                         34),
                    fill=GREEN + (al, ))
            td.text((140, 84), "Leather jacket · just now", font=font(
                "Inter-Regular.otf", 28), fill=MUTED + (al, ))
            im.alpha_composite(tile, (50, int(y)))
    return shifted(im)


def phone_card(t, ts):
    """Incoming call banner that slides down."""
    k = ease((t - ts) / 0.4)
    card_im = Image.new("RGBA", (980, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(card_im)
    d.rounded_rectangle((0, 0, 979, 149), 36, fill=(28, 28, 32, 235))
    d.ellipse((26, 26, 124, 124), fill=(70, 72, 80))
    d.text((75, 75), "C", font=font("Inter-Bold.otf", 50), fill=TXT,
           anchor="mm")
    d.text((150, 44), "Client", font=font("Inter-SemiBold.otf", 38), fill=TXT)
    d.text((150, 92), "On call · 00:%02d" % max(0, int(t - ts)),
           font=font("Inter-Regular.otf", 28), fill=MUTED)
    d.ellipse((860, 40, 930, 110), fill=GREEN)
    d.text((895, 75), "✆", font=font("DejaVuSans.ttf", 40) if True else None,
           fill="white", anchor="mm")
    return card_im, 230 - 200 * (1 - k)


# ---------------------------------------------------------------- photo shots
def shot(img, t, ta, tb, z0, z1, cx0, cy0, cx1=None, cy1=None, grade=1.0):
    k = ease((t - ta) / (tb - ta))
    cx1 = cx0 if cx1 is None else cx1
    cy1 = cy0 if cy1 is None else cy1
    fr = cover(img, lerp(z0, z1, k), lerp(cx0, cx1, k), lerp(cy0, cy1, k))
    return fr.convert("RGBA")


def montage_overlay(im, kind, lt):
    d = ImageDraw.Draw(im)
    if kind == "research":
        for x in range(0, W, 90):
            d.line((x, 0, x, H), fill=(255, 255, 255, 25))
        y = (lt / 1.5) * H
        d.rectangle((0, y - 6, W, y + 6), fill=(240, 206, 140, 140))
    elif kind == "create":
        m = 70
        for (x, y, dx, dy) in ((m, 300, 1, 1), (W - m, 300, -1, 1),
                               (m, H - 300, 1, -1), (W - m, H - 300, -1, -1)):
            d.line((x, y, x + 90 * dx, y), fill="white", width=6)
            d.line((x, y, x, y + 90 * dy), fill="white", width=6)
        if int(lt * 3) % 2 == 0:
            d.ellipse((m + 10, 330, m + 44, 364), fill=RED)
        d.text((m + 60, 347), "REC", font=font("Inter-Bold.otf", 34),
               fill="white", anchor="lm")


def montage_test(t):
    """Three ad variations side by side: A / B / C."""
    im = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(im)
    for i, img_id in enumerate((2, 3, 4)):
        k = ease((t - 22.0 - i * 0.12) / 0.35)
        x = 40 + i * 340
        y = 470 + 80 * (1 - k)
        im.alpha_composite(thumb(img_id, 320, 560), (x, int(y)))
        d.rounded_rectangle((x, int(y) + 580, x + 320, int(y) + 650), 16,
                            fill=PANEL2)
        d.text((x + 160, int(y) + 615), f"Angle {'ABC'[i]}",
               font=font("Inter-Bold.otf", 34), fill=TXT, anchor="mm")
    return im


def montage_optimise(t):
    im = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, W, "Budget moves to the winners")
    for i, (lab, on, v) in enumerate(
        (("Angle A", True, 0.8), ("Angle B", False, 0.2), ("Angle C", True,
                                                           0.65))):
        y = 400 + i * 260
        d.rounded_rectangle((50, y, 1030, y + 220), 22, fill=PANEL,
                            outline=LINE, width=2)
        d.text((90, y + 50), lab, font=font("Inter-Bold.otf", 44), fill=TXT)
        k = ease((t - 23.6 - i * 0.1) / 0.4)
        d.rounded_rectangle((90, y + 130, 90 + 600 * v * k, y + 166), 18,
                            fill=GREEN if on else (90, 60, 64))
        tx = 870
        d.rounded_rectangle((tx, y + 70, tx + 120, y + 130), 30,
                            fill=GREEN if on else PANEL2)
        cx = tx + (90 if on else 30)
        d.ellipse((cx - 24, y + 76, cx + 24, y + 124), fill="white")
    return shifted(im)


# ---------------------------------------------------------------- timeline
CAPTIONS = [
    (0.3, 2.7, "BRO, WE'RE SPENDING ₹5,000 EVERY SINGLE DAY.", "CLIENT · ON CALL"),
    (2.7, 5.0, "WHERE ARE THE SALES?", "CLIENT · ON CALL"),
    (5.4, 7.7, "I THINK META ADS JUST DON'T WORK FOR MY BRAND.", "CLIENT"),
    (7.7, 10.0, "WAIT. LET ME LOOK AT YOUR ACCOUNT FIRST.", "AAYUSH"),
    (10.4, 12.2, "FOUND IT.", "AAYUSH"),
    (12.2, 14.6, "WE'RE NOT JUST DEALING WITH AN ADS PROBLEM.", "AAYUSH"),
    (14.6, 17.0, "THE CREATIVES AREN'T GIVING PEOPLE A REASON TO BUY.",
     "AAYUSH"),
    (17.2, 19.0, "LET'S CHANGE THE APPROACH.", "AAYUSH"),
    (19.0, 21.6, "NEW HOOKS. BETTER PRODUCT STORYTELLING. STRONGER CREATIVES.",
     "AAYUSH"),
    (21.6, 24.0, "WE'RE TESTING DIFFERENT ANGLES.", "AAYUSH"),
    (26.4, 28.6, "BRO, PURCHASES ARE COMING IN!", "TEAM"),
    (28.6, 30.6, "NOW WE'RE GETTING SOMEWHERE.", "AAYUSH"),
    (33.3, 35.4, "SOMETIMES, YOUR ADS DON'T NEED MORE BUDGET.", "AAYUSH"),
    (35.4, 37.2, "THEY NEED A BETTER STRATEGY.", "AAYUSH"),
]

MONTAGE = [(19.0, 20.5, "RESEARCH."), (20.5, 22.0, "CREATE."),
           (22.0, 23.5, "TEST."), (23.5, 25.0, "OPTIMISE.")]


@lru_cache(None)
def big_word(s):
    img = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font("Inter-Black.otf", 120)
    d.text((W / 2 + 5, 105), s, font=f, fill=(0, 0, 0, 160), anchor="mm")
    d.text((W / 2, 100), s, font=f, fill=GOLD, anchor="mm")
    return img


@lru_cache(None)
def end_card():
    img = Image.new("RGBA", (W, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 120), "BEHIND THE ROAS", font=font("Inter-Black.otf", 104),
           fill="white", anchor="mm")
    d.line((W / 2 - 160, 220, W / 2 + 160, 220), fill=GOLD, width=4)
    d.text((W / 2, 300), "XPANDIFY SCALES", font=font("Inter-Bold.otf", 62),
           fill=GOLD, anchor="mm")
    d.text((W / 2, 420), "We don't just run ads.", font=font(
        "Inter-Medium.otf", 44), fill=(220, 220, 225), anchor="mm")
    d.text((W / 2, 480), "We build performance.", font=font(
        "Inter-Medium.otf", 44), fill=(220, 220, 225), anchor="mm")
    return img


def base_frame(t):
    if t < 5.0:
        im = dash_problem(t)
        z = lerp(1.0, 1.06, t / 5)
        im = cover(im, z, 0.5, 0.35).convert("RGBA")
        return im
    if t < 10.0:
        return shot(AAYUSH, t, 5.0, 10.0, 1.0, 1.12, 0.52, 0.42, 0.47, 0.30)
    if t < 17.0:
        return dash_investigation(t)
    if t < 19.0:
        return shot(AAYUSH, t, 17.0, 19.0, 1.9, 2.05, 0.42, 0.22)
    if t < 20.5:
        im = shot(RED_J, t, 19.0, 20.5, 1.05, 1.2, 0.5, 0.4)
        montage_overlay(im, "research", t - 19.0)
        return im
    if t < 22.0:
        im = shot(GIRL, t, 20.5, 22.0, 1.15, 1.0, 0.5, 0.42)
        montage_overlay(im, "create", t - 20.5)
        return im
    if t < 23.5:
        return montage_test(t)
    if t < 25.0:
        return montage_optimise(t)
    if t < 33.0:
        im = dash_turnaround(t)
        if t >= 30.6:
            im = cover(im, lerp(1.0, 1.04, (t - 30.6) / 2.4), 0.5, 0.4)
            im = im.convert("RGBA")
        return im
    return shot(AAYUSH, t, 33.0, 40.0, 1.15, 1.75, 0.47, 0.30, 0.42, 0.2)


def render(t):
    im = base_frame(t)
    if t >= 37.2:  # end card: darken like the reference
        k = ease((t - 37.2) / 0.5)
        dark = Image.new("RGBA", (W, H), (0, 0, 0, int(175 * k)))
        im = Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(6 * k))
                                   if k > 0 else im, dark)
    arr = np.asarray(im.convert("RGB"), dtype=np.float32)
    if 5.0 <= t < 10.0 or t >= 17.0 and t < 22.0 or t >= 33.0:
        arr = arr * VIG
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert("RGBA")

    if 5.0 <= t < 10.0:
        c, y = phone_card(t, 5.0)
        paste(im, c, y, x=50)
    if t < 37.2:
        paste(im, top_grad(), 0)
        paste(im, title_layer(), 30)
    # on-screen text from the script
    if t < 5.0:
        if t >= 1.0:
            lay = punch_layer(("₹5,000 DAILY AD SPEND.", "BARELY ANY SALES.")
                              if t >= 2.6 else ("₹5,000 DAILY AD SPEND.", ),
                              (BLUE, RED) if t >= 2.6 else (BLUE, ))
            paste(im, lay, 1520, fade(t, 1.0, 5.0))
    for a, b, word in MONTAGE:
        if a <= t < b:
            paste(im, big_word(word), 290 if word != "OPTIMISE." else 1360)
    if 30.6 <= t < 33.0:
        paste(im, punch_layer(("BETTER CREATIVES.", "BETTER PERFORMANCE."),
                              (GREEN, (22, 120, 60))), 1580,
              fade(t, 30.6, 33.0))
    for a, b, s, sp in CAPTIONS:
        if a <= t < b:
            dash = t < 5.0 or 10.0 <= t < 17.0 or 23.5 <= t < 33.0
            y = 1260 if t < 5.0 else (1600 if dash else 1180)
            paste(im, caption_layer(s, sp, dash), y)
    if t >= 37.2:
        paste(im, end_card(), 640, ease((t - 37.4) / 0.5))
    if t > DUR - 0.4:
        k = (DUR - t) / 0.4
        im = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, k)
    return im.convert("RGB")


def main():
    n0, n1 = int(T0 * FPS), int(T1 * FPS)
    if OUT.endswith(".png"):
        render(T0).save(OUT)
        return
    p = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i",
        "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "libx264", "-crf",
        "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac",
        "-movflags", "+faststart", OUT
    ], stdin=subprocess.PIPE)
    for i in range(n0, n1):
        p.stdin.write(render(i / FPS).tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    main()
