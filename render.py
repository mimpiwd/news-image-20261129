#!/usr/bin/env python3
"""Render the 29 November 2026 world-news front page (1024x1024 PNG).

Fresh build for make.fun news-image-20261129. Deterministic: no timestamps,
no randomness, no network. Run: python3 render.py  -> writes entry.png
next to this file.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

PAPER = (247, 243, 232)
INK = (18, 18, 18)
GOLD = (198, 160, 38)
RED = (168, 32, 26)
NAVY = (26, 48, 84)
TEAL = (14, 92, 84)
RULE = (70, 70, 70)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit `width`."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill=INK, leading=None):
    """Draw wrapped text; returns y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, x1, y, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def kicker_bar(draw, x, y, w, text, bg):
    f = font(SANS_B, 18)
    h = 26
    draw.rectangle([x, y, x + w, y + h], fill=bg)
    draw.text((x + 10, y + 4), text, font=f, fill=(255, 255, 255))
    return y + h


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 36  # margin
    RX = W - MX  # right edge

    # ---- Masthead ----
    f_mast = font(SERIF_B, 80)
    title = "WORLD NEWS"
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, 20), title, font=f_mast, fill=INK)
    rule(d, MX, RX, 112, 3)
    rule(d, MX, RX, 118, 1)

    # ---- Date bar ----
    d.rectangle([MX, 126, RX, 158], fill=GOLD)
    f_date = font(SANS_B, 22)
    d.text((MX + 12, 130), "SUNDAY, 29 NOVEMBER 2026", font=f_date, fill=(20, 20, 20))
    right = "VOL. XI — No. 333"
    d.text((RX - 12 - d.textlength(right, font=f_date), 130), right,
           font=f_date, fill=(20, 20, 20))

    # ---- Lead hero: Hormuz ----
    y = 170
    f_kick = font(SANS_B, 20)
    d.text((MX, y), "STRAIT OF HORMUZ", font=f_kick, fill=RED)
    y += 28
    f_hero = font(SERIF_B, 52)
    y = draw_wrapped(d, MX, y, "TWO TANKERS HIT MINES\nIN HORMUZ", f_hero,
                     RX - MX, leading=58)
    y += 6
    f_body = font(SANS, 19)
    y = draw_wrapped(
        d, MX, y,
        "Iran's navy says a tanker caught fire late Saturday after striking "
        "a mine. The Guards say a second tanker — a supertanker carrying 2m "
        "barrels — hit a mine at dawn.",
        f_body, RX - MX, leading=24)
    assert y <= 374, f"hero overflow: y={y}"
    rule(d, MX, RX, 382, 2)

    # ---- 2x2 panels ----
    panels = [
        ("MYANMAR", RED,
         "70+ KILLED IN MYANMAR STRIKES",
         "Jets hit a wedding in Shan, a school in Magway and homes in "
         "Rakhine on Nov 26 and 28. Twenty-one died at the wedding, five "
         "of them children."),
        ("SPAIN", NAVY,
         "SPAIN VOTES AS FAR RIGHT WAITS",
         "Snap election today: polls put the conservative PP first, with Vox "
         "as likely kingmaker. Polls close at 8pm; first results due an hour "
         "later."),
        ("ISRAEL", TEAL,
         "NETANYAHU OFFERS TOP JOB",
         "To break the deadlock, Netanyahu offers Eisenkot first turn as PM "
         "in a rotation. Talks began Sunday at IDF headquarters in Tel Aviv."),
        ("UKRAINE", RED,
         "SECOND NIGHT OF 1,000 DRONES",
         "Russia says it intercepted 1,017 drones overnight, the second "
         "night over 1,000. At least three were killed, including a mother "
         "in Zaporizhzhia."),
    ]
    col_w = 452
    col_x = [MX, MX + col_w + 24]
    row_y = [394, 546]
    f_phead = font(SANS_B, 23)
    f_pbody = font(SANS, 17)
    for i, (kick, bg, head, body) in enumerate(panels):
        x = col_x[i % 2]
        py = row_y[i // 2]
        kicker_bar(d, x, py, col_w, kick, bg)
        hy = py + 32
        hy = draw_wrapped(d, x, hy, head, f_phead, col_w, leading=29)
        hy = draw_wrapped(d, x, hy + 4, body, f_pbody, col_w, leading=20)
        assert hy <= row_y[i // 2] + 148, f"panel {i} overflow: y={hy}"

    rule(d, MX, RX, 706, 2)

    # ---- Taiwan strip ----
    y = 716
    d.rectangle([MX, y, RX, y + 70], fill=NAVY)
    f_thead = font(SANS_B, 26)
    d.text((MX + 14, y + 7),
           "TAIWAN: DPP DOUBLES ITS SEATS AS KMT HOLDS TAIPEI",
           font=f_thead, fill=(255, 255, 255))
    f_tsub = font(SANS, 18)
    d.text((MX + 14, y + 40),
           "Final count: KMT 11, DPP 10 of 22 — DPP flips Taichung and five more.",
           font=f_tsub, fill=(220, 224, 235))

    # ---- IN BRIEF ----
    y = 796
    f_bhead = font(SANS_B, 22)
    d.text((MX, y), "IN BRIEF", font=f_bhead, fill=INK)
    rule(d, MX + 130, RX, y + 12, 1)
    brief = [
        "Swiss vote on easing arms exports; polls 49–48.",
        "UK: DWP cyber attack confirmed; portals offline.",
        "M5.0 quake hits LA; Delta jet aborts LAX landing.",
        "Chevron refinery fire seconds after LA quake.",
        "Taiwan: Yunlin decided by 173 votes.",
        "Eisenkot 48 seats, Netanyahu 53 — both short of 61.",
        "Spain polls: PP ~31%, PSOE ~28%, Vox ~19%.",
        "Houthis claim five strikes on Saudi targets.",
    ]
    f_brief = font(SANS, 16)
    for i, item in enumerate(brief):
        bx = col_x[i % 2]
        by = 828 + (i // 2) * 40
        text = "•  " + item
        assert d.textlength(text, font=f_brief) <= col_w, \
            f"brief item {i} too long: {text}"
        d.text((bx, by), text, font=f_brief, fill=INK)
    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    print(f"wrote {OUT} {len(data)} bytes "
          f"sha256={hashlib.sha256(data).hexdigest()}")
    im = Image.open(OUT)
    print(f"size={im.size} mode={im.mode}")


if __name__ == "__main__":
    sys.exit(main())
