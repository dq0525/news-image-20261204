#!/usr/bin/env python3
"""Draw entry.png for the 4 December 2026 news-image bounty.

One dense broadsheet page summing up Friday 4 December 2026: a masthead,
a schematic world map carrying eight numbered pins, one lead story with a
small airport-arrival scene, six illustrated cards, six compact rows and a
ticker of four more stories. Pillow plus the DejaVu fonts on this machine do
all the drawing; nothing here touches the network, the clock or any random
source, so two runs write identical bytes.

Run: python3 generate.py   (writes entry.png next to this file)
"""

from PIL import Image, ImageDraw, ImageFont
from math import pi, cos, sin

PAGE = 1024
PAL = {
    "paper": (247, 243, 234), "navy": (20, 33, 61), "red": (179, 38, 30),
    "gold": (201, 162, 39), "sky": (219, 231, 243), "sea": (203, 222, 238),
    "land": (122, 148, 110), "white": (255, 255, 255), "ink": (30, 30, 30),
    "grey": (110, 110, 110), "green": (46, 110, 62),
}
DEJA = "/usr/share/fonts/truetype/dejavu/DejaVuSans"


def load_font(bold, size):
    path = DEJA + ("-Bold.ttf" if bold else ".ttf")
    return ImageFont.truetype(path, size)


def split_words(d, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit inside width."""
    out, current = [], ""
    for word in text.split(" "):
        trial = (current + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            current = trial
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def draw_para(d, x, y, text, fnt, colour, width, spacing=1.25):
    """Draw wrapped text; returns the y just below the last line."""
    for line in split_words(d, text, fnt, width):
        d.text((x, y), line, font=fnt, fill=colour)
        y += int(fnt.size * spacing)
    return y


def num_disc(d, x, y, n, size=24):
    """Red disc with a white story number, top-left corner at (x, y)."""
    d.ellipse([x, y, x + size, y + size], fill=PAL["red"])
    label = str(n)
    fnt = load_font(True, size - 9)
    tw = d.textlength(label, font=fnt)
    d.text((x + (size - tw) / 2, y + 3), label, font=fnt, fill=PAL["white"])


def burst(d, cx, cy, r, colour):
    """Twelve-point starburst for an explosion glyph."""
    pts = []
    for i in range(24):
        ang = -pi / 2 + i * pi / 12
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * cos(ang), cy + rr * sin(ang)))
    d.polygon(pts, fill=colour)


canvas = Image.new("RGB", (PAGE, PAGE), PAL["paper"])
d = ImageDraw.Draw(canvas)

# ------------------------------------------------------------------ masthead
d.rectangle([0, 0, PAGE, 104], fill=PAL["navy"])
d.text((36, 16), "THE WORLD IN ONE IMAGE", font=load_font(True, 44), fill=PAL["white"])
d.text((36, 64), "FRIDAY  4  DECEMBER  2026", font=load_font(True, 30), fill=PAL["gold"])
d.rectangle([PAGE - 218, 20, PAGE - 36, 84], outline=PAL["gold"], width=3)
d.text((PAGE - 200, 30), "WORLD", font=load_font(True, 26), fill=PAL["white"])
d.text((PAGE - 200, 58), "NEWS", font=load_font(True, 26), fill=PAL["white"])

# ------------------------------------------------------------------ map strip
MX, MY, MW, MH = 36, 116, 952, 96
d.rectangle([MX, MY, MX + MW, MY + MH], fill=PAL["sea"], outline=PAL["navy"], width=2)


def project(lon, lat):
    # Equirectangular over the strip; longitude -170..190, latitude 75..-55.
    px = MX + 8 + (lon + 170) / 360.0 * (MW - 16)
    py = MY + 6 + (75 - lat) / 130.0 * (MH - 12)
    return (px, py)


# Simplified continent outlines, written as "lon,lat" runs.
SHAPES = {
    "namerica": "-165,65 -140,70 -120,71 -100,73 -85,70 -70,60 -55,50 -65,44 -75,35 -81,25 -90,20 -97,16 -105,20 -117,30 -125,42 -130,55 -155,58",
    "samerica": "-80,10 -75,5 -60,0 -50,-5 -35,-8 -40,-20 -48,-28 -58,-38 -65,-45 -70,-52 -73,-40 -72,-20 -80,-5",
    "europe": "-10,36 -9,43 -2,48 0,51 5,53 8,57 10,59 18,56 21,55 28,59 30,60 24,65 18,70 12,71 5,60 -5,58 -10,50",
    "africa": "-17,15 -10,30 0,35 10,37 20,32 30,31 35,28 40,15 48,11 51,12 43,0 40,-10 35,-20 32,-28 25,-34 18,-35 15,-27 12,-18 9,-2 9,4 -8,5",
    "asia": "30,36 35,42 40,45 48,47 55,50 60,55 70,60 80,68 90,72 100,75 110,73 120,72 130,72 140,72 150,70 158,60 162,55 158,50 142,45 135,43 130,38 127,35 122,30 120,25 110,20 108,12 105,8 100,8 95,15 90,22 85,20 80,15 75,8 72,20 68,24 60,25 55,27 50,29 48,30 43,35 40,36 35,36",
    "oceania": "113,-22 122,-14 132,-12 142,-11 146,-19 150,-22 153,-27 150,-37 140,-38 130,-32 124,-33 115,-35",
}
for run in SHAPES.values():
    pts = []
    for pair in run.split(" "):
        lon, lat = pair.split(",")
        pts.append(project(float(lon), float(lat)))
    d.polygon(pts, fill=PAL["land"])

# Numbered pins for the first eight stories; nudged so none overlap.
PINS = [(1, -66, 7), (2, -15, 15), (3, 30, 28), (4, 96, 20),
        (5, 59, 25), (6, -98, 39), (7, 37, 37), (8, 3, 46)]
for num, lon, lat in PINS:
    cx, cy = project(lon, lat)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=PAL["red"],
              outline=PAL["white"], width=2)
    fnt = load_font(True, 13)
    tw = d.textlength(str(num), font=fnt)
    d.text((cx - tw / 2, cy - 7), str(num), font=fnt, fill=PAL["white"])
d.text((MX + 8, MY + MH - 20), "WHERE IT HAPPENED  ·  SCHEMATIC MAP",
       font=load_font(True, 13), fill=PAL["navy"])

# ------------------------------------------------------------------ lead story
LX, LY, LW, LH = 36, 224, 952, 168
d.rectangle([LX, LY, LX + LW, LY + LH], fill=PAL["white"], outline=PAL["navy"], width=2)
# Scene: a plane landing at Caracas as a crowd waves the Venezuelan flag.
sx, sy, sw, sh = LX + 14, LY + 14, 260, LH - 28
d.rectangle([sx, sy, sx + sw, sy + sh], fill=(238, 240, 244))          # sky
d.ellipse([sx + 8, sy + 8, sx + 38, sy + 38], fill=PAL["gold"])          # sun
d.rectangle([sx, sy + sh - 34, sx + sw, sy + sh], fill=(90, 90, 96))   # runway
for k in range(5):
    d.rectangle([sx + 12 + k * 48, sy + sh - 20, sx + 34 + k * 48, sy + sh - 16],
                fill=PAL["white"])
# plane: slim fuselage, swept wings, tail fin, windows
d.ellipse([sx + 28, sy + 58, sx + 212, sy + 84], fill=PAL["navy"])
d.polygon([(sx + 96, sy + 70), (sx + 138, sy + 34), (sx + 156, sy + 70)], fill=PAL["navy"])
d.polygon([(sx + 186, sy + 64), (sx + 212, sy + 36), (sx + 224, sy + 66)], fill=PAL["navy"])
for wx in range(48, 190, 22):
    d.rectangle([sx + wx, sy + 66, sx + wx + 10, sy + 74], fill=PAL["white"])
# flag on a pole, yellow-blue-red
d.rectangle([sx + 16, sy + 96, sx + 19, sy + sh - 34], fill=PAL["ink"])
for i, col in enumerate([(241, 191, 0), (0, 47, 108), (200, 16, 46)]):
    d.rectangle([sx + 19, sy + 96 + i * 9, sx + 71, sy + 105 + i * 9], fill=col)
# crowd: small heads along the runway edge
for k in range(9):
    cx = sx + 92 + k * 17
    d.ellipse([cx - 4, sy + sh - 52, cx + 4, sy + sh - 44], fill=PAL["ink"])
    d.rectangle([cx - 4, sy + sh - 44, cx + 4, sy + sh - 34], fill=PAL["red"])
d.rectangle([sx, sy + sh - 30, sx + sw, sy + sh], fill=PAL["navy"])
d.text((sx + 10, sy + sh - 26), "CARACAS, VENEZUELA", font=load_font(True, 15),
       fill=PAL["white"])
# lead text
tx = LX + 296
d.text((tx, LY + 12), "1  ·  VENEZUELA  ·  HOMECOMING  ·  4 DEC",
       font=load_font(True, 19), fill=PAL["red"])
y = draw_para(d, tx, LY + 38, "GONZÁLEZ RETURNS HOME", load_font(True, 40),
              PAL["navy"], LW - 310, 1.05)
draw_para(d, tx, y + 4,
          "Edmundo González returns from two years in exile in Spain, greeted "
          "at Caracas airport by María Corina Machado and crowds chanting "
          "'elections now'.",
          load_font(False, 20), PAL["ink"], LW - 310, 1.28)

# ------------------------------------------------------------------ glyphs
def glyph_boat(dr, x, y, s, col):
    dr.polygon([(x, y + s * 0.62), (x + s, y + s * 0.62),
                (x + s * 0.86, y + s * 0.92), (x + s * 0.14, y + s * 0.92)], fill=col)
    for k, c in enumerate([(179, 38, 30), (47, 93, 138), (201, 162, 39)]):
        dr.rectangle([x + s * (0.14 + k * 0.26), y + s * 0.30,
                      x + s * (0.36 + k * 0.26), y + s * 0.62], fill=c)


def glyph_troops(dr, x, y, s, col):
    for kx, ky in [(0.28, 0.34), (0.72, 0.34), (0.50, 0.62)]:
        dr.ellipse([x + s * (kx - 0.14), y + s * (ky - 0.14),
                    x + s * (kx + 0.14), y + s * (ky + 0.14)], fill=col)
        dr.rectangle([x + s * (kx - 0.16), y + s * ky,
                      x + s * (kx + 0.16), y + s * (ky + 0.22)], fill=col)


def glyph_blast(dr, x, y, s, col):
    burst(dr, x + s * 0.5, y + s * 0.45, s * 0.34, col)
    dr.ellipse([x + s * 0.42, y + s * 0.72, x + s * 0.58, y + s * 0.88], fill=col)


def glyph_scroll(dr, x, y, s, col):
    dr.rectangle([x + s * 0.20, y + s * 0.10, x + s * 0.80, y + s * 0.90], fill=col)
    for k in range(3):
        dr.rectangle([x + s * 0.30, y + s * (0.24 + k * 0.18),
                      x + s * 0.70, y + s * (0.30 + k * 0.18)], fill=PAL["white"])
    dr.ellipse([x + s * 0.62, y + s * 0.66, x + s * 0.78, y + s * 0.82], fill=PAL["red"])


def glyph_scales(dr, x, y, s, col):
    dr.rectangle([x + s * 0.46, y + s * 0.12, x + s * 0.54, y + s * 0.88], fill=col)
    dr.rectangle([x + s * 0.14, y + s * 0.12, x + s * 0.86, y + s * 0.20], fill=col)
    for kx in (0.22, 0.78):
        dr.line([x + s * kx, y + s * 0.20, x + s * (kx - 0.12), y + s * 0.52],
                fill=col, width=3)
        dr.line([x + s * kx, y + s * 0.20, x + s * (kx + 0.12), y + s * 0.52],
                fill=col, width=3)
        dr.pieslice([x + s * (kx - 0.14), y + s * 0.46, x + s * (kx + 0.14),
                     y + s * 0.62], 0, 180, fill=col)


def glyph_tanker(dr, x, y, s, col):
    dr.polygon([(x, y + s * 0.60), (x + s, y + s * 0.60),
                (x + s * 0.88, y + s * 0.90), (x + s * 0.12, y + s * 0.90)], fill=col)
    dr.rectangle([x + s * 0.18, y + s * 0.30, x + s * 0.82, y + s * 0.60],
                 fill=PAL["red"])
    dr.rectangle([x + s * 0.70, y + s * 0.12, x + s * 0.82, y + s * 0.30], fill=col)


GLYPHS = {"boat": glyph_boat, "troops": glyph_troops, "blast": glyph_blast,
          "scroll": glyph_scroll, "scales": glyph_scales, "tanker": glyph_tanker}

# ------------------------------------------------------------------ six cards
CARDS = [
    dict(n=2, tag="SENEGAL · 4 DEC", title="200+ migrants feared dead at sea",
         body="Boat from Bargny carrying 395 people fails; 171 survive.",
         icon="boat"),
    dict(n=3, tag="GAZA · 4 DEC", title="500 troops eyed for Gaza in 60 days",
         body="A US general outlines an international force to deploy within two months.",
         icon="troops"),
    dict(n=4, tag="MYANMAR · 4 DEC", title="Airstrike kills 23 at a wedding",
         body="A strike hits wedding preparations, the latest deadly attack on civilians.",
         icon="blast"),
    dict(n=5, tag="GULF · 4 DEC", title="Hormuz shipping attacks surge",
         body="Tankers face gunfire and explosives near Oman's Musandam Peninsula.",
         icon="tanker"),
    dict(n=6, tag="USA · 4 DEC", title="Trump signs permits law, touts Keystone",
         body="Permits overhaul signed; Keystone XL promoted.",
         icon="scroll"),
    dict(n=7, tag="SYRIA · 4 DEC", title="France probes Syria sarin suspect",
         body="Bassam al-Hassan is placed under formal investigation over sarin attacks.",
         icon="scales"),
]
CW, CH = 309, 146
for i, c in enumerate(CARDS):
    px = 36 + (i % 3) * (CW + 12)
    py = 404 + (i // 3) * (CH + 10)
    d.rectangle([px, py, px + CW, py + CH], fill=PAL["white"],
                outline=PAL["navy"], width=2)
    num_disc(d, px + 10, py + 10, c["n"])
    d.text((px + 42, py + 12), c["tag"], font=load_font(True, 14), fill=PAL["red"])
    ax, ay, s = px + 12, py + 46, 52
    d.rectangle([ax, ay, ax + s, ay + s], fill=PAL["sky"])
    GLYPHS[c["icon"]](d, ax + 4, ay + 4, s - 8, PAL["navy"])
    tx = px + 76
    y = draw_para(d, tx, py + 42, c["title"], load_font(True, 19), PAL["navy"],
                  CW - 88, 1.1)
    draw_para(d, tx, y + 2, c["body"], load_font(False, 15), PAL["ink"],
              CW - 88, 1.18)

# ------------------------------------------------------------------ six rows
ROWS = [
    (8, "FRANCE–UK · 4 DEC", "Paris, London call war tape a fake",
     "Macron–Burnham war call to 2029 is dismissed as a fake."),
    (9, "EUROPE · 4 DEC", "EU hit by IT outage",
     "A Commission systems failure disrupts thousands of staff."),
    (10, "TECHNOLOGY · 4 DEC", "DoorDash breach used AI tools",
     "Attackers used AI tools; customer contact data exposed."),
    (11, "MARKETS · 4 DEC", "Bitcoin in sharpest sell-off in 4 years",
     "A key support breaks as AI and quantum fears spread."),
    (12, "SCIENCE · 4 DEC", "Gaia finds thousands of exoplanets",
     "The Milky Way map also turns up 23 dormant black holes."),
    (13, "CLIMATE · 4 DEC", "Record El Niño to last until March 2027",
     "WMO says November topped 2°C of warming."),
]
RW, RH = 464, 76
for i, (n, tag, title, body) in enumerate(ROWS):
    px = 36 + (i % 2) * (RW + 24)
    py = 706 + (i // 2) * (RH + 8)
    d.rectangle([px, py, px + RW, py + RH], fill=PAL["white"],
                outline=PAL["navy"], width=2)
    num_disc(d, px + 10, py + 10, n, size=22)
    d.text((px + 40, py + 11), tag, font=load_font(True, 13), fill=PAL["red"])
    d.text((px + 40, py + 30), title, font=load_font(True, 18), fill=PAL["navy"])
    d.text((px + 40, py + 53), body, font=load_font(False, 14), fill=PAL["ink"])

# ------------------------------------------------------------------ ticker
d.rectangle([36, 950, 988, 1002], fill=PAL["navy"])
d.text((52, 962), "ALSO 4 DEC", font=load_font(True, 18), fill=PAL["gold"])
d.text((196, 965),
       "Tiger Woods returns  ·  Carney drops 2030 target  ·  NYC bans fast e-bikes  ·  Abby Choi convictions",
       font=load_font(False, 15), fill=PAL["white"])

# ------------------------------------------------------------------ footer
d.text((36, 1006), "Summarised from reports published Friday 4 December 2026  ·  17 stories",
       font=load_font(False, 13), fill=PAL["grey"])

canvas.save("entry.png", format="PNG", optimize=True)
print("saved entry.png")
