#!/usr/bin/env python3
"""Render the news-image-20261204 v4 entry (Friday 4 December 2026).

Draws one 1024x1024 PNG from data/news.json on a 2048x2048 canvas and
downscales once with LANCZOS. No network, no clock, no randomness:
rendering the same inputs twice gives byte-identical output.
"""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "news.json")
MAP_JSON = os.path.join(HERE, "data", "map_land.json")
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "entry.png")

S = 2  # render scale
W = H = 1024

NAVY = (13, 27, 46)
NAVY2 = (19, 38, 64)
GOLD = (217, 164, 65)
PAPER = (251, 248, 242)
CARD_BG = (255, 255, 255)
INK = (20, 24, 30)
GREY = (90, 96, 104)
LIGHT_GREY = (160, 166, 172)
RED = (178, 34, 34)
GREEN = (30, 125, 50)
BLUE = (21, 101, 192)
LINE = (214, 210, 202)

SERIF = os.path.join(FONTS, "PlayfairDisplay-Bold.ttf")
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_fonts = {}


def px(v):
    return int(round(v * S))


def F(size, bold=False, serif=False):
    key = (size, bold, serif)
    if key not in _fonts:
        path = SERIF if serif else (SANS_BOLD if bold else SANS)
        try:
            _fonts[key] = ImageFont.truetype(path, px(size), layout_engine=ImageFont.Layout.RAQM)
        except Exception:
            _fonts[key] = ImageFont.truetype(path, px(size))
    return _fonts[key]


def tw(text, font):
    return font.getlength(text) / S


def th(font):
    asc, desc = font.getmetrics()
    return (asc + desc) / S


def wrap(text, font, max_w):
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        cand = (cur + " " + w).strip()
        if tw(cand, font) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(text, font, max_w, max_lines, min_size, bold=False, serif=False):
    size = font.size / S
    while size > min_size:
        f = F(size, bold=bold, serif=serif)
        lines = wrap(text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        size -= 0.5
    f = F(min_size, bold=bold, serif=serif)
    return f, wrap(text, f, max_w)


def fit_one_line(text, max_w, start, minimum, bold=False, serif=False):
    size = start
    while size > minimum:
        f = F(size, bold=bold, serif=serif)
        if tw(text, f) <= max_w:
            return f
        size -= 0.5
    return F(minimum, bold=bold, serif=serif)


def trunc(text, font, max_w):
    if tw(text, font) <= max_w:
        return text
    while text and tw(text + "…", font) > max_w:
        text = text[:-1]
    return text + "…"


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([px(box[0]), px(box[1]), px(box[2]), px(box[3])],
                        radius=px(r), fill=fill, outline=outline, width=px(width))


def rect(d, box, fill=None, outline=None, width=1):
    d.rectangle([px(box[0]), px(box[1]), px(box[2]), px(box[3])],
                fill=fill, outline=outline, width=px(width))


def ell(d, box, fill=None, outline=None, width=1):
    d.ellipse([px(box[0]), px(box[1]), px(box[2]), px(box[3])],
              fill=fill, outline=outline, width=px(width))


def poly(d, pts, fill=None, outline=None):
    d.polygon([(px(x), px(y)) for x, y in pts], fill=fill, outline=outline)


def line(d, pts, fill, width=1):
    d.line([(px(x), px(y)) for x, y in pts], fill=fill, width=px(width))


def text(d, xy, s, font, fill, anchor="la"):
    d.text((px(xy[0]), px(xy[1])), s, font=font, fill=fill, anchor=anchor)


def ctext(d, cx, y, s, font, fill):
    text(d, (cx, y), s, font, fill, anchor="ma")


def scene_number(d, box, number, color=(255, 255, 255)):
    """Big number centred inside a scene box (x, y, w, h) in 1x px."""
    x, y, w, h = box
    size = h * 0.62
    while size > 10:
        f = F(size, bold=True)
        if tw(number, f) <= w * 0.88 and th(f) <= h * 0.8:
            break
        size -= 1
    f = F(size, bold=True)
    # soft dark plate behind the number for legibility
    nw, nh = tw(number, f), th(f)
    pad = 6
    rrect(d, (x + w / 2 - nw / 2 - pad, y + h / 2 - nh / 2 - pad + 1,
              x + w / 2 + nw / 2 + pad, y + h / 2 + nh / 2 + pad - 1),
          4, fill=(0, 0, 0, 90))
    ctext(d, x + w / 2, y + h / 2 - nh / 2, number, f, color)


def draw_scene(d, key, box):
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2
    if key == "papua":
        # Burning house, people running (lead scene; box is wide, number 62
        # is drawn centred on top afterwards, so keep the middle clear).
        rect(d, (x, y, x + w, y + h), fill=(46, 26, 20))
        rect(d, (x, y + h * 0.86, x + w, y + h), fill=(28, 16, 12))
        # house, left
        hx0, hx1 = x + w * 0.05, x + w * 0.30
        hy0, hy1 = y + h * 0.52, y + h * 0.88
        rect(d, (hx0, hy0, hx1, hy1), fill=(120, 70, 40))
        poly(d, [(hx0 - w * 0.02, hy0), (hx1 + w * 0.02, hy0),
                 (x + w * 0.175, y + h * 0.34)], fill=(90, 40, 30))
        rect(d, (hx0 + w * 0.04, hy0 + h * 0.10, hx0 + w * 0.10, hy0 + h * 0.26),
             fill=(255, 200, 80))
        rect(d, (x + w * 0.20, hy0 + h * 0.22, x + w * 0.25, hy1), fill=(40, 20, 12))
        # flames over the roof
        poly(d, [(x + w * 0.08, y + h * 0.42), (x + w * 0.13, y + h * 0.42),
                 (x + w * 0.155, y + h * 0.12), (x + w * 0.18, y + h * 0.42),
                 (x + w * 0.23, y + h * 0.42), (x + w * 0.155, y + h * 0.30)],
             fill=(230, 110, 30))
        poly(d, [(x + w * 0.12, y + h * 0.42), (x + w * 0.16, y + h * 0.42),
                 (x + w * 0.155, y + h * 0.26), (x + w * 0.19, y + h * 0.42)],
             fill=(250, 200, 60))
        ell(d, (x + w * 0.10, y + h * 0.04, x + w * 0.20, y + h * 0.14),
            fill=(120, 110, 105))
        # two running figures, right
        for fx, col in [(0.72, (240, 220, 200)), (0.86, (200, 210, 230))]:
            fx0 = x + w * fx
            ell(d, (fx0 - 3, y + h * 0.52, fx0 + 3, y + h * 0.60), fill=col)
            poly(d, [(fx0 - 3, y + h * 0.60), (fx0 + 3, y + h * 0.60),
                     (fx0 + 6, y + h * 0.80), (fx0 - 2, y + h * 0.80)], fill=col)
            line(d, [(fx0 + 2, y + h * 0.80), (fx0 + 9, y + h * 0.94)], fill=col, width=2)
            line(d, [(fx0, y + h * 0.80), (fx0 - 7, y + h * 0.92)], fill=col, width=2)
    elif key == "payrolls":
        # Factory with a barred closed door; two workers carrying boxes away.
        rect(d, (x, y, x + w, y + h), fill=(168, 198, 220))
        rect(d, (x, y + h * 0.88, x + w, y + h), fill=(90, 96, 104))
        # factory
        rect(d, (x + w * 0.03, y + h * 0.30, x + w * 0.52, y + h * 0.88),
             fill=(52, 64, 84))
        poly(d, [(x + w * 0.03, y + h * 0.30), (x + w * 0.275, y + h * 0.10),
                 (x + w * 0.52, y + h * 0.30)], fill=(40, 50, 66))
        rect(d, (x + w * 0.44, y + h * 0.06, x + w * 0.48, y + h * 0.22),
             fill=(70, 76, 84))
        rect(d, (x + w * 0.10, y + h * 0.45, x + w * 0.16, y + h * 0.57),
             fill=(20, 24, 30))
        # closed door, barred (kept right of the badge zone)
        rect(d, (x + w * 0.32, y + h * 0.55, x + w * 0.42, y + h * 0.88),
             fill=(24, 28, 36))
        line(d, [(x + w * 0.32, y + h * 0.55), (x + w * 0.42, y + h * 0.88)],
             fill=(217, 164, 65), width=2)
        # workers with cardboard boxes
        for fx in (0.62, 0.82):
            fx0 = x + w * fx
            ell(d, (fx0 - 3, y + h * 0.42, fx0 + 3, y + h * 0.50), fill=(30, 30, 36))
            poly(d, [(fx0 - 3, y + h * 0.50), (fx0 + 3, y + h * 0.50),
                     (fx0 + 5, y + h * 0.70), (fx0 - 2, y + h * 0.70)],
                 fill=(30, 30, 36))
            rect(d, (fx0 + 4, y + h * 0.52, fx0 + 18, y + h * 0.66),
                 fill=(180, 140, 90))
            line(d, [(fx0, y + h * 0.70), (fx0 - 5, y + h * 0.88)], fill=(30, 30, 36), width=2)
            line(d, [(fx0 + 3, y + h * 0.70), (fx0 + 8, y + h * 0.88)], fill=(30, 30, 36), width=2)
    elif key == "rbi":
        # Bank building with a big 6% signboard on its front.
        rect(d, (x, y, x + w, y + h), fill=(18, 44, 84))
        rect(d, (x + w * 0.20, y + h * 0.78, x + w * 0.80, y + h * 0.86),
             fill=(210, 205, 195))
        rect(d, (x + w * 0.16, y + h * 0.86, x + w * 0.84, y + h * 0.94),
             fill=(190, 185, 175))
        poly(d, [(x + w * 0.22, y + h * 0.30), (x + w * 0.78, y + h * 0.30),
                 (x + w * 0.50, y + h * 0.14)], fill=(217, 164, 65))
        rect(d, (x + w * 0.22, y + h * 0.30, x + w * 0.78, y + h * 0.38),
             fill=(217, 164, 65))
        for i in range(4):
            bx = x + w * (0.26 + i * 0.15)
            rect(d, (bx, y + h * 0.38, bx + w * 0.045, y + h * 0.78),
                 fill=(240, 235, 220))
        rect(d, (x + w * 0.22, y + h * 0.74, x + w * 0.78, y + h * 0.80),
             fill=(240, 235, 220))
        # 6% signboard hung on the front
        rrect(d, (x + w * 0.40, y + h * 0.42, x + w * 0.60, y + h * 0.62), 3,
              fill=(255, 255, 255))
        ctext(d, cx, y + h * 0.44, "6%", F(14, bold=True), (30, 125, 50))
        # small flag on the pediment
        line(d, [(cx, y + h * 0.02), (cx, y + h * 0.14)], fill=(240, 235, 220), width=2)
        poly(d, [(cx, y + h * 0.02), (cx + w * 0.06, y + h * 0.05),
                 (cx, y + h * 0.08)], fill=(217, 164, 65))
    elif key == "tsmc":
        # Construction crane lifting a wafer; a finished wafer on the ground.
        rect(d, (x, y, x + w, y + h), fill=(10, 52, 60))
        rect(d, (x, y + h * 0.85, x + w, y + h), fill=(6, 40, 46))
        # building frame under construction, right
        rect(d, (x + w * 0.55, y + h * 0.55, x + w * 0.90, y + h * 0.85),
             fill=(24, 80, 88))
        rect(d, (x + w * 0.60, y + h * 0.62, x + w * 0.68, y + h * 0.70),
             fill=(140, 220, 220))
        rect(d, (x + w * 0.74, y + h * 0.62, x + w * 0.82, y + h * 0.70),
             fill=(140, 220, 220))
        # crane, left (kept clear of the top-right status pill)
        rect(d, (x + w * 0.10, y + h * 0.10, x + w * 0.14, y + h * 0.85),
             fill=(240, 190, 60))
        rect(d, (x + w * 0.05, y + h * 0.10, x + w * 0.45, y + h * 0.16),
             fill=(240, 190, 60))
        rect(d, (x + w * 0.05, y + h * 0.16, x + w * 0.10, y + h * 0.24),
             fill=(60, 60, 66))
        line(d, [(x + w * 0.35, y + h * 0.16), (x + w * 0.35, y + h * 0.45)],
             fill=(220, 220, 220), width=2)
        rect(d, (x + w * 0.33, y + h * 0.45, x + w * 0.37, y + h * 0.50),
             fill=(220, 220, 220))
        # wafer hanging from the hook (a true circle, not a flat ellipse)
        ell(d, (x + w * 0.325, y + h * 0.50, x + w * 0.375, y + h * 0.75),
            fill=(200, 210, 215))
        line(d, [(x + w * 0.35, y + h * 0.50), (x + w * 0.35, y + h * 0.75)],
             fill=(150, 160, 165), width=1)
        line(d, [(x + w * 0.325, y + h * 0.625), (x + w * 0.375, y + h * 0.625)],
             fill=(150, 160, 165), width=1)
        # finished wafer on the ground, right of the crane
        ell(d, (x + w * 0.44, y + h * 0.62, x + w * 0.485, y + h * 0.84),
            fill=(200, 210, 215))
        line(d, [(x + w * 0.4625, y + h * 0.62), (x + w * 0.4625, y + h * 0.84)],
             fill=(150, 160, 165), width=1)
    elif key == "kyiv":
        # 13 lit candles in front of a half-mast flag.
        rect(d, (x, y, x + w, y + h), fill=(24, 42, 78))
        rect(d, (x, y, x + w, y + h * 0.45), fill=(38, 66, 120))
        rect(d, (x, y + h * 0.88, x + w, y + h), fill=(16, 28, 52))
        # flagpole + flag at half-mast, top-left
        rect(d, (x + w * 0.06, y + h * 0.08, x + w * 0.075, y + h * 0.62),
             fill=(240, 235, 220))
        rect(d, (x + w * 0.075, y + h * 0.14, x + w * 0.17, y + h * 0.24),
             fill=(38, 110, 200))
        rect(d, (x + w * 0.075, y + h * 0.24, x + w * 0.17, y + h * 0.34),
             fill=(250, 200, 60))
        # 13 candles, right of the badge zone
        for i in range(13):
            bx = x + w * (0.36 + i * 0.047)
            rect(d, (bx, y + h * 0.62, bx + w * 0.018, y + h * 0.88),
                 fill=(240, 235, 220))
            ell(d, (bx - 1, y + h * 0.50, bx + w * 0.018 + 1, y + h * 0.62),
                fill=(255, 220, 100))
    elif key == "sarov":
        # Smoke rising from a nuclear-centre building; officials behind a cordon.
        rect(d, (x, y, x + w, y + h), fill=(88, 96, 106))
        rect(d, (x, y + h * 0.85, x + w, y + h), fill=(60, 64, 70))
        # building + cooling tower
        rect(d, (x + w * 0.05, y + h * 0.42, x + w * 0.42, y + h * 0.85),
             fill=(150, 155, 160))
        poly(d, [(x + w * 0.08, y + h * 0.42), (x + w * 0.18, y + h * 0.42),
                 (x + w * 0.165, y + h * 0.20), (x + w * 0.095, y + h * 0.20)],
             fill=(170, 175, 180))
        rect(d, (x + w * 0.24, y + h * 0.50, x + w * 0.30, y + h * 0.62),
             fill=(70, 76, 84))
        rect(d, (x + w * 0.33, y + h * 0.50, x + w * 0.39, y + h * 0.62),
             fill=(70, 76, 84))
        # smoke drifting right
        ell(d, (x + w * 0.12, y + h * 0.06, x + w * 0.20, y + h * 0.16),
            fill=(225, 225, 225))
        ell(d, (x + w * 0.20, y + h * 0.10, x + w * 0.28, y + h * 0.20),
            fill=(210, 210, 210))
        ell(d, (x + w * 0.28, y + h * 0.14, x + w * 0.36, y + h * 0.24),
            fill=(195, 195, 195))
        # cordon tape
        line(d, [(x + w * 0.55, y + h * 0.70), (x + w * 0.95, y + h * 0.64)],
             fill=(200, 40, 40), width=2)
        # two officials in front
        for fx, col in [(0.62, (24, 32, 48)), (0.80, (48, 40, 30))]:
            fx0 = x + w * fx
            ell(d, (fx0 - 3, y + h * 0.44, fx0 + 3, y + h * 0.52), fill=col)
            poly(d, [(fx0 - 4, y + h * 0.52), (fx0 + 4, y + h * 0.52),
                     (fx0 + 6, y + h * 0.72), (fx0 - 6, y + h * 0.72)], fill=col)
            line(d, [(fx0 + 4, y + h * 0.56), (fx0 + 10, y + h * 0.48)], fill=col, width=2)
    elif key == "bitcoin":
        # A trader at a desk, hands on head, watching a big coin crack and fall.
        rect(d, (x, y, x + w, y + h), fill=(28, 28, 36))
        rect(d, (x, y + h * 0.86, x + w, y + h), fill=(18, 18, 24))
        # desk
        rect(d, (x + w * 0.08, y + h * 0.62, x + w * 0.55, y + h * 0.72),
             fill=(110, 80, 50))
        rect(d, (x + w * 0.12, y + h * 0.72, x + w * 0.15, y + h * 0.86),
             fill=(90, 65, 40))
        # trader, hands on head
        tx0 = x + w * 0.20
        ell(d, (tx0 - 4, y + h * 0.34, tx0 + 4, y + h * 0.46), fill=(230, 200, 170))
        poly(d, [(tx0 - 5, y + h * 0.46), (tx0 + 5, y + h * 0.46),
                 (tx0 + 7, y + h * 0.66), (tx0 - 7, y + h * 0.66)],
             fill=(90, 110, 150))
        line(d, [(tx0 - 4, y + h * 0.50), (tx0 - 9, y + h * 0.38)], fill=(90, 110, 150), width=2)
        line(d, [(tx0 + 4, y + h * 0.50), (tx0 + 9, y + h * 0.38)], fill=(90, 110, 150), width=2)
        # big cracked coin, falling (kept left of the status pill)
        ccx, ccy, cr = x + w * 0.62, y + h * 0.38, h * 0.22
        ell(d, (ccx - cr, ccy - cr, ccx + cr, ccy + cr), fill=(247, 147, 26),
            outline=(255, 200, 90), width=2)
        line(d, [(ccx - cr * 0.6, ccy - cr * 0.5), (ccx, ccy),
                 (ccx + cr * 0.5, ccy + cr * 0.6)], fill=(120, 70, 10), width=2)
        # falling motion: two short streaks + one small coin below
        line(d, [(ccx - cr * 0.8, ccy + cr + 3), (ccx - cr * 0.8, ccy + cr + 9)],
             fill=(200, 200, 210), width=2)
        line(d, [(ccx + cr * 0.6, ccy + cr + 2), (ccx + cr * 0.6, ccy + cr + 8)],
             fill=(200, 200, 210), width=2)
        ell(d, (ccx - 4, y + h * 0.72, ccx + 4, y + h * 0.80), fill=(247, 147, 26))
    elif key == "gaza":
        # Tents in the rain: one tent sagging under the water, puddles.
        rect(d, (x, y, x + w, y + h), fill=(44, 78, 86))
        for i in range(7):
            rx = x + w * (0.05 + i * 0.14)
            line(d, [(rx, y + 2), (rx - 4, y + h * 0.45)], fill=(180, 210, 220), width=2)
        rect(d, (x, y + h * 0.88, x + w, y + h), fill=(30, 55, 62))
        # puddles
        ell(d, (x + w * 0.30, y + h * 0.90, x + w * 0.46, y + h * 0.97),
            fill=(120, 160, 175))
        ell(d, (x + w * 0.68, y + h * 0.91, x + w * 0.80, y + h * 0.97),
            fill=(120, 160, 175))
        # left tent, standing
        poly(d, [(x + w * 0.30, y + h * 0.88), (x + w * 0.46, y + h * 0.88),
                 (x + w * 0.38, y + h * 0.45)], fill=(200, 190, 160))
        # middle tent, sagging under water (flattened, leaning)
        poly(d, [(x + w * 0.52, y + h * 0.88), (x + w * 0.70, y + h * 0.88),
                 (x + w * 0.64, y + h * 0.60), (x + w * 0.58, y + h * 0.66)],
             fill=(180, 168, 138))
        # right tent, standing
        poly(d, [(x + w * 0.74, y + h * 0.88), (x + w * 0.90, y + h * 0.88),
                 (x + w * 0.82, y + h * 0.45)], fill=(200, 190, 160))
        # dark doorway on the left tent
        poly(d, [(x + w * 0.36, y + h * 0.88), (x + w * 0.40, y + h * 0.88),
                 (x + w * 0.38, y + h * 0.68)], fill=(60, 50, 40))
    elif key == "riyadh":
        # Night sky, missile with trail, warning sirens on the rooftops.
        rect(d, (x, y, x + w, y + h), fill=(12, 20, 44))
        ell(d, (x + w * 0.08, y + h * 0.10, x + w * 0.10, y + h * 0.14),
            fill=(255, 255, 255))
        ell(d, (x + w * 0.30, y + h * 0.06, x + w * 0.32, y + h * 0.10),
            fill=(255, 255, 255))
        # skyline
        for bx, bh in [(0.05, 0.50), (0.20, 0.62), (0.36, 0.45), (0.52, 0.58)]:
            rect(d, (x + w * bx, y + h * (1 - bh), x + w * (bx + 0.13), y + h),
                 fill=(40, 56, 88))
        rect(d, (x + w * 0.08, y + h * 0.60, x + w * 0.11, y + h * 0.68),
             fill=(255, 220, 120))
        rect(d, (x + w * 0.40, y + h * 0.66, x + w * 0.43, y + h * 0.74),
             fill=(255, 220, 120))
        # missile trail (curved) + missile, centre-left of the status pill
        line(d, [(x + w * 0.12, y + h * 0.52), (x + w * 0.28, y + h * 0.34),
                 (x + w * 0.42, y + h * 0.26), (x + w * 0.52, y + h * 0.22)],
             fill=(255, 180, 80), width=2)
        poly(d, [(x + w * 0.52, y + h * 0.22), (x + w * 0.58, y + h * 0.18),
                 (x + w * 0.58, y + h * 0.26)], fill=(255, 220, 120))
        rect(d, (x + w * 0.46, y + h * 0.19, x + w * 0.52, y + h * 0.25),
             fill=(240, 240, 240))
        poly(d, [(x + w * 0.46, y + h * 0.19), (x + w * 0.42, y + h * 0.16),
                 (x + w * 0.42, y + h * 0.28), (x + w * 0.46, y + h * 0.25)],
             fill=(255, 140, 60))
        # warning sirens: red beacons with a halo, on two rooftops
        for sx, sy in [(0.20, 0.36), (0.48, 0.40)]:
            ell(d, (x + w * sx - 7, y + h * sy - 7, x + w * sx + 7, y + h * sy + 7),
                fill=(255, 60, 60, 90))
            ell(d, (x + w * sx - 3, y + h * sy - 3, x + w * sx + 3, y + h * sy + 3),
                fill=(255, 60, 60))
    elif key == "heatwave":
        # A big sun over rooftops; a figure sheltering under a tree.
        rect(d, (x, y, x + w, y + h), fill=(248, 214, 168))
        # sun, top-left (kept small enough that no ray leaves the scene)
        sx, sy, sr = x + w * 0.20, y + h * 0.32, h * 0.20
        ell(d, (sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 140, 40))
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            line(d, [(sx + sr * 1.15 * math.cos(a), sy + sr * 1.15 * math.sin(a)),
                     (sx + sr * 1.45 * math.cos(a), sy + sr * 1.45 * math.sin(a))],
                 fill=(255, 180, 80), width=2)
        # rooftops along the bottom
        poly(d, [(x + w * 0.05, y + h * 0.88), (x + w * 0.30, y + h * 0.88),
                 (x + w * 0.175, y + h * 0.62)], fill=(120, 60, 40))
        rect(d, (x + w * 0.08, y + h * 0.88, x + w * 0.27, y + h), fill=(90, 45, 35))
        poly(d, [(x + w * 0.34, y + h * 0.88), (x + w * 0.58, y + h * 0.88),
                 (x + w * 0.46, y + h * 0.66)], fill=(140, 70, 45))
        rect(d, (x + w * 0.37, y + h * 0.88, x + w * 0.55, y + h), fill=(100, 50, 38))
        # tree + figure in its shade, right
        rect(d, (x + w * 0.82, y + h * 0.55, x + w * 0.84, y + h * 0.88),
             fill=(90, 60, 30))
        ell(d, (x + w * 0.74, y + h * 0.34, x + w * 0.92, y + h * 0.60),
            fill=(80, 140, 60))
        fx0 = x + w * 0.78
        ell(d, (fx0 - 3, y + h * 0.66, fx0 + 3, y + h * 0.74), fill=(60, 50, 45))
        poly(d, [(fx0 - 3, y + h * 0.74), (fx0 + 3, y + h * 0.74),
                 (fx0 + 5, y + h * 0.88), (fx0 - 5, y + h * 0.88)], fill=(60, 50, 45))
    elif key == "japan":
        # Two people standing in front of a courthouse.
        rect(d, (x, y, x + w, y + h), fill=(248, 240, 235))
        # courthouse
        poly(d, [(x + w * 0.10, y + h * 0.24), (x + w * 0.90, y + h * 0.24),
                 (x + w * 0.50, y + h * 0.08)], fill=(205, 195, 180))
        rect(d, (x + w * 0.10, y + h * 0.24, x + w * 0.90, y + h * 0.30),
             fill=(205, 195, 180))
        for cx0 in (0.18, 0.40, 0.62):
            rect(d, (x + w * cx0, y + h * 0.30, x + w * (cx0 + 0.05), y + h * 0.70),
                 fill=(185, 175, 160))
        rect(d, (x + w * 0.10, y + h * 0.70, x + w * 0.90, y + h * 0.80),
             fill=(205, 195, 180))
        rect(d, (x + w * 0.06, y + h * 0.80, x + w * 0.94, y + h * 0.88),
             fill=(185, 175, 160))
        # two people in the foreground (heads + bodies), larger than before
        for fx, col in [(0.35, (200, 120, 130)), (0.62, (90, 110, 150))]:
            fx0 = x + w * fx
            ell(d, (fx0 - 4, y + h * 0.52, fx0 + 4, y + h * 0.62), fill=col)
            poly(d, [(fx0 - 5, y + h * 0.62), (fx0 + 5, y + h * 0.62),
                     (fx0 + 8, y + h * 0.88), (fx0 - 8, y + h * 0.88)], fill=col)
    elif key == "woolworths":
        # A shopping trolley with crossed-out price labels.
        rect(d, (x, y, x + w, y + h), fill=(18, 110, 52))
        rect(d, (x + w * 0.05, y + h * 0.30, x + w * 0.95, y + h * 0.36),
             fill=(12, 80, 40))
        # trolley basket (trapezoid) + handle + wheels
        poly(d, [(x + w * 0.45, y + h * 0.45), (x + w * 0.85, y + h * 0.45),
                 (x + w * 0.80, y + h * 0.78), (x + w * 0.50, y + h * 0.78)],
             fill=(220, 225, 230))
        line(d, [(x + w * 0.40, y + h * 0.40), (x + w * 0.45, y + h * 0.45)],
             fill=(200, 200, 210), width=3)
        ell(d, (x + w * 0.52, y + h * 0.78, x + w * 0.56, y + h * 0.86),
            fill=(30, 30, 36))
        ell(d, (x + w * 0.74, y + h * 0.78, x + w * 0.78, y + h * 0.86),
            fill=(30, 30, 36))
        # price labels in the basket, each crossed out in red
        # (pale yellow so the labels read against the white basket)
        for lx in (0.50, 0.62, 0.74):
            rect(d, (x + w * lx, y + h * 0.48, x + w * (lx + 0.10), y + h * 0.60),
                 fill=(255, 240, 180))
            line(d, [(x + w * lx, y + h * 0.48), (x + w * (lx + 0.10), y + h * 0.60)],
                 fill=(200, 40, 40), width=2)
    elif key == "court":
        # A judge's gavel striking on the bench; sound lines.
        # The judge is drawn large against a lighter panel so the black
        # robe reads on the dark background (it was a near-invisible blob).
        rect(d, (x, y, x + w, y + h), fill=(28, 32, 52))
        # lighter panel behind the judge
        rrect(d, (x + w * 0.28, y + h * 0.06, x + w * 0.56, y + h * 0.68), 4,
              fill=(72, 82, 112))
        # judge behind the bench, left-centre: bigger head, white collar
        jx0 = x + w * 0.42
        ell(d, (jx0 - 5, y + h * 0.24, jx0 + 5, y + h * 0.38), fill=(220, 180, 150))
        poly(d, [(jx0 - 8, y + h * 0.38), (jx0 + 8, y + h * 0.38),
                 (jx0 + 13, y + h * 0.68), (jx0 - 13, y + h * 0.68)],
             fill=(16, 16, 22))
        poly(d, [(jx0 - 4, y + h * 0.38), (jx0 + 4, y + h * 0.38),
                 (jx0, y + h * 0.50)], fill=(245, 245, 240))
        # bench
        rect(d, (x, y + h * 0.68, x + w, y + h * 0.82), fill=(110, 75, 45))
        # gavel: bigger head + thicker handle striking the sound block
        rect(d, (x + w * 0.56, y + h * 0.28, x + w * 0.70, y + h * 0.42),
             fill=(190, 150, 85))
        line(d, [(x + w * 0.63, y + h * 0.42), (x + w * 0.75, y + h * 0.60)],
             fill=(190, 150, 85), width=4)
        rect(d, (x + w * 0.70, y + h * 0.60, x + w * 0.80, y + h * 0.68),
             fill=(140, 105, 60))
        # sound lines radiating from the strike
        line(d, [(x + w * 0.82, y + h * 0.52), (x + w * 0.88, y + h * 0.44)],
             fill=(217, 164, 65), width=2)
        line(d, [(x + w * 0.82, y + h * 0.62), (x + w * 0.90, y + h * 0.60)],
             fill=(217, 164, 65), width=2)
    elif key == "gambia":
        rect(d, (x, y, x + w, y + h), fill=(86, 52, 130))
        rect(d, (cx - w * 0.13, y + h * 0.30, cx + w * 0.13, y + h * 0.92),
             fill=(70, 130, 180), outline=(255, 255, 255), width=2)
        ell(d, (cx - w * 0.13, y + h * 0.24, cx + w * 0.13, y + h * 0.36), fill=(90, 160, 210))
        ell(d, (cx - 5, y + h * 0.10, cx + 5, y + h * 0.20), fill=(255, 255, 255))
        line(d, [(cx, y + h * 0.20), (cx, y + h * 0.26)], fill=(255, 255, 255), width=2)
        rect(d, (x, y + h * 0.92, x + w, y + h), fill=(60, 36, 96))

A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796


def equal_earth(lon_deg, lat_deg):
    lam = math.radians(lon_deg)
    phi = math.radians(lat_deg)
    theta = math.asin(math.sqrt(3) / 2 * math.sin(phi))
    den = math.sqrt(3) / 2 * (9 * A4 * theta ** 8 + 7 * A3 * theta ** 6
                              + 3 * A2 * theta ** 2 + A1)
    xx = lam * math.cos(theta) / den
    yy = A4 * theta ** 9 + A3 * theta ** 7 + A2 * theta ** 3 + A1 * theta
    return xx, yy


def draw_map(d, box, land, pins):
    x, y, w, h = box
    pts = []
    for poly in land["polygons"]:
        for lon, lat in poly:
            pts.append(equal_earth(lon, lat))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    sc = min(w / (max(xs) - min(xs)), h / (max(ys) - min(ys)))
    ox = x + (w - (max(xs) - min(xs)) * sc) / 2 - min(xs) * sc
    oy = y + (h - (max(ys) - min(ys)) * sc) / 2 + max(ys) * sc

    def proj(lon, lat):
        ex, ey = equal_earth(lon, lat)
        return ox + ex * sc, oy - ey * sc

    for poly in land["polygons"]:
        pp = [proj(lon, lat) for lon, lat in poly]
        d.polygon([(px(a), px(b)) for a, b in pp], fill=(176, 190, 204))
    placed = []
    for n, lon, lat in pins:
        tx, ty = proj(lon, lat)
        mx, my = tx, ty
        for dx, dy in [(0, -10), (0, 10), (10, 0), (-10, 0), (0, -16), (0, 16), (14, -8), (-14, 8)]:
            if all((mx - qx) ** 2 + (my - qy) ** 2 >= 13 ** 2 for qx, qy in placed):
                break
            mx, my = tx + dx, ty + dy
        if (mx, my) != (tx, ty):
            line(d, [(tx, ty), (mx, my)], fill=RED, width=1)
        ell(d, (mx - 5.5, my - 5.5, mx + 5.5, my + 5.5), fill=RED, outline=(255, 255, 255), width=1)
        ctext(d, mx, my - 3.5, str(n), F(7, bold=True), (255, 255, 255))
        placed.append((mx, my))


def pill(d, x, y, s, font, fill, fg=(255, 255, 255)):
    twd = tw(s, font)
    pad = 5
    rrect(d, (x, y, x + twd + pad * 2, y + th(font) + 5), 4, fill=fill)
    text(d, (x + pad, y + 2.5), s, font, fg)
    return twd + pad * 2


def draw_card(d, card, x, y, w, h, lead=False):
    rect(d, (x, y, x + w, y + h), fill=CARD_BG, outline=LINE, width=1)
    scene_h = 63 if not lead else h
    if lead:
        sw = int(w * 0.55)
        draw_scene(d, card["scene"], (x, y, sw, h))
        scene_number(d, (x, y, sw, h), card["scene_number"])
        tx = x + sw + 12
        twd = w - sw - 24
        pill(d, tx, y + 8, card["status"], F(10, bold=True),
             GREEN if card["status"] == "CONFIRMED" else BLUE)
        text(d, (tx, y + 26), card["kicker"], F(10, bold=True), RED)
        hf, hl = fit_lines(card["headline"], F(22, serif=True), twd, 2, 20, serif=True)
        yy = y + 40
        for ln in hl:
            text(d, (tx, yy), ln, hf, INK)
            yy += th(hf) + 2
        df, dl = fit_lines(card["detail"], F(11), twd, 2, 9)
        for ln in dl:
            text(d, (tx, yy), ln, df, (60, 64, 70))
            yy += th(df) + 2
        yy += 2
        why = "WHY IT MATTERS: " + card["why"]
        wf = fit_one_line(why, twd, 10, 8.5)
        text(d, (tx, yy), why, wf, (60, 64, 70))
        yy += th(wf) + 4
        src = " • ".join(card["sources"])
        if card.get("time_utc"):
            src += " — " + card["time_utc"] + " UTC"
        text(d, (tx, yy), trunc(src, F(9), twd), F(9), GREY)
        pill(d, x + 8, y + h - 22, card["badge"], F(14, bold=True), RED)
        return
    draw_scene(d, card["scene"], (x, y, w, scene_h))
    pill(d, x + w - 8 - tw(card["status"], F(10, bold=True)) - 10, y + 5,
         card["status"], F(10, bold=True),
         GREEN if card["status"] == "CONFIRMED" else BLUE)
    # badge pill fully inside the scene, bottom-left
    pill(d, x + 8, y + scene_h - 22, card["badge"], F(14, bold=True), RED)
    yy = y + scene_h + 2
    text(d, (x + 8, yy), card["kicker"], F(7.5, bold=True), RED)
    yy += th(F(7.5, bold=True))
    hf, hl = fit_lines(card["headline"], F(18, serif=True), w - 16, 1, 18, serif=True)
    for ln in hl:
        text(d, (x + 8, yy), ln, hf, INK)
        yy += th(hf)
    df = fit_one_line(card["detail"], w - 16, 7.5, 7)
    text(d, (x + 8, yy), card["detail"], df, (60, 64, 70))
    yy += th(df)
    why = "WHY IT MATTERS: " + card["why"]
    wf = fit_one_line(why, w - 16, 7.5, 7)
    text(d, (x + 8, yy), why, wf, (60, 64, 70))
    yy += th(wf)
    src = " • ".join(card["sources"])
    if card.get("time_utc"):
        src += " — " + card["time_utc"] + " UTC"
    text(d, (x + 8, yy), trunc(src, F(7), w - 16), F(7), GREY)


def main():
    with open(DATA, encoding="utf-8") as f:
        news = json.load(f)
    with open(MAP_JSON, encoding="utf-8") as f:
        land = json.load(f)
    cards = {c["id"]: c for c in news["cards"]}
    img = Image.new("RGB", (px(W), px(H)), PAPER)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- header ----
    rect(d, (0, 0, W, 132), fill=NAVY)
    text(d, (12, 10), "THE WORLD TODAY  •  23 STORIES  •  FRIDAY EDITION",
         F(10, bold=True), GOLD)
    mast = F(70, serif=True)
    text(d, (12, 14), "Friday 4 December 2026", mast, (255, 255, 255))
    text(d, (1012, 14), "23", F(30, bold=True), GOLD, anchor="ra")
    text(d, (1012, 46), "STORIES TODAY", F(9, bold=True), GOLD, anchor="ra")
    text(d, (12, 102), "23 STORIES • 6 CONTINENTS • TIMES UTC", F(12, bold=True),
         (255, 255, 255))
    text(d, (12, 116), news["deck"], F(13), (200, 208, 220))

    # ---- strip: IN NUMBERS ----
    rect(d, (0, 132, W, 168), fill=(255, 255, 255))
    line(d, [(0, 168), (W, 168)], fill=LINE, width=1)
    text(d, (12, 144), "IN NUMBERS", F(10, bold=True), NAVY)
    sx = 150
    for item in news["strip"]:
        nf = F(22, bold=True)
        text(d, (sx, 136), item["number"], nf, NAVY)
        nx = sx + tw(item["number"], nf) + 2
        text(d, (nx, 136), str(item["card"]), F(9, bold=True), RED)
        text(d, (sx, 158), item["caption"], F(8, bold=True), GREY)
        sx += 142

    # ---- cards ----
    rows = [(168, [1, 2]), (294, [3, 4, 5]), (420, [6, 7, 8]),
            (546, [9, 10, 11]), (672, [12, 13])]
    col_x = [12, 348, 684]
    cw = 328
    ch = 126
    for ry, ids in rows:
        if len(ids) == 2 and ids[0] == 1:
            draw_card(d, cards[1], 12, ry, 664, ch, lead=True)
            draw_card(d, cards[2], 684, ry, cw, ch)
        elif len(ids) == 2:
            draw_card(d, cards[12], 12, ry, cw, ch)
            draw_card(d, cards[13], 348, ry, cw, ch)
            # region tally panel
            px0, py0 = 684, ry
            rect(d, (px0, py0, px0 + cw, py0 + ch), fill=(255, 255, 255),
                 outline=LINE, width=1)
            text(d, (px0 + 10, py0 + 6), "WHERE THE NEWS FELL", F(10, bold=True), NAVY)
            yy = py0 + 22
            for region, n in news["region_tally"]:
                text(d, (px0 + 10, yy), region, F(9, bold=True), INK)
                text(d, (px0 + cw - 10, yy), str(n), F(9, bold=True), RED, anchor="ra")
                line(d, [(px0 + 10, yy + 10), (px0 + cw - 10, yy + 10)],
                     fill=(232, 228, 220), width=1)
                yy += 12
        else:
            for cx, cid in zip(col_x, ids):
                draw_card(d, cards[cid], cx, ry, cw, ch)

    # ---- map band ----
    text(d, (12, 800), "WHERE IT HAPPENED", F(10, bold=True), NAVY)
    draw_map(d, (12, 812, 218, 96), land,
             [(c["id"], c["lon"], c["lat"]) for c in news["cards"]])
    lx = [520, 770]
    ly = 812
    locs = news["map_locations"]
    for i, loc in enumerate(locs):
        col = 0 if i < 7 else 1
        row = i if i < 7 else i - 7
        text(d, (lx[col], ly + row * 13), str(i + 1) + "  " + loc, F(9.5), INK)

    # ---- briefs ----
    text(d, (12, 910), "THE REST OF THE DAY", F(10, bold=True), NAVY)
    text(d, (1012, 910), "10 MORE STORIES  •  23 TOTAL", F(10, bold=True), RED, anchor="ra")
    for i, b in enumerate(news["briefs"]):
        col = 0 if i < 5 else 1
        row = i if i < 5 else i - 5
        bx = 12 if col == 0 else 512
        by = 920 + row * 12
        tag = b["tag"] + " "
        text(d, (bx, by), tag, F(10, bold=True), RED)
        tx = bx + tw(tag, F(10, bold=True))
        rest = b["text"] + " (" + b["outlet"] + ")"
        text(d, (tx, by), trunc(rest, F(10), (512 if col == 0 else 1012) - tx), F(10), INK)

    # ---- footer ----
    rect(d, (0, 984, W, 1024), fill=NAVY)
    # "NOT 4 DEC" label in bold gold, set apart from the items, so it
    # cannot be misread as "NOTE 4 DEC".
    f_label = "NOT 4 DEC"
    lf = F(10, bold=True)
    text(d, (12, 987), f_label, lf, GOLD)
    text(d, (12 + tw(f_label, lf) + 10, 987),
         "— " + " · ".join(news["not_4_dec"]), F(9.5), (220, 226, 234))
    text(d, (12, 998), "STATUS — CONFIRMED = 2+ outlets  •  REPORTED = 1 outlet  •  "
         "CLAIM = unverified  •  OFFICIAL = agency", F(9.5), (220, 226, 234))
    text(d, (12, 1009),
         "All 23 stories occurred or broke on Friday 4 December 2026 (any time zone). "
         "Illustrations are editorial drawings.", F(9.5), (220, 226, 234))

    small = img.resize((W, H), Image.LANCZOS)
    small.save(OUT, "PNG", optimize=True)


if __name__ == "__main__":
    main()
