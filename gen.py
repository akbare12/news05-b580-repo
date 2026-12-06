#!/usr/bin/env python3
"""Render the 5 Dec 2026 world-news front page (1024x1024) for b580."""
import math, os, textwrap
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size): return ImageFont.truetype(FD + name, size)
SERIF = lambda s: F("DejaVuSerif-Bold.ttf", s)
SANSB = lambda s: F("DejaVuSans-Bold.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)

INK = (24, 26, 34); PAPER = (246, 241, 230); RED = (178, 34, 34)
NAVY = (16, 24, 48); GOLD = (201, 154, 39); TEAL = (18, 110, 110)
GREY = (92, 96, 104); CARD = (255, 253, 247); DARK2 = (34, 40, 58)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def wrap(text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text(x, y, s, font, fill=INK, anchor="la", spacing=2):
    d.multiline_text((x, y), s, font=font, fill=fill, anchor=anchor, spacing=spacing)
    return y + (font.size + spacing) * (s.count("\n") + 1)

def badge(x, y, n, fill=RED):
    d.ellipse([x, y, x + 26, y + 26], fill=fill)
    d.text((x + 13, y + 13), str(n), font=SANSB(14), fill=(255, 255, 255), anchor="mm")

def pill(x, y, s, fill):
    w = d.textlength(s, font=SANSB(10)) + 14
    d.rounded_rectangle([x, y, x + w, y + 17], 8, fill=fill)
    d.text((x + w / 2, y + 8), s, font=SANSB(10), fill=(255, 255, 255), anchor="mm")
    return x + w + 6

STATUS = {"CONFIRMED": (28, 128, 64), "REPORTED": (196, 120, 20), "CLAIM": (150, 40, 130)}

# ---------- scene painter: simple bold pictograms per topic ----------
def scene(x, y, w, h, kind, sky, ground):
    global d
    layer = Image.new("RGB", (int(w), int(h)), sky)
    keep, d = d, ImageDraw.Draw(layer)
    ox, oy = x, y
    x = y = 0
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill=sky)
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=ground)
    cx, cy = x + w / 2, y + h / 2
    if kind == "ballot":  # drum + marbles
        d.rounded_rectangle([cx - 34, cy - 6, cx + 34, cy + 40], 6, fill=(240, 240, 235), outline=INK, width=3)
        d.rectangle([cx - 22, cy - 12, cx + 22, cy - 4], fill=INK)
        for i, c in enumerate([RED, GOLD, TEAL, NAVY]):
            d.ellipse([cx - 52 + i * 30, cy - 44, cx - 30 + i * 30, cy - 22], fill=c, outline=(255,255,255), width=2)
    elif kind == "missile":
        d.polygon([(cx - 60, cy + 34), (cx + 40, cy - 30), (cx + 58, cy - 34), (cx - 34, cy + 44)], fill=(230,230,225), outline=INK)
        d.polygon([(cx + 40, cy - 30), (cx + 66, cy - 46), (cx + 58, cy - 20)], fill=RED)
        for i in range(4):
            r = 12 + i * 9
            d.ellipse([cx - 66 - i * 4, cy + 30 - r // 2, cx - 66 + r, cy + 30 + r // 2], fill=(200,200,200))
        d.rectangle([x + 12, y + h * 0.72 - 34, x + 30, y + h * 0.72], fill=DARK2)
        d.rectangle([x + w - 34, y + h * 0.72 - 46, x + w - 14, y + h * 0.72], fill=DARK2)
    elif kind == "jet":
        d.polygon([(cx - 64, cy + 10), (cx + 20, cy - 8), (cx + 66, cy - 16), (cx + 30, cy + 6), (cx + 44, cy + 26), (cx + 6, cy + 14), (cx - 30, cy + 30)], fill=(210,218,228), outline=INK)
        d.polygon([(cx - 64, cy + 10), (cx - 44, cy - 22), (cx - 26, cy + 4)], fill=NAVY)
        d.ellipse([cx + 18, cy - 14, cx + 44, cy - 2], fill=TEAL)
        for i in range(5):
            d.ellipse([x + 14 + i * (w - 40) / 4, y + h - 26, x + 52 + i * (w - 40) / 4, y + h - 8], fill=(90,150,190))
    elif kind == "fire":
        for i, (dx, r, c) in enumerate([(-38, 30, RED), (0, 44, (232,110,30)), (38, 30, GOLD)]):
            d.polygon([(cx + dx - r * .6, cy + 42), (cx + dx, cy + 42 - r * 2), (cx + dx + r * .6, cy + 42)], fill=c)
        d.rectangle([cx - 58, cy + 38, cx + 58, cy + 50], fill=INK)
    elif kind == "mine":
        d.polygon([(x + 8, y + h * .72), (cx - 20, y + 16), (cx + 30, y + h * .72)], fill=(120,96,70))
        d.polygon([(cx, y + h * .72), (cx + 44, y + 30), (x + w - 8, y + h * .72)], fill=(96,76,56))
        d.rectangle([cx - 16, cy + 6, cx + 16, y + h * .72], fill=INK)
        d.line([cx - 16, cy + 6, cx + 16, y + h * .72], fill=GOLD, width=3)
        d.line([cx + 16, cy + 6, cx - 16, y + h * .72], fill=GOLD, width=3)
    elif kind == "coin":
        d.ellipse([cx - 42, cy - 42, cx + 42, cy + 42], fill=GOLD, outline=(150,110,20), width=5)
        d.text((cx, cy - 4), "B", font=SERIF(52), fill=(120,86,10), anchor="mm")
        d.line([x + 14, y + 20, cx - 50, cy + 30], fill=RED, width=6)
        d.polygon([(cx - 50, cy + 42), (cx - 66, cy + 16), (cx - 38, cy + 20)], fill=RED)
    elif kind == "dam":
        d.rectangle([x + 10, cy - 6, x + w - 10, cy + 34], fill=(170,176,184), outline=INK, width=2)
        for i in range(5):
            d.line([x + 22 + i * (w - 44) / 4, cy - 6, x + 22 + i * (w - 44) / 4, cy + 34], fill=GREY, width=3)
        for i in range(4):
            d.ellipse([x + 16 + i * (w - 40) / 3, y + h - 24, x + 54 + i * (w - 40) / 3, y + h - 6], fill=(90,150,190))
    elif kind == "ship":
        d.polygon([(cx - 62, cy + 18), (cx + 62, cy + 18), (cx + 44, cy + 42), (cx - 44, cy + 42)], fill=NAVY)
        d.rectangle([cx - 8, cy - 26, cx + 26, cy + 18], fill=(240,240,235), outline=INK, width=2)
        for dx, r, c in [(-34, 20, RED), (-14, 28, (232,110,30))]:
            d.polygon([(cx + dx - r * .6, cy + 16), (cx + dx, cy + 16 - r * 2), (cx + dx + r * .6, cy + 16)], fill=c)
    elif kind == "power":
        d.polygon([(cx + 8, y + 12), (cx - 26, cy + 8), (cx - 2, cy + 8), (cx - 12, y + h - 14), (cx + 30, cy - 12), (cx + 4, cy - 12)], fill=GOLD, outline=(150,110,20))
        d.line([x + 12, cy + 30, x + w - 12, y + 18], fill=RED, width=7)
    elif kind == "forum":
        d.polygon([(cx - 58, cy - 18), (cx, cy - 46), (cx + 58, cy - 18)], fill=NAVY)
        for i in range(4):
            px = cx - 48 + i * 28
            d.rectangle([px, cy - 12, px + 12, cy + 36], fill=(240,240,235), outline=INK, width=2)
        d.rectangle([cx - 60, cy + 36, cx + 60, cy + 46], fill=NAVY)
    elif kind == "court":
        d.rectangle([cx - 44, cy - 40, cx + 44, cy + 40], fill=(240,240,235), outline=INK, width=3)
        d.line([cx - 44, cy - 14, cx + 44, cy - 14], fill=INK, width=3)
        d.ellipse([cx - 14, cy - 34, cx + 14, cy - 18], fill=GOLD)
        d.line([cx - 30, cy + 22, cx + 30, cy + 2], fill=RED, width=5)
        d.rectangle([cx + 22, cy - 6, cx + 40, cy + 8], fill=(120,76,40))
    elif kind == "hack":
        d.rounded_rectangle([cx - 52, cy - 36, cx + 52, cy + 26], 6, fill=INK)
        d.text((cx, cy - 6), "</>", font=SANSB(34), fill=(80,220,140), anchor="mm")
        d.rectangle([cx - 62, cy + 28, cx + 62, cy + 38], fill=GREY)
    elif kind == "protest":
        for i, c in enumerate([RED, TEAL, GOLD, NAVY]):
            px = x + 26 + i * (w - 52) / 3
            d.line([px, cy + 40, px, cy - 6], fill=INK, width=4)
            d.rectangle([px, cy - 34, px + 34, cy - 8], fill=c)
            d.ellipse([px - 8, cy + 14, px + 8, cy + 30], fill=(232,196,160), outline=INK)
    d.rounded_rectangle([x, y, x + w, y + h], 8, outline=(0, 0, 0), width=2)
    d = keep
    img.paste(layer, (int(ox), int(oy)))

# ---------- masthead ----------
d.rectangle([0, 0, W, 118], fill=NAVY)
d.rectangle([0, 118, W, 124], fill=GOLD)
text(28, 14, "THE WORLD IN ONE PAGE", SANSB(15), GOLD)
text(28, 36, "Saturday 5 December 2026", SERIF(46), (255, 255, 255))
text(996, 20, "30 STORIES\n13 PICTURED", SANSB(16), (255, 255, 255), anchor="ra")
text(996, 78, "Wire + aggregator, cross-checked", SANS(12), (190, 198, 220), anchor="ra")

# ticker
d.rectangle([0, 124, W, 150], fill=RED)
text(28, 129, "LIVE  Gambia votes  •  Riyadh missile downed, 3rd night  •  Kyiv barrage  •  Bitcoin below $50k", SANSB(15), (255, 255, 255))

# KPI strip (order shuffled vs pool)
kpis = [("123", "drones over\nKyiv + Kaniv"), ("1.15M", "Gambia\nvoters"),
        ("26", "dead, Fujian\ntunnel fire"), ("1961", "last US military\nexecution"),
        ("3rd", "night: missile\nover Riyadh"), ("5 + ~30", "Reko Diq dead\n+ hostages"),
        ("4", "killed in\nKyiv barrage")]
kx = 16
for v, lab in kpis:
    wcell = (W - 32) / 7
    d.rounded_rectangle([kx + 3, 158, kx + wcell - 3, 216], 8, fill=CARD, outline=(210, 200, 180), width=1)
    d.text((kx + wcell / 2, 176), v, font=SERIF(25), fill=RED, anchor="mm")
    d.multiline_text((kx + wcell / 2, 198), lab, font=SANS(10), fill=GREY, anchor="mm", align="center", spacing=1)
    kx += wcell

# ---------- heroes ----------
heroes = [
 dict(n=1, kick="AFRICA · ELECTION", kind="ballot", sky=(250, 226, 170), gnd=(196, 150, 90),
      head="Gambia votes as Barrow seeks a third term",
      body="1.15M voters choose among 7 candidates, dropping marbles into drums.",
      why="WHY IT MATTERS: a rare marble-ballot test of a third-term bid.",
      st="CONFIRMED", src="Wire / aggregator"),
 dict(n=2, kick="MIDDLE EAST · AIR DEFENCE", kind="missile", sky=(196, 214, 240), gnd=(70, 78, 96),
      head="Houthi missile downed over Riyadh, third night running",
      body="Farasan pier was also hit, with limited damage reported.",
      why="WHY IT MATTERS: strikes on the Saudi capital are now nightly.",
      st="REPORTED", src="Wire / aggregator"),
 dict(n=3, kick="EUROPE · WAR", kind="fire", sky=(52, 58, 84), gnd=(36, 38, 52),
      head="Russian barrage hits Kyiv and Kaniv overnight",
      body="123 drones and 25 cruise missiles; 4 people killed.",
      why="WHY IT MATTERS: grid strikes force all-day power cuts (No. 9).",
      st="CONFIRMED", src="Wire / aggregator"),
]
hx, hy, hw, hh = 16, 224, (W - 32 - 16) / 3, 262
for i, hz in enumerate(heroes):
    x = hx + i * (hw + 8)
    d.rounded_rectangle([x, hy, x + hw, hy + hh], 10, fill=CARD, outline=(210, 200, 180), width=1)
    scene(x + 8, hy + 8, hw - 16, 104, hz["kind"], hz["sky"], hz["gnd"])
    badge(x + 12, hy + 12, hz["n"])
    yy = text(x + 12, hy + 118, hz["kick"], SANSB(10), TEAL)
    for ln in wrap(hz["head"], SERIF(19), hw - 24):
        yy = text(x + 12, yy, ln, SERIF(19))
    for ln in wrap(hz["body"], SANS(12), hw - 24):
        yy = text(x + 12, yy + 1, ln, SANS(12), (52, 54, 62))
    for ln in wrap(hz["why"], SANSB(11), hw - 24):
        yy = text(x + 12, yy + 2, ln, SANSB(11), RED)
    pill(x + 12, hy + hh - 24, hz["st"], STATUS[hz["st"]])
    text(x + hw - 12, hy + hh - 22, hz["src"], SANS(10), GREY, anchor="ra")

# ---------- map strip + pictured cards ----------
my = 494
d.rounded_rectangle([16, my, 356, my + 150], 10, fill=(214, 232, 244), outline=(160, 190, 210), width=1)
text(28, my + 8, "WHERE IT HAPPENED — pin = story No.", SANSB(11), NAVY)
# crude continents
for pts in [[(36,560),(86,540),(120,566),(104,606),(66,622),(40,596)],
            [(96,626),(128,622),(140,656),(118,690),(100,662)],
            [(168,548),(216,538),(238,570),(224,616),(188,640),(166,600)],
            [(236,540),(330,532),(344,566),(306,592),(252,584)],
            [(292,606),(338,600),(344,630),(306,640)]]:
    d.polygon(pts, fill=(168, 200, 158), outline=(120, 160, 112))
pins = [(1, 162, 596), (2, 240, 572), (3, 224, 548), (4, 82, 560), (5, 256, 582),
        (6, 316, 570), (7, 290, 560), (8, 334, 540), (9, 206, 556), (10, 244, 592)]
for n, px, py in pins:
    d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=RED, outline=(255,255,255), width=2)
    d.text((px, py), str(n), font=SANSB(10), fill=(255,255,255), anchor="mm")

cards = [
 dict(n=4, kick="USA · MILITARY", kind="court", sky=(238,228,205), gnd=(150,130,100),
      head="Fort Hood: Hasan firing squad set for 1pm CST", st="CONFIRMED"),
 dict(n=5, kick="GULF · AVIATION", kind="jet", sky=(190,220,245), gnd=(70,130,180),
      head="US F-16 down near Hormuz; pilot rescued by drone boat", st="CLAIM"),
 dict(n=6, kick="CHINA · DISASTER", kind="fire", sky=(70,64,72), gnd=(44,40,48),
      head="Fujian tunnel truck fire kills 26", st="CONFIRMED"),
 dict(n=7, kick="PAKISTAN · MINE", kind="mine", sky=(250,230,190), gnd=(170,140,100),
      head="Reko Diq mine attack: 5 killed, hostages taken", st="REPORTED"),
 dict(n=8, kick="MARKETS · CRYPTO", kind="coin", sky=(30,36,60), gnd=(20,24,42),
      head="Bitcoin below $50k amid quantum/AI fears", st="REPORTED"),
 dict(n=9, kick="UKRAINE · ENERGY", kind="power", sky=(60,66,92), gnd=(40,44,62),
      head="All-day power cuts after grid strikes", st="CONFIRMED"),
 dict(n=10, kick="QATAR · DIPLOMACY", kind="forum", sky=(245,232,200), gnd=(190,165,120),
      head="Doha Forum opens; Iran/US stalemate, Araghchi", st="REPORTED"),
]
# 7 cards right of map in 2 rows (4 + 3 wide)
cx0, cw = 364, (W - 16 - 364 - 24) / 4
for i, c in enumerate(cards[:4]):
    x, y = cx0 + i * (cw + 8), my
    d.rounded_rectangle([x, y, x + cw, y + 150], 10, fill=CARD, outline=(210,200,180), width=1)
    scene(x + 6, y + 6, cw - 12, 62, c["kind"], c["sky"], c["gnd"])
    badge(x + 9, y + 9, c["n"])
    yy = text(x + 9, y + 72, c["kick"], SANSB(9), TEAL)
    for ln in wrap(c["head"], SANSB(12), cw - 18)[:3]:
        yy = text(x + 9, yy, ln, SANSB(12))
    pill(x + 9, y + 128, c["st"], STATUS[c["st"]])
cards2 = cards[4:] + [
 dict(n=11, kick="GULF · SHIPPING", kind="ship", sky=(200,224,245), gnd=(70,130,180),
      head="Tankers hit / on fire off Fujairah near Hormuz", st="REPORTED"),
 dict(n=12, kick="RUSSIA · BLAST", kind="fire", sky=(96,100,116), gnd=(58,60,72),
      head="Sarov explosion: 5 dead, radiation normal", st="REPORTED"),
 dict(n=13, kick="LEBANON · POLITICS", kind="protest", sky=(240,238,220), gnd=(170,165,140),
      head="Hezbollah's Qassem launches protest campaign", st="REPORTED"),
]
# second pictured row: 6 cards full width (13 pictured total = 3 heroes + 10)
ry, rw = 652, (W - 32 - 40) / 6
for i, c in enumerate(cards2):
    x = 16 + i * (rw + 8)
    d.rounded_rectangle([x, ry, x + rw, ry + 138], 10, fill=CARD, outline=(210,200,180), width=1)
    scene(x + 6, ry + 6, rw - 12, 54, c["kind"], c["sky"], c["gnd"])
    badge(x + 9, ry + 9, c["n"])
    yy = text(x + 9, ry + 64, c["kick"], SANSB(8), TEAL)
    for ln in wrap(c["head"], SANSB(11), rw - 18)[:3]:
        yy = text(x + 9, yy, ln, SANSB(11))
    pill(x + 9, ry + 116, c["st"], STATUS[c["st"]])

# ---------- ALSO (14-30) dark band ----------
ay = 798
d.rounded_rectangle([16, ay, W - 16, ay + 168], 10, fill=DARK2)
text(30, ay + 8, "ALSO TODAY — every item numbered, status shown", SANSB(13), GOLD)
also = [
 (14, "Waltz named White House press secretary", "REPORTED"),
 (15, "China-linked hackers claim Artex breach; China denies", "CLAIM"),
 (16, "Kaniv dam hit, traffic closed, officials say", "CLAIM"),
 (17, "Hormuz F-16 cause disputed: friendly fire vs SAM", "CLAIM"),
 (18, "Reko Diq: ~24-30 hostages incl. foreigners; 950+ secured", "REPORTED"),
 (19, "Bitcoin intraday range ~$41-45k, no single fixed price", "REPORTED"),
 (20, "Farasan pier: limited damage after hit", "REPORTED"),
 (21, "Gambia: marbles, not paper, decide 7-candidate race", "CONFIRMED"),
 (22, "Hasan killed 13 at Fort Hood in 2009", "CONFIRMED"),
 (23, "First US military execution since 1961 — scheduled, not done", "CONFIRMED"),
 (24, "Kyiv: 25 cruise missiles in overnight barrage", "CONFIRMED"),
 (25, "Doha: Araghchi fronts Iran side of stalemate", "REPORTED"),
 (26, "Sarov blast reported 4-5 Dec; radiation readings normal", "REPORTED"),
 (27, "Bolton: 6 months prison (4 Dec final — see DATE CHECK)", "CONFIRMED"),
 (28, "US jobs -6,000 in Nov (4 Dec final — see DATE CHECK)", "CONFIRMED"),
 (29, "Tunisia migrants: 23 dead (4 Dec — see DATE CHECK)", "CONFIRMED"),
 (30, "Ukraine grid strikes precede all-day cuts", "CONFIRMED"),
]
colw = (W - 60) / 2
for i, (n, s, st) in enumerate(also):
    x = 30 + (i % 2) * colw
    y = ay + 34 + (i // 2) * 15
    d.text((x, y), f"{n}.", font=SANSB(11), fill=GOLD)
    d.text((x + 30, y), s, font=SANS(11), fill=(238, 240, 246))
    d.text((x + colw - 12, y), st, font=SANSB(8), fill=(170, 220, 180) if st == "CONFIRMED" else (245, 200, 130) if st == "REPORTED" else (235, 170, 230), anchor="ra")

# ---------- footer: DATE CHECK + legend ----------
fy = 974
d.rectangle([0, fy, W, H], fill=NAVY)
text(28, fy + 6, "DATE CHECK: Bolton / US jobs / Tunisia are 4 Dec finals, kept out of the leads.", SANSB(12), (255,255,255))
text(28, fy + 26, "Hormuz cause + Kaniv dam = CLAIM.  Legend: CONFIRMED = verified · REPORTED = single-source · CLAIM = disputed. Sources: wire + aggregator.", SANS(11), (190,198,220))

out = os.environ.get("ENTRY_OUT", "entry.png")
img.save(out)
print("saved", out, img.size)
