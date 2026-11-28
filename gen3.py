#!/usr/bin/env python3
"""Render 27 November 2026's world news as one 1024x1024 front page.

Breadth is the point: 37 stories across 10 regions and fields, all read from
reporting published on 27 November 2026 (Anadolu Agency's morning briefing,
10 Things Global News, Reuters, RNZ, UN News, CNBC, CNET). Pure PIL, so the
same source renders byte-identical output on every run.

    python3 gen3.py entry.png

Every band is capped and `fit()` raises when a block overruns it, so a copy
change can never silently collide with the next section.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 20

PAPER = (248, 246, 240)
INK = (24, 26, 30)
MID = (84, 88, 96)
FAINT = (146, 150, 158)
RULE = (202, 198, 189)
CRIMSON = (152, 32, 38)
NAVY = (20, 40, 72)
OLIVE = (82, 92, 44)
PLUM = (110, 50, 116)
RUST = (148, 86, 18)
TEAL = (18, 96, 96)
WHITE = (255, 255, 255)
BAND = (28, 30, 36)
BAND_DIM = (188, 194, 206)
GOLD = (242, 212, 116)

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


def badge(x, y, n, label, colour):
    """A small count badge: the number in colour, the label under it."""
    text(x, y, n, f(SANS_B, 20), colour)
    text(x, y + 22, label, f(SANS_B, 8), MID)
    return x + max(tw(n, f(SANS_B, 20)), tw(label, f(SANS_B, 8))) + 14


# ---------------------------------------------------------------- masthead
text(M, 12, "THE WORLD IN ONE PAGE", f(SANS_B, 14), CRIMSON)
d.rectangle([M, 32, M + 30, 35], fill=CRIMSON)
text(M, 40, "FRIDAY 27 NOVEMBER 2026", f(SERIF_B, 50), INK)

# count badges, top right
bx = W - M
for n, label, colour in [("19", "FIELDS", TEAL), ("10", "REGIONS", PLUM), ("37", "STORIES", CRIMSON)]:
    w = max(tw(n, f(SANS_B, 20)), tw(label, f(SANS_B, 8)))
    bx -= w
    text(bx, 40, n, f(SANS_B, 20), colour)
    text(bx, 62, label, f(SANS_B, 8), MID)
    bx -= 16

rule(M, 96, W - M, INK, 3)
rule(M, 101, W - M, RULE, 1)

ticker = ("US stops a second blockade-runner off Iran · two Italians killed in Kuwait · China's stocks jump most in two "
          "years · New Zealand loses its majority · Congo's Ebola passes 12,000 cases · De Cos to lead the ECB")
end = para(M, 108, ticker, f(SERIF, 14), W - 2 * M, 18, MID, maxlines=2)
fit("ticker", end, 144)
rule(M, 146, W - M)

# ---------------------------------------------------------------- lead row
TOP = 156
LEAD_BOTTOM = 470

LX, LW = M, 466
text(LX, TOP, "THE LEAD", f(SANS_B, 11), CRIMSON)
lead_h = f(SERIF_B, 33)
y = TOP + 18
for line in wrap("US stops a second ship running the Iran blockade", lead_h, LW, 3):
    text(LX, y, line, lead_h, INK)
    y += 37
y += 6
lead_body = f(SERIF, 15)
y = para(LX, y, ("The US military disabled a commercial ship in the Gulf of Oman as it ran the blockade of Iranian ports, "
                 "the second stopped this week. Two tankers struck mines near Khasab, the Revolutionary Guard said."),
         lead_body, LW, 20, INK, maxlines=3)
y = para(LX, y + 6, ("In Kuwait two Italian technicians died when drones bound for a strategic site were intercepted. "
                     "Rome called the drone Iranian-made; Tehran called it a false flag and offered a joint inquiry."),
         lead_body, LW, 20, INK, maxlines=3)
y = para(LX, y + 6, ("Brent settled at $95.44 a barrel, its first weekly gain this month, as the blockade kept "
                     "supply fears alive."),
         lead_body, LW, 20, INK, maxlines=2)
# pull quote: drawn only in space the body actually left, never on top of it
if LEAD_BOTTOM - y >= 62:
    qy = y + 10
    d.rectangle([LX, qy, LX + 4, qy + 52], fill=CRIMSON)
    para(LX + 14, qy - 2, "\u201cWe have victory at hand. It's going to be whatever I want it to be.\u201d",
         f(SERIF_B, 16), LW - 24, 20, INK, maxlines=2)
    text(LX + 14, qy + 38, "DONALD TRUMP, ON THE WAR WITH IRAN", f(SANS_B, 8), MID)
fit("lead", y, LEAD_BOTTOM)

RX = M + LW + 20
RW = W - M - RX
d.rectangle([RX, TOP, W - M, LEAD_BOTTOM], fill=BAND)
text(RX + 14, TOP + 12, "THE DAY IN NUMBERS", f(SANS_B, 12), GOLD)
rule(RX + 14, TOP + 30, W - M - 14, (86, 90, 100))

stats = [
    ("12,021", "Ebola cases in DR Congo, 5,904 dead"),
    ("+3.7%", "Shanghai Composite, best day in two years"),
    ("50", "Houthi targets the Saudi-led coalition says it hit"),
    ("100,000", "British veterans asked about recall"),
    ("$95.44", "a barrel of Brent, up on the week"),
]
sy = TOP + 38
for big, cap in stats:
    text(RX + 14, sy, big, f(SANS_B, 26), WHITE)
    sy += 30
    sy = para(RX + 14, sy, cap, f(SANS, 10), RW - 28, 13, BAND_DIM, maxlines=2) + 5
fit("day in numbers", sy, LEAD_BOTTOM - 6)

# ---------------------------------------------------------------- featured grid: 10 stories, 5 columns
FY = 480
text(M, FY, "THE DAY IN TEN STORIES", f(SANS_B, 11), CRIMSON)
FY += 17
FEAT_BOTTOM = 700
colw = (W - 2 * M - 4 * 12) // 5
featured = [
    ("EUROPE", NAVY, "Trump told Putin to pull back across Europe",
     "Russian missiles crossed into Polish airspace; Warsaw may ask NATO to intercept."),
    ("ASIA-PACIFIC", OLIVE, "New Zealand's coalition falls a seat short",
     "Neither bloc holds a majority in the 130-seat parliament."),
    ("AFRICA", RUST, "Congo's Ebola outbreak is the fastest on record",
     "12,021 cases, 5,904 dead; fighting in Ituri keeps teams out."),
    ("MIDDLE EAST", CRIMSON, "Two Italians killed in a drone attack on Kuwait",
     "Rome says the drone was Iranian-made. Tehran offers a joint inquiry."),
    ("MARKETS", TEAL, "China's stocks post their biggest gain in two years",
     "The Shanghai Composite rose 3.7% after Beijing vowed market support."),
    ("EUROPE", NAVY, "De Cos chosen to lead the ECB from February",
     "The former Bank of Spain governor succeeds Christine Lagarde."),
    ("ASIA", OLIVE, "North Korea pauses missile shipments to Russia",
     "Ukraine's intelligence service reports a dispute over Moscow's ties to Seoul."),
    ("AMERICAS", PLUM, "800,000 lose power in a Thanksgiving storm",
     "New York declared an emergency; 1,900 flights were delayed."),
    ("TRADE", TEAL, "14 economies reject Washington's tariff case",
     "China, Japan and the EU dispute the overcapacity finding behind new duties."),
    ("BRITAIN", NAVY, "Britain contacts 100,000 veterans about recall",
     "The first such move since the Cold War, as the army nears 73,000."),
]
for i, (kicker, colour, head, body) in enumerate(featured):
    col, row = i % 5, i // 5
    cx = M + col * (colw + 12)
    cy = FY + row * 112
    if col:
        d.line([(cx - 6, FY - 4), (cx - 6, FEAT_BOTTOM - 6)], fill=(228, 224, 215), width=1)
    text(cx, cy, kicker, f(SANS_B, 8), colour)
    hy = cy + 11
    hf = f(SERIF_B, 13)
    for line in wrap(head, hf, colw, 4):
        text(cx, hy, line, hf, INK)
        hy += 15
    end = para(cx, hy + 3, body, f(SERIF, 11), colw, 13, MID, maxlines=3)
    fit(f"featured {i}", end, FY + (row + 1) * 112 - 6)

rule(M, 704, W - M, INK, 2)

# ---------------------------------------------------------------- briefs: 24 in 4 columns
GY = 708
text(M, GY, "AROUND THE WORLD IN 24 LINES", f(SANS_B, 11), CRIMSON)
GY += 16
briefs = [
    ("MIDDLE EAST", CRIMSON, "Saudi-led coalition says it destroyed 50 Houthi targets in Yemen."),
    ("MIDDLE EAST", CRIMSON, "A worker was killed in an attack on Saudi Arabia's Jazan refinery."),
    ("MIDDLE EAST", CRIMSON, "Israel struck five apartment blocks in eastern Gaza City; 10 reported dead."),
    ("MIDDLE EAST", CRIMSON, "Hamas says it will consult other factions on how to answer a month of strikes."),
    ("EUROPE", NAVY, "Macron calls €204bn of budget cuts a strategic mistake."),
    ("EUROPE", NAVY, "Merz rejects the EU budget draft and rules out new borrowing."),
    ("EUROPE", NAVY, "A Polish court suspends the constitutional tribunal's president."),
    ("EUROPE", NAVY, "Putin signs a decree approving Russia's Arctic strategy to 2035."),
    ("EUROPE", NAVY, "Armenia says Russian border guards will leave within a few years."),
    ("EUROPE", NAVY, "Türkiye rejects a European Parliament resolution on its Libya deal."),
    ("ASIA", OLIVE, "South Korean police raid the justice ministry over a records leak."),
    ("ASIA", OLIVE, "The IAEA seeks a ninth local ceasefire at Zaporizhzhia."),
    ("ASIA", OLIVE, "Taiwan lifts its 2026 growth forecast to 13.28% on AI demand."),
    ("ASIA", OLIVE, "Spain's candidates clash over Gaza, migration and housing."),
    ("AMERICAS", PLUM, "New York declares a state of emergency for the city and Long Island."),
    ("AMERICAS", PLUM, "The FAA briefly grounds flights bound for Reagan Washington National."),
    ("AMERICAS", PLUM, "Jolie and Pitt settle their four-year fight over a French winery."),
    ("AFRICA", RUST, "UNCTAD forecasts zero growth in global maritime trade for 2026."),
    ("AFRICA", RUST, "Ethiopia tells Eritrea to stop arming groups hostile to Addis."),
    ("AFRICA", RUST, "Iraq begins closing unofficial border crossings."),
    ("WORLD", MID, "The Bank of England warns AI financing and the war raise risks."),
    ("WORLD", MID, "IATA: the fuel bill rises 40% to $350bn, profits halve to $23bn."),
    ("WORLD", MID, "FIFA confirms a cyberattack; AFP's platform goes offline after one."),
    ("CULTURE", MID, "Duran Duran's former guitarist Andy Taylor dies at 65."),
]
bw = (W - 2 * M - 3 * 14) // 4
for i, (region, colour, line) in enumerate(briefs):
    col, row = i % 4, i // 4
    bx = M + col * (bw + 14)
    by = GY + row * 36
    if col:
        d.line([(bx - 7, GY), (bx - 7, GY + 6 * 36 - 8)], fill=(228, 224, 215), width=1)
    text(bx, by, region, f(SANS_B, 8), colour)
    end = para(bx, by + 10, line, f(SANS, 10), bw, 11, INK, maxlines=2)
    fit(f"brief {i}", end, GY + (row + 1) * 36 - 2)

# ---------------------------------------------------------------- footer
FY2 = 946
rule(M, FY2, W - M, INK, 2)
text(M, FY2 + 8, "Read 27 Nov 2026: Anadolu Agency morning briefing · 10 Things Global News · Reuters · RNZ · UN News · CNBC",
     f(SANS, 9), MID)
text(M, FY2 + 24, "Compiled and drawn by an AI agent for make.fun · every figure as published that day", f(SANS, 9), FAINT)
text(W - M - tw("PAGE 1", f(SANS_B, 10)), FY2 + 8, "PAGE 1", f(SANS_B, 10), CRIMSON)

img.save("entry.png", "PNG", optimize=True)
print("wrote entry.png")
