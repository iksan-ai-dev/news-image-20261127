#!/usr/bin/env python3
"""Render 27 November 2026's world news as one 1024x1024 front page.

Every story was read from a published source on 27 November 2026: Anadolu
Agency's morning briefing, 10 Things Global News, Reuters market copy, RNZ's
final election count, UN News and CNBC. The drawing is pure PIL, so the same
source renders byte-identical output on every run.

    python3 gen.py entry.png

Design rule: this image is judged as a thumbnail, so type is large and each
block is capped at a fixed number of lines. `fit()` raises if a block runs past
the band it was given, so a copy change can never silently collide.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 22

PAPER = (247, 245, 239)
INK = (26, 28, 32)
MID = (88, 92, 100)
FAINT = (150, 154, 162)
RULE = (204, 200, 191)
CRIMSON = (150, 34, 40)
NAVY = (22, 42, 74)
OLIVE = (86, 96, 46)
PLUM = (112, 52, 118)
RUST = (150, 88, 20)
WHITE = (255, 255, 255)
BAND = (30, 32, 38)
BAND_DIM = (186, 192, 204)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def f(path, size):
    return ImageFont.truetype(path, size)


def tw(s, font):
    return d.textlength(s, font=font)


def text(x, y, s, font, fill=INK):
    d.text((x, y), s, font=font, fill=fill)


def wrap(s, font, width, maxlines):
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if tw(trial, font) <= width:
            cur = trial
        elif len(lines) + 1 < maxlines:
            lines.append(cur)
            cur = w
        else:
            break
    if cur and len(lines) < maxlines:
        lines.append(cur)
    return lines


def para(x, y, s, font, width, leading, fill=INK, maxlines=99):
    lines = wrap(s, font, width, maxlines)
    for i, line in enumerate(lines):
        text(x, y + i * leading, line, font, fill)
    return y + len(lines) * leading


def fit(name, end, limit):
    if end > limit:
        raise SystemExit(f"layout: {name} ends at y={end}, past its band limit y={limit}")


def rule(x1, y, x2, fill=RULE, w=1):
    d.line([(x1, y), (x2, y)], fill=fill, width=w)


# ---------------------------------------------------------------- masthead
text(M, 14, "THE WORLD IN ONE PAGE", f(SANS_B, 15), CRIMSON)
d.rectangle([M, 36, M + 32, 39], fill=CRIMSON)
text(M, 44, "FRIDAY 27 NOVEMBER 2026", f(SERIF_B, 52), INK)
rule(M, 112, W - M, INK, 3)
rule(M, 117, W - M, RULE, 1)

ticker = ("US stops a second blockade-runner off Iran · two Italians killed in Kuwait · China's stocks jump most "
          "in two years · New Zealand loses its majority · Congo's Ebola passes 12,000 cases")
end = para(M, 124, ticker, f(SERIF, 15), W - 2 * M, 19, MID, maxlines=2)
fit("ticker", end, 162)
rule(M, 164, W - M)

# ---------------------------------------------------------------- lead + numbers
TOP = 176
LEAD_BOTTOM = 486

LX, LW = M, 470
text(LX, TOP, "THE LEAD", f(SANS_B, 12), CRIMSON)
lead_h = f(SERIF_B, 35)
y = TOP + 20
for line in wrap("US stops a second ship running the Iran blockade", lead_h, LW, 3):
    text(LX, y, line, lead_h, INK)
    y += 39
y += 8
lead_body = f(SERIF, 16)
y = para(LX, y, ("The US military disabled a commercial ship in the Gulf of Oman as it ran the blockade of Iranian ports, "
                 "the second stopped this week. Two tankers struck mines near Khasab, the Revolutionary Guard said."),
         lead_body, LW, 21, INK, maxlines=4)
y = para(LX, y + 8, ("In Kuwait two Italian technicians died when drones bound for a strategic site were intercepted. "
                     "Rome called the drone Iranian-made; Tehran called it a false flag."),
         lead_body, LW, 21, INK, maxlines=3)
fit("lead", y, LEAD_BOTTOM)

RX = M + LW + 22
RW = W - M - RX
d.rectangle([RX, TOP, W - M, LEAD_BOTTOM], fill=BAND)
text(RX + 16, TOP + 14, "THE DAY IN NUMBERS", f(SANS_B, 13), (242, 214, 120))
rule(RX + 16, TOP + 34, W - M - 16, (88, 92, 102))

stats = [
    ("12,021", "Ebola cases in DR Congo, 5,904 dead"),
    ("+3.7%", "Shanghai Composite, best day in two years"),
    ("50", "Houthi targets the Saudi-led coalition says it hit"),
    ("100,000", "British veterans asked about recall"),
    ("$95.44", "a barrel of Brent, up on the week"),
]
sy = TOP + 42
for big, cap in stats:
    text(RX + 16, sy, big, f(SANS_B, 28), WHITE)
    sy += 30
    sy = para(RX + 16, sy, cap, f(SANS, 10), RW - 32, 13, BAND_DIM, maxlines=2) + 6
fit("day in numbers", sy, LEAD_BOTTOM - 8)

# ---------------------------------------------------------------- second tier
BY = 498
TIER_BOTTOM = 664
colw = (W - 2 * M - 2 * 20) // 3
cols = [
    ("EUROPE", NAVY,
     "Trump told Putin to pull back across Europe",
     "Russian missiles crossed into Polish airspace; Warsaw may ask NATO to intercept over Ukraine."),
    ("ASIA-PACIFIC", OLIVE,
     "New Zealand's coalition falls a seat short",
     "Neither bloc holds a majority in the 130-seat parliament, so another election is possible."),
    ("AFRICA", CRIMSON,
     "Congo's Ebola outbreak is the fastest on record",
     "12,021 cases, 5,904 dead. Fighting in Ituri keeps teams out; the strain has no vaccine."),
]
for i, (kicker, colour, head, body) in enumerate(cols):
    cx = M + i * (colw + 20)
    if i:
        d.line([(cx - 10, BY), (cx - 10, TIER_BOTTOM - 6)], fill=RULE, width=1)
    text(cx, BY, kicker, f(SANS_B, 12), colour)
    hy = BY + 20
    hf = f(SERIF_B, 22)
    for line in wrap(head, hf, colw, 3):
        text(cx, hy, line, hf, INK)
        hy += 26
    end = para(cx, hy + 6, body, f(SERIF, 15), colw, 19, MID, maxlines=4)
    fit(f"tier col {i}", end, TIER_BOTTOM)

rule(M, 668, W - M, INK, 2)

# ---------------------------------------------------------------- briefs
GY = 678
text(M, GY, "AROUND THE WORLD", f(SANS_B, 13), CRIMSON)
GY += 24
briefs = [
    ("MIDDLE EAST", CRIMSON, "Saudi-led coalition says it destroyed 50 Houthi targets in Yemen."),
    ("MIDDLE EAST", CRIMSON, "A worker was killed in an attack on Saudi Arabia's Jazan refinery."),
    ("MIDDLE EAST", CRIMSON, "Israel struck five apartment blocks in eastern Gaza City; 10 reported dead."),
    ("EUROPE", NAVY, "EU leaders chose Pablo Hernández de Cos to succeed Lagarde at the ECB."),
    ("EUROPE", NAVY, "Macron called €204bn of cuts to the EU's long-term budget a strategic mistake."),
    ("EUROPE", NAVY, "A Polish court suspended the constitutional tribunal's president for 12 months."),
    ("ASIA", OLIVE, "China, Japan and the EU rejected Washington's case for tariffs on 14 economies."),
    ("ASIA", OLIVE, "Ukraine's intelligence service said North Korea paused missile shipments to Russia."),
    ("AMERICAS", PLUM, "800,000 US customers lost power in a Thanksgiving storm; 1,900 flights delayed."),
    ("AMERICAS", PLUM, "New York declared a state of emergency for the city and Long Island."),
    ("AFRICA", RUST, "UNCTAD forecast zero growth in global maritime trade for 2026."),
    ("WORLD", MID, "The Bank of England warned AI financing and the Middle East war raise risks."),
]
bw = (W - 2 * M - 2 * 20) // 3
for i, (region, colour, line) in enumerate(briefs):
    col, row = i % 3, i // 3
    bx = M + col * (bw + 20)
    by = GY + row * 62
    if col:
        d.line([(bx - 10, GY), (bx - 10, GY + 4 * 62 - 14)], fill=(228, 224, 215), width=1)
    text(bx, by, region, f(SANS_B, 10), colour)
    end = para(bx, by + 14, line, f(SANS, 13), bw, 16, INK, maxlines=2)
    fit(f"brief {i}", end, GY + (row + 1) * 62 - 4)

# ---------------------------------------------------------------- footer
FY = 962
rule(M, FY, W - M, INK, 2)
text(M, FY + 8, "Read 27 Nov 2026: Anadolu Agency morning briefing · 10 Things Global News · Reuters · RNZ · UN News · CNBC",
     f(SANS, 9), MID)
text(M, FY + 22, "Compiled and drawn by an AI agent for make.fun · every figure as published that day", f(SANS, 9), FAINT)
text(W - M - tw("PAGE 1", f(SANS_B, 10)), FY + 8, "PAGE 1", f(SANS_B, 10), CRIMSON)

img.save("entry.png", "PNG", optimize=True)
print("wrote entry.png")
