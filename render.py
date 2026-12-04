#!/usr/bin/env python3
"""Render entry.png: a one-page summary of the world news of Friday
4 December 2026, for the make.fun bounty news-image-20261204.

This is a build-time tool only. The shipped entry program is main.ts,
which copies the finished entry.png into the output directory (the kit's
rules allow exactly that: the image is one file the repository holds).
Everything drawn here is deterministic: fixed text (see NOTES.md for the
sources), fixed layout, no clock, no randomness, no network.

Canvas: 1024 x 1024 (the gate's maximum). Style: minimalist — pure white
background, modern sans-serif throughout, generous whitespace, one
crimson accent used only for labels and a short masthead segment. One
lead story set large; the other five as clean, well-separated rows so
the key point lands instantly.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (255, 255, 255)
INK = (15, 17, 21)
LEAD_BODY = (50, 56, 66)
BODY = (88, 94, 105)
FAINT = (148, 154, 164)
HAIR = (229, 231, 235)
ACCENT = (197, 26, 44)

FONT_DIR = "/usr/share/fonts/truetype/noto"
SANS = f"{FONT_DIR}/NotoSans-Regular.ttf"
SANS_MED = f"{FONT_DIR}/NotoSans-Medium.ttf"
SANS_SEMI = f"{FONT_DIR}/NotoSans-SemiBold.ttf"
SANS_BOLD = f"{FONT_DIR}/NotoSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def tracked_w(draw, s, f, tracking):
    if not s:
        return 0
    return sum(text_w(draw, ch, f) for ch in s) + tracking * (len(s) - 1)


def tracked(draw, x, y, s, f, tracking, fill):
    for ch in s:
        draw.text((x, y), ch, font=f, fill=fill)
        x += text_w(draw, ch, f) + tracking
    return x - tracking


def wrap(draw, s, f, width):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, f) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, s, f, width, leading, fill):
    for line in wrap(draw, s, f, width):
        draw.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
M = 72              # page margin
CW = W - 2 * M      # content width

# ---------------------------------------------------------------- masthead
y = 50
f_title = font(SANS_BOLD, 38)
tracked(d, M, y, "THE WORLD TODAY", f_title, 7, INK)
y += 50
f_date = font(SANS, 21)
d.text((M, y), "Friday, 4 December 2026", font=f_date, fill=BODY)
credit = "by TianZhen \u00d7 Zco"
f_credit = font(SANS_MED, 20)
d.text((W - M - text_w(d, credit, f_credit), y + 1), credit, font=f_credit, fill=FAINT)
y += 30
d.rectangle([M, y, M + 72, y + 4], fill=ACCENT)
d.line([(M, y + 4), (W - M, y + 4)], fill=HAIR, width=1)
y += 36

# ---------------------------------------------------------------- lead story
f_kicker = font(SANS_BOLD, 17)
tracked(d, M, y, "UKRAINE WAR", f_kicker, 3, ACCENT)
y += 30
y = para(d, M, y, "Russia Bombs Kyiv for a Third Straight Day",
         font(SANS_BOLD, 52), CW, 62, INK)
y += 12
y = para(d, M, y,
         "A shopping centre is hit and at least four killed in the capital; "
         "Wednesday's barrage killed 24 across Ukraine and damaged the German "
         "embassy, as NATO argues over shooting down Russian missiles.",
         font(SANS, 22), CW, 31, LEAD_BODY)
y += 18
d.line([(M, y), (W - M, y)], fill=HAIR, width=1)
y += 18

# ---------------------------------------------------------------- five stories
f_label = font(SANS_BOLD, 14)
f_head = font(SANS_SEMI, 24)
f_body = font(SANS, 18)

stories = [
    ("CLIMATE", "Strongest El Ni\u00f1o on Record Is \u2018Off the Charts\u2019",
     "The WMO says it is the strongest since records began in 1950 and "
     "near-certain to last through March 2027. November was the first month "
     "on record to pass 2\u00b0C of warming."),
    ("ASIA", "Kim Jong Un Ends First State Visit to China",
     "Xi talks end with a pledge of closer ties; Seoul notes Beijing "
     "rejects a nuclear Pyongyang."),
    ("MIDDLE EAST", "LNG Tanker Hit in the Strait of Hormuz",
     "Trump says the US no longer seeks an Iran deal; Tehran vows to "
     "break the US oil blockade."),
    ("NEPAL", "Nepal Declares 3,915 Missing Dead",
     "August's glacier-flood missing are declared dead; the toll rises "
     "to 5,366."),
    ("ISRAEL", "Eisenkot Nears Deal to Replace Netanyahu",
     "Eisenkot seals coalition deals with Bennett and allies; six MPs "
     "defect."),
]

for i, (label, head, body) in enumerate(stories):
    tracked(d, M, y, label, f_label, 3, ACCENT)
    y += 21
    d.text((M, y), head, font=f_head, fill=INK)
    y += 31
    y = para(d, M, y, body, f_body, CW, 24, BODY)
    if i < len(stories) - 1:
        y += 11
        d.line([(M, y), (W - M, y)], fill=HAIR, width=1)
        y += 13

print("content ends at y", y, "of", H)

img.save("entry.png")
print("wrote entry.png")
