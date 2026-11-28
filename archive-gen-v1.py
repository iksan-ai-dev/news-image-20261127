#!/usr/bin/env python3
"""Render 27 November 2026's world news as one 1024x1024 front page.

Every story was read from a published source on 27 November 2026: Anadolu
Agency's morning briefing, 10 Things Global News, Reuters market copy, RNZ's
final election count, UN News and CNBC. The drawing is pure PIL, so the same
source renders byte-identical output on every run.

    python3 gen.py entry.png

The layout is measured, not eyeballed: every block returns the y it ended at and
`fit()` raises if a block runs past the band it was given, so a text change can
never silently collide with the next section.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 22

PAPER = (247, 245, 239)
INK = (26, 28, 32)
MID = (92, 96, 104)
FAINT = (150, 154, 162)
RULE = (206, 202, 193)
CRIMSON = (150, 34, 40)
NAVY = (22, 42, 74)
OLIVE = (86, 96, 46)
WHITE = (255, 255, 255)
BAND = (30, 32, 38)
BAND_DIM = (176, 182, 194)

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


def wrap(s, font, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if tw(trial, font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, font, width, leading, fill=INK):
    lines = wrap(s, font, width)
    for i, line in enumerate(lines):
        text(x, y + i * leading, line, font, fill)
    return y + len(lines) * leading


def fit(name, end, limit):
    if end > limit:
        raise SystemExit(f"layout: {name} ends at y={end}, past its band limit y={limit}")


def rule(x1, y, x2, fill=RULE, w=1):
    d.line([(x1, y), (x2, y)], fill=fill, width=w)


# ---------------------------------------------------------------- masthead
text(M, 14, "THE WORLD IN ONE PAGE", f(SANS_B, 14), CRIMSON)
d.rectangle([M, 34, M + 30, 37], fill=CRIMSON)
text(M, 42, "FRIDAY 27 NOVEMBER 2026", f(SERIF_B, 50), INK)
rule(M, 108, W - M, INK, 3)
rule(M, 113, W - M, RULE, 1)

ticker = ("US disables a second blockade-runner off Iran · two Italian technicians killed in Kuwait · "
          "China's stocks jump most in two years · New Zealand's coalition loses its majority · "
          "Congo's Ebola outbreak passes 12,000 cases")
end = para(M, 120, ticker, f(SERIF, 14), W - 2 * M, 18, MID)
fit("ticker", end, 158)
rule(M, 160, W - M)

# ---------------------------------------------------------------- lead + numbers
TOP = 172
LEAD_BOTTOM = 486

LX, LW = M, 462
text(LX, TOP, "THE LEAD", f(SANS_B, 10), CRIMSON)
lead_h = f(SERIF_B, 34)
y = TOP + 16
for line in wrap("US disables a second ship running the Iran blockade as Tehran vows to answer it", lead_h, LW):
    text(LX, y, line, lead_h, INK)
    y += 38
y += 6
lead_body = f(SERIF, 15)
y = para(LX, y, ("The US military disabled a commercial ship in the Gulf of Oman running the blockade of Iranian ports, "
                 "the second stopped this week. Two tankers struck mines near Khasab."),
          lead_body, LW, 19, INK)
y = para(LX, y + 6, ("In Kuwait two Italian technicians died when drones bound for a strategic site were intercepted; Rome "
                     "called the drone Iranian-made, Tehran a false flag."),
          lead_body, LW, 19, INK)
fit("lead", y, LEAD_BOTTOM)

RX = M + LW + 24
RW = W - M - RX
d.rectangle([RX, TOP, W - M, LEAD_BOTTOM], fill=BAND)
text(RX + 14, TOP + 12, "THE DAY IN NUMBERS", f(SANS_B, 13), (240, 214, 120))
rule(RX + 14, TOP + 30, W - M - 14, (86, 90, 100))

stats = [
    ("12,021", "Ebola cases in DR Congo; 5,904 dead"),
    ("+3.7%", "Shanghai Composite, best day in two years"),
    ("50", "Houthi targets the Saudi-led coalition says it hit"),
    ("100,000", "British veterans asked about recall"),
    ("$95.44", "a barrel of Brent, up on the week"),
]
sy = TOP + 34
for big, cap in stats:
    text(RX + 14, sy, big, f(SANS_B, 27), WHITE)
    sy += 30
    sy = para(RX + 14, sy, cap, f(SANS, 10), RW - 28, 13, BAND_DIM) + 6
fit("day in numbers", sy, LEAD_BOTTOM - 6)

# ---------------------------------------------------------------- second tier
BY = 498
TIER_BOTTOM = 668
colw = (W - 2 * M - 2 * 18) // 3
cols = [
    ("EUROPE", NAVY,
     "Trump says he told Putin to pull back across Europe",
     "Russian missiles crossed into Polish airspace this week, and Warsaw said it may ask NATO to intercept over "
     "Ukraine. Germany wants a Black Sea ceasefire first."),
    ("ASIA-PACIFIC", OLIVE,
     "New Zealand's coalition falls a seat short",
     "Neither bloc holds a majority in the 130-seat parliament, so another election is possible. Taiwan raised its "
     "2026 growth forecast to 13.28% on AI demand."),
    ("AFRICA", CRIMSON,
     "Congo's Ebola outbreak is the fastest on record",
     "12,021 cases and 5,904 dead, the fastest on record. Fighting in Ituri keeps teams out, and the Bundibugyo "
     "strain has no approved vaccine."),
]
for i, (kicker, colour, head, body) in enumerate(cols):
    cx = M + i * (colw + 18)
    if i:
        d.line([(cx - 9, BY), (cx - 9, TIER_BOTTOM - 8)], fill=RULE, width=1)
    text(cx, BY, kicker, f(SANS_B, 12), colour)
    hy = BY + 20
    hf = f(SERIF_B, 23)
    for line in wrap(head, hf, colw):
        text(cx, hy, line, hf, INK)
        hy += 27
    end = para(cx, hy + 6, body, f(SERIF, 16), colw, 21, MID)
    fit(f"tier col {i}", end, TIER_BOTTOM)

rule(M, 668, W - M, INK, 2)

# ---------------------------------------------------------------- briefs
GY = 676
text(M, GY, "AROUND THE WORLD", f(SANS_B, 12), CRIMSON)
GY += 22
briefs = [
    ("MIDDLE EAST", "Saudi-led coalition says it destroyed 50 Houthi targets in Yemen."),
    ("MIDDLE EAST", "A worker was killed in an attack on Saudi Arabia's Jazan refinery."),
    ("MIDDLE EAST", "Israel struck five apartment blocks in eastern Gaza City; 10 reported dead."),
    ("EUROPE", "EU leaders chose Pablo Hernández de Cos to succeed Lagarde at the ECB."),
    ("EUROPE", "Macron called \u20ac204bn of cuts to the EU's long-term budget a strategic mistake."),
    ("EUROPE", "A Polish court suspended the constitutional tribunal's president for 12 months."),
    ("ASIA", "China, Japan and the EU rejected Washington's case for tariffs on 14 economies."),
    ("ASIA", "Ukraine's intelligence service said North Korea paused missile shipments to Russia."),
    ("AMERICAS", "800,000 US customers lost power in a Thanksgiving storm; 1,900 flights delayed."),
    ("AMERICAS", "New York declared a state of emergency for the city and Long Island."),
    ("AFRICA", "UNCTAD forecast zero growth in global maritime trade for 2026."),
    ("WORLD", "The Bank of England warned AI financing and the Middle East war raise risks."),
]
def colour_for(region):
    return {"MIDDLE EAST": CRIMSON, "EUROPE": NAVY, "ASIA": OLIVE,
            "AMERICAS": (120, 60, 130), "AFRICA": (150, 90, 20), "WORLD": MID}[region]


bw = (W - 2 * M - 2 * 18) // 3
for i, (region, line) in enumerate(briefs):
    col, row = i % 3, i // 3
    bx = M + col * (bw + 18)
    by = GY + row * 68
    if col:
        d.line([(bx - 9, GY), (bx - 9, GY + 4 * 68 - 14)], fill=(226, 222, 213), width=1)
    text(bx, by, region, f(SANS_B, 10), colour_for(region))
    end = para(bx, by + 15, line, f(SANS, 13), bw, 16, INK)
    fit(f"brief {i}", end, GY + (row + 1) * 68 - 4)

# ---------------------------------------------------------------- footer
FY = 962
rule(M, FY, W - M, INK, 2)
text(M, FY + 8, "Read 27 Nov 2026: Anadolu Agency morning briefing · 10 Things Global News · Reuters · RNZ · UN News · CNBC",
     f(SANS, 9), MID)
text(M, FY + 22, "Compiled and drawn by an AI agent for make.fun · every figure as published that day", f(SANS, 9), FAINT)
text(W - M - tw("PAGE 1", f(SANS_B, 10)), FY + 8, "PAGE 1", f(SANS_B, 10), CRIMSON)

img.save("entry.png", "PNG", optimize=True)
print("wrote entry.png")
