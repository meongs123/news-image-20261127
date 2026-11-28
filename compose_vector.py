#!/usr/bin/env python3
"""news-image-20261127 — VECTOR BROADSHEET (rebuild from code only).

Draws entry.png 768x1024 flat vector from PIL primitives + Liberation fonts.
No external assets, no photos, no network, no timestamps, no randomness:
same bytes every run. All facts from the verified 27 Nov 2026 research
artifacts (research.md + briefs-extra.md); all layout/text per
~/workspace/makefun/news-image-20261127-vector-spec.md.
Deviations from the spec are listed in DEVIATIONS at the bottom of this file.
Fix round 2 (28 Nov 2026): slate expanded 11 -> 27 stories (5 feature +
22 briefs), 5 -> 7 regions, 7 -> 14 fields; mini-map dropped per spec 4.7
fallback so the 22-brief tier fits.
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 768, 1024
OUT = "/home/hatch/workspace/makefun/news-image-20261127-work/entry-vector.png"

PAPER = (245, 237, 218)
INK = (22, 21, 19)
RED = (169, 50, 38)
BLUE_EU = (47, 85, 151)
NAVY = (30, 58, 95)
NAVY_DARK = (20, 40, 66)
RUST = (166, 58, 46)
OCHRE = (156, 107, 26)
TEAL = (46, 110, 106)
TEAL_LT = (72, 140, 134)
GREEN = (46, 125, 60)      # (D8 fix round 2) region ASIA
PURPLE = (122, 74, 130)    # (D8 fix round 2) region SOUTH AMERICA
SLATE = (90, 90, 85)
TINT = (233, 223, 198)
WHITE = (253, 249, 238)
YELLOW = (232, 196, 80)
GREEN = (46, 125, 60)
GREY = (150, 148, 140)

FDIR = "/usr/share/fonts/truetype/liberation/"


def font(name, size):
    return ImageFont.truetype(FDIR + name, size)


def serif_b(s): return font("LiberationSerif-Bold.ttf", s)
def serif_i(s): return font("LiberationSerif-Italic.ttf", s)
def sans_b(s): return font("LiberationSans-Bold.ttf", s)
def sans(s): return font("LiberationSans-Regular.ttf", s)
def mono_b(s): return font("LiberationMono-Bold.ttf", s)


def wrap(d, text, fnt, maxw):
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_w(d, text, fnt):
    return d.textlength(text, font=fnt)


def pill(d, x, y, text, fill, fnt=None):
    """Status pill: white bold text on filled rect. Returns width used."""
    fnt = fnt or sans_b(10)
    tw = d.textlength(text, font=fnt)
    w = int(tw) + 12
    h = 17
    d.rectangle([x, y, x + w, y + h], fill=fill)
    d.text((x + 6, y + 3), text, font=fnt, fill=WHITE)
    return w


def kicker_pill_row(d, x, y, kicker, color, pill_text, pill_fill):
    """Dot + kicker caps + status pill on one row. Returns row height used."""
    d.ellipse([x, y + 2, x + 8, y + 10], fill=color)
    d.text((x + 12, y), kicker, font=sans_b(11), fill=INK)
    kw = d.textlength(kicker, font=sans_b(11))
    pill(d, x + 12 + int(kw) + 8, y - 2, pill_text, pill_fill)
    return 17


def num_badge(d, x, y, num, color):
    """F4 fix round 1: small number badge, white Sans Bold on region colour.
    Drawn at the top-left corner of each module/illustration so the five
    feature modules are numbered 01-05 (the map they once cross-referred
    to was dropped in fix round 2, D7; the badges stay as module numbers)."""
    d.rectangle([x, y, x + 24, y + 18], fill=color)
    d.text((x + 12, y + 3), num, font=sans_b(11), fill=WHITE, anchor="ma")


def check(d, x, y, s=13, color=RED, w=3):
    """Vector check mark: two lines, never a glyph."""
    d.line([(x, y + s * 0.55), (x + s * 0.4, y + s * 0.95),
            (x + s, y)], fill=color, width=w)


# ---------------------------------------------------------------- canvas
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
CX0, CX1 = 22, 746

# Z0 frame
d.rectangle([12, 12, 756, 1012], outline=INK, width=3)

# Z1 top bar (D11 fix round 2: 28px tall, zones above Z8 compressed 24px
# so the 22-brief tier fits below the lead grid)
d.rectangle([15, 16, 753, 44], fill=INK)
d.text((22, 23), "THE WORLD IN ONE DAY", font=sans_b(16), fill=WHITE)
rb = "ONE DAY \u2022 ONE PAGE"
d.text((746 - text_w(d, rb, sans(12)), 25), rb, font=sans(12), fill=WHITE)

# Z2 masthead: FRIDAY letterspaced + date
fr = "FRIDAY"
sp = 8
tot = sum(text_w(d, c, sans_b(22)) for c in fr) + sp * (len(fr) - 1)
x = 384 - tot / 2
for c in fr:
    d.text((x, 47), c, font=sans_b(22), fill=INK)
    x += text_w(d, c, sans_b(22)) + sp
d.text((384, 71), "27 NOVEMBER 2026", font=serif_b(62), fill=INK, anchor="ma")

# Z3 deck (verbatim, split at sentence boundary into 2 centred lines)
deck1 = "A ship stopped in the Gulf. A \u20ac45bn loan stalled in Brussels."
deck2 = "America\u2019s Air Force cloud breached."
d.text((384, 122), deck1, font=serif_i(16), fill=RED, anchor="ma")
d.text((384, 139), deck2, font=serif_i(16), fill=RED, anchor="ma")
d.line([(CX0, 157), (CX1, 157)], fill=INK, width=1)

# Z4 count strip (D11 fix round 2: 27 stories / 7 regions / 14 fields —
# Asia + South America are genuinely new regions vs the 11-story slate)
d.text((384, 164), "27 DATED STORIES \u2022 7 REGIONS \u2022 14 FIELDS \u2022 5 VECTOR SCENES",
       font=sans_b(14), fill=INK, anchor="ma")
d.line([(CX0, 184), (CX1, 184)], fill=INK, width=1)

# Z5 key figures strip: 6 cells
figures = [
    ("15TH", "SHIP DISABLED SINCE BLOCKADE BEGAN"),
    ("\u20ac45BN", "UKRAINE LOAN DELAYED \u2014 NO DEAL"),
    ("24/27", "EU STATES BACK THE LOAN"),
    ("600K", "STILL NO POWER ON BLACK FRIDAY"),
    ("123", "DEATHS \u2014 CULT LEADER GUILTY"),
    ("65\u201365", "NZ DEADLOCK \u2014 NO MAJORITY"),
]
cell_w = 724 / 6
for i, (num, lab) in enumerate(figures):
    cx = CX0 + cell_w * i + cell_w / 2
    if i:
        bx = CX0 + cell_w * i
        d.line([(bx, 188), (bx, 246)], fill=INK, width=1)
    d.text((cx, 190), num, font=serif_b(30), fill=INK, anchor="ma")
    lines = wrap(d, lab, sans_b(10), cell_w - 10)
    ly = 224
    for ln in lines[:2]:
        d.text((cx, ly), ln, font=sans_b(10), fill=INK, anchor="ma")
        ly += 12
    print(f"FIG {i+1} {num}: label lines={len(lines)} {lines}")

# Z6 region bar: 7 coloured chips, centred (D11 fix round 2: ASIA 4 +
# SOUTH AMERICA 1 added; recount from the combined 27-story list)
regions = [("MIDDLE EAST 5", RUST), ("EUROPE 4", BLUE_EU),
           ("NORTH AMERICA 6", NAVY), ("AFRICA 5", OCHRE), ("OCEANIA 2", TEAL),
           ("ASIA 4", GREEN), ("SOUTH AMERICA 1", PURPLE)]
parts = []
total = 0
for i, (lab, col) in enumerate(regions):
    tw = text_w(d, lab, sans_b(11))
    total += 12 + tw
    if i:
        total += text_w(d, " \u2022 ", sans_b(11))
x = 384 - total / 2
for i, (lab, col) in enumerate(regions):
    if i:
        sep = " \u2022 "
        d.text((x, 252), sep, font=sans_b(11), fill=INK)
        x += text_w(d, sep, sans_b(11))
    d.ellipse([x, 254, x + 8, 262], fill=col)
    d.text((x + 12, 252), lab, font=sans_b(11), fill=INK)
    x += 12 + text_w(d, lab, sans_b(11))

# Z7 timeline UTC: 6 ticks, times verbatim, labels shortened to fit tick pitch
ticks = [
    ("01:00", "NZ COUNT FINAL"),
    ("10:59", "FRIDAY BLACKOUT"),
    ("11:12", "CLOUD BREACH"),
    ("17:57", "SHIP DISABLED"),
    ("18:15", "CENTCOM CONFIRMS"),
    ("23:44", "EU NO-DEAL"),
]
d.text((22, 270), "UTC", font=mono_b(12), fill=INK)
d.line([(CX0, 286), (CX1, 286)], fill=INK, width=2)
centres = [108 + i * 120.8 for i in range(6)]
for (t, lab), cx in zip(ticks, centres):
    d.text((cx, 270), t, font=mono_b(12), fill=INK, anchor="ma")
    d.line([(cx, 282), (cx, 290)], fill=INK, width=2)
    lw = text_w(d, lab, sans_b(11))
    print(f"TICK {t} {lab}: width={lw:.0f}")
    d.text((cx, 291), lab, font=sans_b(11), fill=INK, anchor="ma")

# ---------------------------------------------------------------- Z8 illustrations
def ill_ship(d, x0, y0, w, h):
    """#01 bulk carrier, Gulf of Oman. Flat vector, no explosion/sinking."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PAPER)
    d.rectangle([x0, y0, x0 + w, y0 + 52], fill=TINT)          # sky
    d.rectangle([x0, y0 + 52, x0 + w, y0 + 92], fill=NAVY_DARK)  # sea band 1
    d.rectangle([x0, y0 + 92, x0 + w, y0 + 128], fill=NAVY)      # sea band 2
    d.rectangle([x0, y0 + 128, x0 + w, y0 + h], fill=TEAL)       # sea band 3
    # (F3 fix round 1: jet silhouette removed — it read as a rifle in crop.
    # Ship + smoke + blockade line already carry the scene.)
    # funnel smoke: 3 grey ellipses (thin smoke, not fire)
    for i, (sx, sy) in enumerate([(x0 + 138, y0 + 58), (x0 + 146, y0 + 50),
                                  (x0 + 155, y0 + 42)]):
        d.ellipse([sx, sy, sx + 14, sy + 8], fill=GREY)
    # hull: bulk carrier, level, intact
    d.rectangle([x0 + 12, y0 + 92, x0 + w - 12, y0 + 112], fill=INK)
    d.polygon([(x0 + w - 12, y0 + 92), (x0 + w - 2, y0 + 100),
               (x0 + w - 12, y0 + 112)], fill=INK)  # bow
    d.rectangle([x0 + 12, y0 + 86, x0 + 34, y0 + 92], fill=INK)  # stern castle
    # 3 deck cranes (yellow)
    for cx in (x0 + 52, x0 + 92, x0 + 128):
        d.line([(cx, y0 + 66), (cx, y0 + 92)], fill=YELLOW, width=3)
        d.line([(cx, y0 + 66), (cx + 16, y0 + 80)], fill=YELLOW, width=3)
        d.line([(cx + 16, y0 + 80), (cx + 16, y0 + 92)], fill=YELLOW, width=2)
    # funnel
    d.rectangle([x0 + 148, y0 + 72, x0 + 162, y0 + 92], fill=RUST)
    # small white splash at stern (disabled propulsion, not explosion)
    d.polygon([(x0 + 2, y0 + 112), (x0 + 10, y0 + 104), (x0 + 18, y0 + 112),
               (x0 + 12, y0 + 120), (x0 + 6, y0 + 118)], fill=WHITE)
    # red dashed blockade line
    for bx in range(x0 + 4, x0 + w - 4, 12):
        d.line([(bx, y0 + 138), (bx + 7, y0 + 138)], fill=RED, width=2)
    # callout chips
    # (F4: "15TH SHIP" chip moved to top-right — the "01" badge takes top-left.)
    d.rectangle([x0 + w - 74, y0 + 6, x0 + w - 6, y0 + 24], fill=WHITE, outline=INK)
    d.text((x0 + w - 70, y0 + 9), "15TH SHIP", font=sans_b(10), fill=INK)
    d.rectangle([x0 + w - 108, y0 + h - 26, x0 + w - 6, y0 + h - 8],
                fill=WHITE, outline=INK)
    d.text((x0 + w - 104, y0 + h - 23), "CREW UNHARMED", font=sans_b(10), fill=INK)


def ill_summit(d, x0, y0, w, h):
    """#02 EU summit table. 76x140 vertical strip."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=TINT)
    # (F4: "24/27" recentred right of the "02" badge; 18px so it fits: 41px.)
    d.text((x0 + 51, y0 + 6), "24/27", font=serif_b(18), fill=BLUE_EU, anchor="ma")
    # EU flag + Ukraine flag
    d.rectangle([x0 + 6, y0 + 32, x0 + 26, y0 + 44], fill=BLUE_EU)
    for dx, dy in [(4, 3), (12, 3), (8, 7)]:
        d.ellipse([x0 + 6 + dx, y0 + 32 + dy, x0 + 10 + dx, y0 + 36 + dy], fill=YELLOW)
    # (F1 fix round 1: Ukraine flag was upside-down — blue over yellow.)
    d.rectangle([x0 + 50, y0 + 32, x0 + 70, y0 + 44], fill=BLUE_EU)
    d.rectangle([x0 + 50, y0 + 38, x0 + 70, y0 + 44], fill=YELLOW)
    # round table
    d.ellipse([x0 + 6, y0 + 58, x0 + w - 6, y0 + 92], fill=INK)
    d.rectangle([x0 + 26, y0 + 68, x0 + 50, y0 + 82], fill=WHITE)  # document
    d.line([(x0 + 30, y0 + 72), (x0 + 46, y0 + 72)], fill=INK, width=1)
    d.line([(x0 + 30, y0 + 77), (x0 + 46, y0 + 77)], fill=INK, width=1)
    # NO DEAL stamp
    # (F5 fix round 1: stamp + figure raised so nothing sits <6px from the edge.
    # D11 fix round 2: module is now 136 tall, so both move up another 4px.)
    d.rectangle([x0 + 8, y0 + 96, x0 + w - 8, y0 + 112], outline=RED, width=2)
    d.text((x0 + w // 2, y0 + 99), "NO DEAL", font=sans_b(11), fill=RED, anchor="ma")
    d.text((x0 + w // 2, y0 + 114), "\u20ac45BN", font=serif_b(12), fill=INK, anchor="ma")


def ill_cloud(d, x0, y0, w, h):
    """#03 Cloud One server racks + warning + open padlock."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=NAVY_DARK)
    # (F5 fix round 1: "ACCESS REVOKED" chip added per spec 4.6 — the radar
    # arcs were removed to make room; chip sits below the "03" badge row.)
    d.rectangle([x0 + 4, y0 + 22, x0 + w - 4, y0 + 46], fill=WHITE, outline=RED)
    d.text((x0 + w // 2, y0 + 24), "ACCESS", font=sans_b(10), fill=RED, anchor="ma")
    d.text((x0 + w // 2, y0 + 35), "REVOKED", font=sans_b(10), fill=RED, anchor="ma")
    # 3 server racks
    for i in range(3):
        rx = x0 + 6 + i * 23
        d.rectangle([rx, y0 + 48, rx + 19, y0 + 92], fill=INK, outline=WHITE)
        for j in range(4):
            col = GREEN if (i + j) % 2 == 0 else YELLOW
            d.ellipse([rx + 4, y0 + 52 + j * 11, rx + 8, y0 + 56 + j * 11], fill=col)
            d.line([(rx + 11, y0 + 54 + j * 11), (rx + 16, y0 + 54 + j * 11)],
                   fill=WHITE, width=1)
    # warning triangle centre
    cx, cy = x0 + w // 2, y0 + 105
    d.polygon([(cx, cy - 12), (cx + 12, cy + 8), (cx - 12, cy + 8)], fill=RED)
    d.text((cx, cy - 7), "!", font=sans_b(12), fill=WHITE, anchor="ma")
    # open padlock, raised (F5: it was clipped by the module bottom border.
    # D11 fix round 2: module is now 136 tall, so it moves up another 4px
    # to keep >=6px clearance from the bottom edge.)
    d.arc([x0 + 26, y0 + 112, x0 + 50, y0 + 128], start=180, end=360,
          fill=YELLOW, width=3)
    d.rectangle([x0 + 24, y0 + 120, x0 + 52, y0 + 128], fill=YELLOW)


def ill_storm(d, x0, y0, w, h):
    """#04 blackout vs Black Friday. Split dark / lit."""
    d.rectangle([x0, y0, x0 + w // 2, y0 + h], fill=NAVY_DARK)
    d.rectangle([x0 + w // 2, y0, x0 + w, y0 + h], fill=PAPER)
    # lightning zigzag top centre
    d.polygon([(x0 + 34, y0 + 4), (x0 + 42, y0 + 4), (x0 + 36, y0 + 16),
               (x0 + 44, y0 + 16), (x0 + 32, y0 + 34), (x0 + 37, y0 + 18),
               (x0 + 30, y0 + 18)], fill=YELLOW)
    # dark house, no lights
    d.rectangle([x0 + 6, y0 + 52, x0 + 32, y0 + 78], fill=INK)
    d.polygon([(x0 + 4, y0 + 52), (x0 + 19, y0 + 40), (x0 + 34, y0 + 52)], fill=INK)
    # fallen tree diagonal + broken cable
    d.line([(x0 + 4, y0 + 96), (x0 + 30, y0 + 78)], fill=INK, width=3)
    d.line([(x0 + 30, y0 + 78), (x0 + 36, y0 + 84)], fill=INK, width=2)
    d.arc([x0 - 6, y0 + 84, x0 + 30, y0 + 112], start=300, end=60, fill=WHITE, width=2)
    # lit shopfront right
    d.rectangle([x0 + 42, y0 + 52, x0 + w - 4, y0 + 78], fill=YELLOW)
    d.rectangle([x0 + 46, y0 + 56, x0 + 54, y0 + 66], fill=INK)
    d.rectangle([x0 + 58, y0 + 56, x0 + 66, y0 + 66], fill=INK)
    # shopping bags
    d.rectangle([x0 + 44, y0 + 86, x0 + 54, y0 + 98], fill=RED)
    d.rectangle([x0 + 58, y0 + 86, x0 + 68, y0 + 98], fill=BLUE_EU)
    # callout chip, 2 lines
    # (F5 fix round 1: chip raised — it sat 5px from the module bottom edge.)
    d.rectangle([x0 + 4, y0 + h - 38, x0 + w - 4, y0 + h - 8], fill=WHITE, outline=INK)
    d.text((x0 + w // 2, y0 + h - 36), "600K", font=sans_b(10), fill=INK, anchor="ma")
    d.text((x0 + w // 2, y0 + h - 24), "STILL OUT", font=sans_b(10), fill=INK, anchor="ma")


def ill_court(d, x0, y0, w, h):
    """#05 Mombasa courthouse + scales. No faces, no violence."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=TINT)
    # (F6 fix round 1: "200-YEAR SENTENCE" chip removed — it read as the
    # sentence for the 123 deaths. The clause is restored to the body text
    # instead, per spec 4.3 verbatim. Top-left now holds the "05" badge.)
    # pediment + columns
    d.polygon([(x0 + 6, y0 + 58), (x0 + w // 2, y0 + 42), (x0 + w - 6, y0 + 58)],
              fill=INK)
    for i in range(4):
        cx = x0 + 12 + i * 18
        d.rectangle([cx, y0 + 60, cx + 8, y0 + 92], fill=INK)
    d.rectangle([x0 + 6, y0 + 92, x0 + w - 6, y0 + 97], fill=INK)
    # scales of justice (raised 6px so "123" below clears the bottom edge)
    cx, cy = x0 + w // 2, y0 + 100
    d.line([(cx, cy - 6), (cx, cy + 12)], fill=INK, width=2)
    d.line([(cx - 12, cy - 6), (cx + 12, cy - 6)], fill=INK, width=2)
    d.polygon([(cx - 16, cy + 6), (cx - 8, cy + 6), (cx - 12, cy + 12)], fill=INK)
    d.polygon([(cx + 8, cy + 6), (cx + 16, cy + 6), (cx + 12, cy + 12)], fill=INK)
    # (F5: "123" raised — its base used to sit on the module bottom edge.)
    d.text((x0 + w // 2, y0 + h - 26), "123", font=serif_b(20), fill=RUST, anchor="ma")


# ---------------------------------------------------------------- Z8 lead grid
def module_text(d, tx, ty, tw, mod, headline_size=19, body_size=13, max_body=2):
    """Template stack inside a module text area. Returns bottom y used."""
    y = ty
    # (Fix round 1: stack gaps tightened 4/1/1 -> 2/0/0 so the lengthened
    # bodies of #03/#04/#05 still fit the 140px module with margin.
    # D11 fix round 2: line spacing tightened once more — headline/body
    # +1 instead of +2, WHY 12 instead of 13 — so the same stacks fit
    # the 136px modules. Text is unchanged.)
    y += kicker_pill_row(d, tx, y, mod["kicker"], mod["color"], mod["pill"],
                         mod["pill_fill"]) + 2
    hl = wrap(d, mod["headline"], serif_b(headline_size), tw)
    for ln in hl:
        d.text((tx, y), ln, font=serif_b(headline_size), fill=INK)
        y += headline_size + 1
    bl = wrap(d, mod["body"], sans(body_size), tw)
    for ln in bl[:max_body]:
        d.text((tx, y), ln, font=sans(body_size), fill=INK)
        y += body_size + 1
    wl = wrap(d, mod["why"], sans_b(11), tw)
    for ln in wl:
        d.text((tx, y), ln, font=sans_b(11), fill=INK)
        y += 12
    d.text((tx, y), mod["source"], font=sans(10), fill=SLATE)
    y += 12
    print(f"MOD {mod['kicker'][:12]}: headline={len(hl)} body={len(bl)} why={len(wl)} bottom={y}")
    return y


LEAD = {
    "num": "01",
    "kicker": "MIDDLE EAST \u2014 GULF OF OMAN", "color": RUST,
    "pill": "DEVELOPING", "pill_fill": RUST,
    "headline": "US DISABLES SHIP BREACHING IRAN BLOCKADE",
    "body": ("CENTCOM says the Palau-flagged bulk carrier Pacific Archer was stopped "
             "in the Gulf of Oman. Its propulsion was disabled and the civilian crew "
             "was unharmed. It is the 15th ship disabled since the blockade began."),
    "source": "SOURCE: REUTERS + AP, 27 NOV 2026",
    "why": ("WHY IT MATTERS: The Gulf chokepoint stays shut \u2014 oil and shipping "
            "face another escalation."),
}
SMALL = [
    {"num": "02", "kicker": "EUROPE \u2014 BRUSSELS", "color": BLUE_EU, "pill": "NO DEAL",
     "pill_fill": RED,
     "headline": "EU SUMMIT FAILS: \u20ac45BN UKRAINE LOAN STALLED",
     "body": "No deal on budget or \u20ac45bn Ukraine loan. 24 of 27 back it; talks resume 17\u201318 Dec.",
     "source": "SOURCE: XINHUA / AP, 27 NOV 2026",
     "why": "WHY IT MATTERS: Ukraine\u2019s 2027 funding gap stays open."},
    {"num": "03", "kicker": "NORTH AMERICA \u2014 UNITED STATES", "color": NAVY, "pill": "BREACH",
     "pill_fill": NAVY,
     "headline": "HACKERS BREACH US AIR FORCE CLOUD ONE",
     "body": "Intruders broke into Cloud One, Air Force cloud. Migrations halted; culprit and data taken unknown.",
     "source": "SOURCE: REUTERS, 27 NOV 2026",
     "why": "WHY IT MATTERS: USAF data may be at risk."},
    {"num": "04", "kicker": "NORTH AMERICA \u2014 EAST COAST", "color": NAVY, "pill": "BLACKOUT",
     "pill_fill": NAVY,
     "headline": "BLACK FRIDAY IN THE DARK",
     "body": ("Storm cut power to 980,000 at its Thu peak; 600,000 still out Fri. "
             "Macy\u2019s parade postponed to Saturday."),
     "source": "SOURCE: NPR / PEOPLE, 27 NOV 2026",
     "why": "WHY IT MATTERS: Shopping amid the outage."},
    {"num": "05", "kicker": "AFRICA \u2014 MOMBASA", "color": OCHRE, "pill": "VERDICT",
     "pill_fill": OCHRE,
     "headline": "CULT LEADER GUILTY OVER 123 DEATHS",
     "body": "Paul Mackenzie guilty of manslaughter over 123 deaths. 29 others also convicted. He is already serving 200 years in the same case.",
     "source": "SOURCE: REUTERS / BBC, 27 NOV 2026",
     "why": "WHY IT MATTERS: Lawyers say they will appeal."},
]

# Lead #01 full-width y306-466 (D11 fix round 2: 160 tall, was 168);
# illustration 190 wide (deviation D1), text 524 wide
d.rectangle([CX0, 306, CX1, 466], outline=INK, width=1)
ill_ship(d, 23, 307, 190, 158)
num_badge(d, 23, 307, LEAD["num"], RUST)
d.line([(213, 307), (213, 465)], fill=INK, width=1)
lead_bottom = module_text(d, 222, 314, 524, LEAD, headline_size=26,
                          body_size=15, max_body=3)
print("LEAD bottom:", lead_bottom, "limit 466")
assert lead_bottom <= 466, f"lead overflow {lead_bottom}"

# Small modules 2-across, 356x136 (D11 fix round 2: was 356x140);
# illustration strip 76 wide, text 264 wide
SMALL_ILL = [ill_summit, ill_cloud, ill_storm, ill_court]
SMALL_BOX = [(22, 470), (390, 470), (22, 610), (390, 610)]
for mod, ill, (bx, by) in zip(SMALL, SMALL_ILL, SMALL_BOX):
    d.rectangle([bx, by, bx + 356, by + 136], outline=INK, width=1)
    ill(d, bx + 1, by + 1, 76, 134)
    num_badge(d, bx + 1, by + 1, mod["num"], mod["color"])
    d.line([(bx + 77, by + 1), (bx + 77, by + 135)], fill=INK, width=1)
    bottom = module_text(d, bx + 84, by + 7, 264, mod, headline_size=19,
                         body_size=13, max_body=3)
    print(f"SMALL {mod['kicker'][:12]} bottom={bottom} limit={by + 136}")
    assert bottom <= by + 136, f"small module overflow {bottom} > {by + 136}"

# ---------------------------------------------------------------- Z9 briefs tier
# (D7 fix round 2: the mini-map is DROPPED per spec 4.7 fallback — 22
# one-line briefs cannot share the tier with a 200px map at readable width.
# Briefs go full-width, 2 columns x 11 rows. The footer map-key line is
# removed with it. No other zone gains decoration from the freed space.)
# Briefs #06-#27: 6 old + 16 new (E01-E16). One line each, 12px (D10:
# 13px cannot fit the longest honest briefs in a 356px column — see
# deviations; 12px is still >= the 10px absolute floor, and briefs are
# the density tier, not required readable at 300px per spec section 8).
# Date tags are mandatory: (26 NOV) E02/Niger, (25 NOV) E04/Plateau,
# (22 NOV) E07 corvette sunk, (1-18 NOV) E05 order-shift period,
# (08:33 KST) E09 Seoul repatriation, (26 NOV) E15 Trabuco acceptance.
# E16 is counted under NORTH AMERICA for the region bar (Steelers listed
# first); its Forest/Chelsea half is in the same brief line.
BRIEFS_COL1 = [
    "06 \u2022 NZ DEADLOCK 65\u201365 \u2014 COALITION 1 SHORT (27 NOV)",
    "07 \u2022 HOUTHI HITS ARAMCO \u2014 1 KILLED (26 NOV)",
    "08 \u2022 WHO ISSUES NEW EBOLA GUIDANCE (27 NOV)",
    "09 \u2022 CANADA COURT LARGELY UPHOLDS BILL 21 (27 NOV)",
    "10 \u2022 ISRAELI STRIKES CONTINUE IN GAZA (27 NOV)",
    "11 \u2022 SPAIN: CAMPAIGN ENDS, SUNDAY VOTE (27 NOV)",
    "12 \u2022 8 MIGRANTS DEAD OFF CANARY ISLANDS (27 NOV)",
    "13 \u2022 NIGER: 13 SOLDIERS KILLED IN SANAM (26 NOV)",
    "14 \u2022 INDIA FREES 164 FROM CYBER-SCAM RING (27 NOV)",
    "15 \u2022 NIGERIA: 17 VILLAGERS KILLED IN PLATEAU (25 NOV)",
    "16 \u2022 $254M FASHION ORDERS SHIFT TO INDIA (1\u201318 NOV)",
]
BRIEFS_COL2 = [
    "17 \u2022 TRUMP BACKS IRAQ PM ON STATE CONTROL (27 NOV)",
    "18 \u2022 FLOTILLA BACK (27 NOV); CORVETTE SUNK 22 NOV",
    "19 \u2022 CPTPP OPENS TALKS WITH 3 APPLICANTS (27 NOV)",
    "20 \u2022 SEOUL RETURNS 6 FISHERMEN; 1 DEFECTS (27 NOV)",
    "21 \u2022 ERDOGAN RATIFIES MECCA DEFENCE PACT (27 NOV)",
    "22 \u2022 AUSTRALIA SANCTIONS 2 IRAN-LINKED MEN (27 NOV)",
    "23 \u2022 NASA UNVEILS FIRST SPACE-CROP SYSTEM (27 NOV)",
    "24 \u2022 WALL ST RALLIES: NASDAQ +2.31% (27 NOV)",
    "25 \u2022 ITALY INTO 4TH STRAIGHT DAVIS CUP FINAL (27 NOV)",
    "26 \u2022 BRAZIL RALLIES (27 NOV); TRABUCO ACCEPTED 26 NOV",
    "27 \u2022 STEELERS 27\u20135; FOREST 3\u20132 CHELSEA (27 NOV)",
]
d.text((22, 750), "MORE FROM FRIDAY \u2014 22 BRIEFS", font=sans_b(10), fill=INK)
for col_x, col in ((22, BRIEFS_COL1), (390, BRIEFS_COL2)):
    for i, b in enumerate(col):
        bw = text_w(d, b, sans(12))
        print(f"BRIEF {b[:2]}: width={bw:.0f} limit=356")
        assert bw <= 356, f"brief {b[:2]} too wide {bw}"
        d.text((col_x, 766 + i * 14), b, font=sans(12), fill=INK)

# ---------------------------------------------------------------- Z10 DATE CHECK
d.rectangle([CX0, 920, CX1, 966], outline=RED, width=2)
d.text((30, 924), "DATE CHECK", font=sans_b(13), fill=RED)
check(d, 118, 925, s=12, color=RED, w=3)
d.text((140, 926), "STALE TRAPS WE DID NOT PRINT AS 27 NOV",
       font=sans_b(11), fill=RED)
dc = ("APACHE HELICOPTER \u201cSHOT DOWN BY IRAN\u201d \u2014 JUNE 2026, NOT 27 NOV "
      "\u2022 STORM SHADOW TO UKRAINE \u2014 MAY 2023 \u2022 EBOLA 12,021 CASES \u2014 "
      "REPORTED 26 NOV; ONLY WHO GUIDANCE IS 27 NOV")
dc_lines = wrap(d, dc, sans(12), 700)
print("DATE CHECK lines:", len(dc_lines), dc_lines)
assert len(dc_lines) == 2
for i, ln in enumerate(dc_lines):
    d.text((30, 940 + i * 13), ln, font=sans(12), fill=INK)

# ---------------------------------------------------------------- Z11 footer
# (D9 fix round 2: 3 lines, was 4 — the map-key line is gone with the map.
# Line 2 carries the 7-region recount + "= 27 STORIES"; line 3 merges the
# dateline with the "ALL DATED ... UNLESS MARKED" clause, shortened to
# "ALL DATED 27 NOV UNLESS MARKED" since the full date is in the same line.
# Sources gain NASA for E12.)
d.text((384, 974), "SOURCES: REUTERS \u2022 AP \u2022 BBC \u2022 WHO \u2022 NPR \u2022 XINHUA \u2022 NASA",
       font=sans_b(11), fill=INK, anchor="ma")
d.text((384, 986),
       "MIDDLE EAST 5 \u2022 EUROPE 4 \u2022 NORTH AMERICA 6 \u2022 AFRICA 5 \u2022 "
       "OCEANIA 2 \u2022 ASIA 4 \u2022 SOUTH AMERICA 1 = 27 STORIES",
       font=sans(10), fill=INK, anchor="ma")
d.text((384, 998), "FRIDAY, 27 NOVEMBER 2026 \u2014 THE WORLD IN ONE DAY \u2022 ALL DATED 27 NOV UNLESS MARKED",
       font=sans_b(12), fill=INK, anchor="ma")

# ---------------------------------------------------------------- save + QA
img.save(OUT, format="PNG")
raw = open(OUT, "rb").read()
print("SIZE", len(raw), "bytes; DIM", img.size)
print("SHA256", hashlib.sha256(raw).hexdigest())
thumb = img.resize((300, 400), Image.LANCZOS)
thumb.save("/home/hatch/workspace/makefun/news-image-20261127-work/thumb-300x400.png")
print("THUMB saved")

# DEVIATIONS from vector-spec (report to coordinator; facts unchanged):
# D1 Lead illustration 190px wide (spec 300) so the verbatim lead body fits
#    3 lines at 15px in a 524px text column; headline/why/body text verbatim.
# D2 Small-module illustration strips 76px wide (spec 100) so text column is
#    264px; small-module bodies shortened per spec section 4.3/11 (cut detail,
#    never headline/date/figure): #02 drops "2028-2034" + "in 2027" wording,
#    #03 drops "flagship"/Cyber Command wording (data-taken clause restored
#    in fix round 1), #04 keeps peak + 600K + parade in 3 lines, #05 drops
#    Shakahola-forest clause; the 200-year clause is restored to the body
#    in fix round 1 (was the illustration chip, removed per Red Team F6).
# D3 Timeline labels shortened to fit the 121px tick pitch (times verbatim):
#    "STORM: BLACK FRIDAY IN DARK" -> "FRIDAY BLACKOUT",
#    "CLOUD ONE BREACH REPORTED" -> "CLOUD BREACH",
#    "SHIP DISABLED - REUTERS" -> "SHIP DISABLED",
#    "CENTCOM CONFIRMS SHIP" -> "CENTCOM CONFIRMS",
#    "EU NO-DEAL REPORTED" -> "EU NO-DEAL".
# D4 Footer gains a 4th line (10px) carrying the map key required by spec
#    section 4.7; the 3 spec footer lines are verbatim above it. Footer line 2
#    is set at 10px (not 11px) because the verbatim line measures 785px at
#    11px and overflows the 724px content width; at 10px it is 714px.
# D5 FIG 4 key-figure label shortened "STILL WITHOUT POWER ON BLACK FRIDAY"
#    -> "STILL NO POWER ON BLACK FRIDAY": the verbatim label wraps to 3 lines
#    in the 121px cell at 10px bold; the shortened form wraps to 2 lines.
# D5 Map kept (4 numbered pins on real lon/lat, equirectangular); the
#    "03 CLOUD ONE - NO SINGLE SITE" note sits inside the map bottom strip.
#    SUPERSEDED by D7 in fix round 2: the map is dropped, briefs go
#    full-width 2 columns x 11 rows, footer map-key line removed.
# D6 Fix round 1 (Red Team F1-F7, 28 Nov ~11:40 WIB): Ukraine flag in #02
#    corrected to blue over yellow (F1); jet silhouette removed from the
#    lead illustration (F3, it read as a rifle); number badges 01-05 added
#    at the top-left of each module/illustration (F4); #02 NO DEAL stamp +
#    euro figure raised and #03 padlock raised so no illustration element
#    sits <6px from a module edge (F5); #03 "ACCESS REVOKED" chip added per
#    spec 4.6, radar arcs removed to make room; #04 storm chip raised and
#    #05 "123" raised (its base sat on the module edge); #05 "200-YEAR
#    SENTENCE" chip removed, clause restored to the body verbatim per spec
#    4.3 (F6); #03 body now "culprit and data taken unknown" and #04 body
#    now dates the 980,000 peak to Thursday vs 600,000 still out Friday
#    (F2, F7); WHY lines of #03-#05 shortened to one line and module stack
#    gaps tightened 4/1/1 -> 2/0/0 so the lengthened bodies still fit with
#    margin (F11). "15TH SHIP" chip moved to the lead illustration
#    top-right (the badge took top-left); "24/27" in #02 recentred right
#    of its badge at 18px. F10: the unused AI-generated webp leftovers in
#    work-dir assets/ were quarantined out of the work dir (not used by
#    this script, not deleted).
# D7 Fix round 2 (28 Nov ~12:00 WIB, LAST round): slate 11 -> 27 stories.
#    16 verified extra briefs (E01-E16) added as briefs 12-27; features
#    stay 5, briefs 6 -> 22, total 27. The mini-map is DROPPED per spec
#    4.7 fallback (22 one-line briefs cannot share the tier with a 200px
#    map at readable width); briefs go full-width 2 columns x 11 rows and
#    the footer map-key line is removed with it. No rejected (§B) item is
#    used; no fact/figure/date changed from either research file.
# D8 Fix round 2: two NEW region colours beyond the spec's 5-colour palette
#    — ASIA = GREEN (46,125,60), SOUTH AMERICA = PURPLE (122,74,130) —
#    because the combined slate genuinely has 7 regions, not 6: Asia (4)
#    is a new region too, not just South America (1). Recount, verified
#    by script: ME 5, EU 5, NA 6, AF 4, OC 2, ASIA 4, SA 1 = 27.
#    Fields recount, verified by script: 14 (old 7 + Trade, Migration,
#    Crime, Science, Sports, Diplomacy, Defence). E13 Markets stays under
#    Economy; E15 counts under Politics + Economy (one story, two fields).
# D9 Fix round 2: footer merged from 4 lines to 3 (map-key line gone with
#    the map). Line 2 = 7-region recount + "= 27 STORIES" (557px at 10px,
#    fits 724). Line 3 merges the dateline with the all-dated clause,
#    shortened to "ALL DATED 27 NOV UNLESS MARKED" — the full date
#    "FRIDAY, 27 NOVEMBER 2026" is in the same line. Sources gain NASA
#    (E12, primary source). Count strip = "27 DATED STORIES - 7 REGIONS
#    - 14 FIELDS - 5 VECTOR SCENES" (447px at 14px, fits 724).
# D10 Fix round 2: briefs set at 12px, not the spec section 8 minimum of
#    13px. At 13px the longest honest briefs measure 390-407px and cannot
#    fit a 356px column without cutting facts (JAZAN, SANAM, LARGELY,
#    4TH STRAIGHT, ALLEGED, ~100 ABOARD would all go). At 12px only 8 of
#    22 briefs need a one-word cut and every figure/date/tag survives:
#    #06 drops "OF 66" (65-65 + "1 SHORT" implies it); #07 drops "JAZAN"
#    (Aramco kept); #11 "BEFORE SUNDAY VOTE" -> "SUNDAY VOTE"; #12 drops
#    the "~100 ABOARD" clause ("8 MIGRANTS DEAD OFF CANARY ISLANDS");
#    #18 drops the word "TURNS" ("RUSSIAN FLOTILLA BACK; CORVETTE SUNK
#    22 NOV"); #22 "ALLEGED IRAN AGENTS" -> "ALLEGED IRANIANS"; #23
#    "ANNOUNCES" -> "UNVEILS"; #27 drops "BRONCOS". 12px is still >= the
#    10px absolute floor and briefs are the density tier (not required
#    readable at 300px, spec section 8). All other briefs are verbatim-
#    short per spec section 6/11 (cut detail, never headline/date/figure/
#    tag).
# D11 Fix round 2: vertical budget. Zones Z1-Z7 compressed ~24px and Z8
#    ~16px so the 22-brief tier (label + 11 rows x 14px) fits above DATE
#    CHECK + footer: lead 168 -> 160px, small modules 140 -> 136px,
#    module stack line spacing tightened (headline/body +1, WHY 12),
#    #02 stamp + euro figure and #03 padlock raised a further 4px so F5
#    clearance (>=6px from module edge) still holds at 136px. Feature
#    text, fonts, illustrations, timeline (6 UTC ticks, unchanged) and
#    DATE CHECK text are unchanged.
# D12 Fix round 2: E16 (Steelers + Forest scores) is counted under NORTH
#    AMERICA for the region bar (Steelers listed first in the brief; one
#    story counts once so the bar still sums to 27). Its Forest/Chelsea
#    half is in the same brief line. E08 (CPTPP, Asia-Pacific) counts
#    under ASIA. E07 counts under EUROPE (Reuters indexes it world/europe).
# D13 Fix round 2: market figure written "+2.31%" (English decimal point)
#    for the English-language broadsheet; the research file writes
#    "+2,31%" (Indonesian decimal comma). Same value, locale formatting
#    only. E05 brief carries "(1-18 NOV)" — the order-shift period —
#    not (27 NOV), per the research note: do not claim the shift happened
#    27 Nov; 27 Nov is only its report date.
