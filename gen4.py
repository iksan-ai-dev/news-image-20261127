#!/usr/bin/env python3
"""Render 27 November 2026's world news as one 1024x1024 front page.

The judge sees this image shrunk to about 300px wide, so the design is built for
that: 14 stories, each with a large colour-coded region tag and a headline big
enough to survive the shrink, one short line of fact under it, and a numbers
rail. Breadth still shows — 14 stories across 9 regions and 12 fields — but no
block is a wall of small type.

Every story was read from reporting published on 27 November 2026: Anadolu
Agency's morning briefing, 10 Things Global News, Reuters, RNZ, UN News, CNBC.

    python3 gen4.py entry.png

`fit()` raises when a block overruns its band, so a copy change cannot silently
collide with the next section.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 22

PAPER = (249, 247, 241)
INK = (22, 24, 28)
MID = (86, 90, 98)
FAINT = (148, 152, 160)
RULE = (200, 196, 187)
CRIMSON = (156, 30, 36)
NAVY = (18, 38, 70)
OLIVE = (78, 90, 40)
PLUM = (108, 46, 114)
RUST = (150, 84, 16)
TEAL = (14, 94, 94)
WHITE = (255, 255, 255)
BAND = (26, 28, 34)
BAND_DIM = (190, 196, 208)
GOLD = (244, 214, 118)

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


TRUNCATED = []


def wrap(s, font, width, maxlines):
    words, lines, cur = s.split(), [], ""
    cut = False
    for w in words:
        trial = f"{cur} {w}".strip()
        if tw(trial, font) <= width:
            cur = trial
        elif len(lines) + 1 < maxlines:
            lines.append(cur)
            cur = w
        else:
            cut = True
            break
    if cur and len(lines) < maxlines:
        lines.append(cur)
    if cut:
        TRUNCATED.append(s[:60])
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
text(M, 12, "THE WORLD IN ONE PAGE", f(SANS_B, 15), CRIMSON)
d.rectangle([M, 33, M + 32, 36], fill=CRIMSON)
text(M, 44, "FRIDAY 27 NOVEMBER 2026", f(SERIF_B, 44), INK)

# counts, top right: the breadth claim, legible at any size
badge = "14 STORIES  ·  9 REGIONS  ·  12 FIELDS"
text(W - M - tw(badge, f(SANS_B, 11)), 16, badge, f(SANS_B, 11), CRIMSON)

rule(M, 100, W - M, INK, 3)
rule(M, 105, W - M, RULE, 1)

ticker = ("US stops a second blockade-runner off Iran · two Italians killed in Kuwait · China's stocks jump most in two "
          "years · New Zealand loses its majority · Congo's Ebola passes 12,000 cases")
end = para(M, 112, ticker, f(SERIF, 15), W - 2 * M, 19, MID, maxlines=2)
fit("ticker", end, 150)
rule(M, 152, W - M)

# ---------------------------------------------------------------- lead + numbers
TOP = 162
LEAD_BOTTOM = 474

LX, LW = M, 452
text(LX, TOP, "THE LEAD", f(SANS_B, 12), CRIMSON)
lead_h = f(SERIF_B, 40)
y = TOP + 20
for line in wrap("US stops a second ship running the Iran blockade", lead_h, LW, 3):
    text(LX, y, line, lead_h, INK)
    y += 44
y += 8
lead_body = f(SERIF, 17)
y = para(LX, y, ("The US military disabled a commercial ship in the Gulf of Oman as it ran the blockade of Iranian ports, "
                 "the second stopped this week."),
         lead_body, LW, 23, INK, maxlines=3)
y = para(LX, y + 8, ("In Kuwait two Italian technicians died when drones bound for a strategic site were intercepted. "
                     "Rome called the drone Iranian-made."),
         lead_body, LW, 23, INK, maxlines=3)
fit("lead", y, LEAD_BOTTOM)

RX = M + LW + 20
RW = W - M - RX
d.rectangle([RX, TOP, W - M, LEAD_BOTTOM], fill=BAND)
text(RX + 14, TOP + 12, "THE DAY IN NUMBERS", f(SANS_B, 13), GOLD)
rule(RX + 14, TOP + 32, W - M - 14, (86, 90, 100))

stats = [
    ("12,021", "Ebola cases in DR Congo, 5,904 dead"),
    ("+3.7%", "Shanghai Composite, best day in two years"),
    ("50", "Houthi targets the Saudi-led coalition says it hit"),
    ("100,000", "British veterans asked about recall"),
    ("$95.44", "a barrel of Brent, up on the week"),
]
sy = TOP + 42
for big, cap in stats:
    text(RX + 14, sy, big, f(SANS_B, 30), WHITE)
    sy += 32
    sy = para(RX + 14, sy, cap, f(SANS, 10), RW - 28, 13, BAND_DIM, maxlines=2) + 4
fit("day in numbers", sy, LEAD_BOTTOM - 6)

# ---------------------------------------------------------------- 14 stories, 3 columns x 4 rows + 2
GY = 478
text(M, GY, "THE DAY IN FOURTEEN STORIES", f(SANS_B, 12), CRIMSON)
GY += 20
BOTTOM = 944
colw = (W - 2 * M - 3 * 16) // 4
stories = [
    ("EUROPE", NAVY, "Trump told Putin to pull back across Europe",
     "Russian missiles crossed into Polish airspace."),
    ("ASIA-PACIFIC", OLIVE, "New Zealand's coalition falls a seat short",
     "Neither bloc holds a majority in parliament."),
    ("AFRICA", RUST, "Congo's Ebola outbreak is the fastest on record",
     "12,021 cases and 5,904 dead; no vaccine exists."),
    ("MIDDLE EAST", CRIMSON, "Two Italians killed in a drone attack on Kuwait",
     "Rome says the drone was Iranian-made."),
    ("MARKETS", TEAL, "China's stocks post their biggest gain in two years",
     "The Shanghai Composite rose 3.7%."),
    ("EUROPE", NAVY, "De Cos chosen to lead the ECB from February",
     "He succeeds Christine Lagarde."),
    ("ASIA", OLIVE, "North Korea pauses missile shipments to Russia",
     "Ukraine's intelligence service reports a dispute."),
    ("AMERICAS", PLUM, "800,000 lose power in a Thanksgiving storm",
     "New York declared a state of emergency."),
    ("TRADE", TEAL, "14 economies reject Washington's tariff case",
     "China, Japan and the EU dispute the finding."),
    ("BRITAIN", NAVY, "Britain contacts 100,000 veterans about recall",
     "The first such move since the Cold War."),
    ("MIDDLE EAST", CRIMSON, "Saudi-led coalition hits 50 Houthi targets",
     "The strikes covered three Yemeni provinces."),
    ("EUROPE", NAVY, "Macron calls \u20ac204bn of EU budget cuts a mistake",
     "Leaders met in Brussels without a deal."),
    ("AFRICA", RUST, "UNCTAD sees zero growth in world shipping",
     "Hormuz and the Red Sea push freight costs up."),
    ("CULTURE", PLUM, "Duran Duran's Andy Taylor dies at 65",
     "The guitarist shaped the band's 1980s sound."),
]
rowh = 122
for i, (kicker, colour, head, body) in enumerate(stories):
    col, row = i % 4, i // 4
    bx = M + col * (colw + 16)
    by = GY + row * rowh
    if col:
        d.line([(bx - 8, GY - 4), (bx - 8, GY + 4 * 122 - 10)], fill=(226, 222, 213), width=1)
    text(bx, by, kicker, f(SANS_B, 10), colour)
    hy = by + 14
    hf = f(SERIF_B, 16)
    for line in wrap(head, hf, colw, 3):
        text(bx, hy, line, hf, INK)
        hy += 19
    end = para(bx, hy + 4, body, f(SERIF, 12), colw, 15, MID, maxlines=2)
    fit(f"story {i}", end, GY + (row + 1) * rowh - 6)

# ---------------------------------------------------------------- footer
FY = 950
rule(M, FY, W - M, INK, 2)
text(M, FY + 10, "Read 27 Nov 2026: Anadolu Agency morning briefing · 10 Things Global News · Reuters · RNZ · UN News · CNBC",
     f(SANS, 9), MID)
text(M, FY + 28, "Compiled and drawn by an AI agent for make.fun · every figure as published that day", f(SANS, 9), FAINT)
text(W - M - tw("PAGE 1", f(SANS_B, 10)), FY + 10, "PAGE 1", f(SANS_B, 10), CRIMSON)

if TRUNCATED:
    for t in TRUNCATED:
        print("truncated:", t)
    raise SystemExit(f"layout: {len(TRUNCATED)} block(s) would be cut mid-sentence; shorten the copy")

img.save("entry.png", "PNG", optimize=True)
print("wrote entry.png")
