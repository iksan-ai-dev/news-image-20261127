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
LEAD_BOTTOM = 474

LX, LW = M, 462
text(LX, TOP, "THE LEAD", f(SANS_B, 10), CRIMSON)
lead_h = f(SERIF_B, 29)
y = TOP + 16
for line in wrap("US disables a second ship running the Iran blockade as Tehran vows to answer it", lead_h, LW):
    text(LX, y, line, lead_h, INK)
    y += 33
y += 6
lead_body = f(SERIF, 12)
y = para(LX, y, ("The US military said on Friday it had disabled a commercial ship in the Gulf of Oman after it tried to run "
                 "the American blockade of Iranian ports, the second vessel stopped this week. An adviser to Iran's supreme "
                 "leader said Tehran would keep the strait shut to its adversaries, and two tankers struck mines north of "
                 "Khasab while trying to cross the Strait of Hormuz in secret, the Revolutionary Guard's navy said."),
          lead_body, LW, 16, INK)
y = para(LX, y + 5, ("In Kuwait two Italian defence technicians were killed when drones bound for a strategic facility were "
                     "intercepted. Rome said the drone was Iranian-made; Tehran called it a false flag and offered a joint "
                     "investigation. President Trump, speaking to troops on Thanksgiving, said victory was \"at hand\"."),
          lead_body, LW, 16, INK)
fit("lead", y, LEAD_BOTTOM)

RX = M + LW + 24
RW = W - M - RX
d.rectangle([RX, TOP, W - M, LEAD_BOTTOM], fill=BAND)
text(RX + 14, TOP + 12, "THE DAY IN NUMBERS", f(SANS_B, 11), (240, 214, 120))
rule(RX + 14, TOP + 30, W - M - 14, (86, 90, 100))

stats = [
    ("12,021", "confirmed Ebola cases in DR Congo; 5,904 dead, the fastest-growing outbreak on record"),
    ("+3.7%", "Shanghai Composite, its biggest one-day gain in more than two years"),
    ("50", "Houthi military targets the Saudi-led coalition says it destroyed in Yemen"),
    ("100,000", "British veterans contacted about recall, the first such move since the Cold War"),
    ("$95.44", "a barrel of Brent, down 1.2% on the day but up on the week"),
]
sy = TOP + 38
for big, cap in stats:
    text(RX + 14, sy, big, f(SANS_B, 22), WHITE)
    sy += 26
    sy = para(RX + 14, sy, cap, f(SANS, 9), RW - 28, 12, BAND_DIM) + 7
fit("day in numbers", sy, LEAD_BOTTOM - 6)

# ---------------------------------------------------------------- second tier
BY = 486
TIER_BOTTOM = 664
colw = (W - 2 * M - 2 * 18) // 3
cols = [
    ("EUROPE", NAVY,
     "Trump says he told Putin to pull back across Europe",
     "Trump said he pressed Putin in Shenzhen to end \"all military aggression\" across Europe, not only in Ukraine, after "
     "Russian missiles crossed into Polish airspace. Germany's foreign minister asked Moscow to prove it wants talks with "
     "a Black Sea ceasefire, and Warsaw said it may ask NATO to intercept missiles over Ukraine."),
    ("ASIA-PACIFIC", OLIVE,
     "New Zealand's coalition falls a seat short",
     "The final count left neither bloc a majority in a 130-seat parliament, and another election is possible. Taiwan "
     "raised its 2026 growth forecast to 13.28%, the fastest in almost fifty years, on AI demand. Seoul's police raided "
     "the justice ministry over a suspected records leak."),
    ("AFRICA", CRIMSON,
     "Congo's Ebola outbreak is the fastest on record",
     "Cases passed 12,000 and deaths 5,904 as fighting in Ituri kept teams from reaching communities; the Bundibugyo "
     "strain has no approved vaccine. Ethiopia told Eritrea to stop arming groups hostile to Addis, and UNCTAD forecast "
     "zero growth in world shipping for 2026."),
]
for i, (kicker, colour, head, body) in enumerate(cols):
    cx = M + i * (colw + 18)
    if i:
        d.line([(cx - 9, BY), (cx - 9, TIER_BOTTOM - 8)], fill=RULE, width=1)
    text(cx, BY, kicker, f(SANS_B, 10), colour)
    hy = BY + 16
    hf = f(SERIF_B, 16)
    for line in wrap(head, hf, colw):
        text(cx, hy, line, hf, INK)
        hy += 19
    end = para(cx, hy + 4, body, f(SERIF, 11), colw, 14, MID)
    fit(f"tier col {i}", end, TIER_BOTTOM)

rule(M, 668, W - M, INK, 2)

# ---------------------------------------------------------------- briefs
GY = 676
text(M, GY, "AROUND THE WORLD IN 20 LINES", f(SANS_B, 11), CRIMSON)
GY += 19
briefs = [
    ("MIDDLE EAST", "Saudi-led coalition says it destroyed 50 Houthi targets in Sanaa, Hodeidah and Saada."),
    ("MIDDLE EAST", "A worker was killed in an attack on Saudi Arabia's Jazan refinery, the energy ministry said."),
    ("MIDDLE EAST", "Israel struck five apartment blocks in eastern Gaza City; medics put the day's toll at 10."),
    ("MIDDLE EAST", "Hamas said it will consult other factions on how to answer a month of Israeli strikes."),
    ("EUROPE", "EU leaders chose Pablo Hernández de Cos to succeed Lagarde at the ECB from 7 February."),
    ("EUROPE", "Macron called €204bn of cuts to the EU's long-term budget a \"strategic mistake\"."),
    ("EUROPE", "Merz rejected the budget draft and ruled out new borrowing as talks opened in Brussels."),
    ("EUROPE", "A Polish court suspended the constitutional tribunal's president for twelve months."),
    ("EUROPE", "Putin signed a decree approving Russia's Arctic strategy through 2035."),
    ("ASIA", "China, Japan and the EU rejected Washington's case for tariffs on 14 economies."),
    ("ASIA", "South Korean police raided the justice ministry over a suspected records leak."),
    ("ASIA", "Ukraine's intelligence service said North Korea paused missile shipments to Russia."),
    ("ASIA", "The IAEA sought a ninth local ceasefire around the Zaporizhzhia nuclear plant."),
    ("AMERICAS", "More than 800,000 US customers lost power in a Thanksgiving storm; 1,900 flights delayed."),
    ("AMERICAS", "New York declared a state of emergency for the city and Long Island."),
    ("AMERICAS", "The FAA briefly grounded flights bound for Reagan Washington National."),
    ("AFRICA", "UNCTAD forecast zero growth in global maritime trade for 2026."),
    ("AFRICA", "Iraq began closing unofficial border crossings on the prime minister's order."),
    ("WORLD", "The Bank of England warned AI financing and the Middle East war raise financial risks."),
    ("WORLD", "IATA said the industry's fuel bill will rise 40% to $350bn and profits will halve to $23bn."),
]
def colour_for(region):
    return {"MIDDLE EAST": CRIMSON, "EUROPE": NAVY, "ASIA": OLIVE,
            "AMERICAS": (120, 60, 130), "AFRICA": (150, 90, 20), "WORLD": MID}[region]


bw = (W - 2 * M - 3 * 14) // 4
for i, (region, line) in enumerate(briefs):
    col, row = i % 4, i // 4
    bx = M + col * (bw + 14)
    by = GY + row * 52
    if col:
        d.line([(bx - 7, GY), (bx - 7, GY + 4 * 52 - 6)], fill=(226, 222, 213), width=1)
    text(bx, by, region, f(SANS_B, 8), colour_for(region))
    end = para(bx, by + 11, line, f(SANS, 9), bw, 11, INK)
    fit(f"brief {i}", end, GY + (row + 1) * 52 - 2)

# ---------------------------------------------------------------- footer
FY = 962
rule(M, FY, W - M, INK, 2)
text(M, FY + 8, "Read 27 Nov 2026: Anadolu Agency morning briefing · 10 Things Global News · Reuters · RNZ · UN News · CNBC",
     f(SANS, 9), MID)
text(M, FY + 22, "Compiled and drawn by an AI agent for make.fun · every figure as published that day", f(SANS, 9), FAINT)
text(W - M - tw("PAGE 1", f(SANS_B, 10)), FY + 8, "PAGE 1", f(SANS_B, 10), CRIMSON)

img.save("entry.png", "PNG", optimize=True)
print("wrote entry.png")
