#!/usr/bin/env python3
"""news-image-20261127 — CARDS REBUILD (Config A, square 1024x1024).

Draws entry-cards.png 1024x1024 flat vector from PIL primitives + Liberation
fonts. No external assets, no photos, no network, no timestamps, NO RANDOMNESS
at all (no `random` import anywhere): same bytes every run, verified by two
separate-process runs with matching sha256.

Single content source: compose_vector.py (636 lines, final text post N1-N4
corrections). Fixed zones (top bar, masthead, deck, region chips, timeline
UTC, key figures, DATE CHECK, footer) VERBATIM from there. Layout per
cards-spec.md Config A (hero #01 + rows 02-06 / 07-11 + index 12-27 + map).
briefs-extra.md was used ONLY as background; no text was taken from it, and
cards 06-11 carry NO invented SOURCE line (spec section 8a, note).

MEASURED DEVIATIONS from cards-spec.md (all forced by real PIL measurement,
see build-cards.md for the numbers — nothing was silently shrunk):
  M1  Headlines are 4 lines, not 3, at 28 px in a 182 px text column for
      #02, #03, #09 (and #05 at 28 px is 5 lines). Spec section 6 estimates
      were wrong: Liberation Serif Bold caps run ~18-19 px/char at 28 px,
      so a 182 px column fits ~9-10 caps per line. NO extra words were cut
      (that needs coordinator approval first): #05 and #07 use the allowed
      26 px fallback (#05: 5 -> 4 lines, #07: 4 -> 3 lines); #02/#03/#09
      stay at 28 px with 4 lines and their rows grow (min-height rule,
      spec section 3.2/10). Bodies of #02/#03/#05 stay deleted per spec
      section 6 rule 4 + section 9.2.
  M2  Kicker is 10 px bold, not 11 px: at 11 px "NORTH AMERICA - UNITED
      STATES" alone is 196 px > 182 px text width; at 10 px it is 178 px.
  M3  Status pill sits on its OWN line under the kicker (not the same row):
      kicker + pill never fits one 182 px row (e.g. #09: 142 + 103 + gaps
      = 279 px). Date pill "(26 NOV)" rides on the same pill line (#07).
  M4  Index is 12 px, not 14 px: longest verbatim line is 410 px at 14 px
      (381 px at 13 px) vs a 364 px column; at 12 px the worst bold-city
      line is 354 px and fits. Number + city stay bold.
  M5  Inter-group gaps are 8 px (spec 3.1 says 10 px, spec 3.3 step 4
      allows 10 -> 8 px) to absorb the taller rows; within-card gaps are
      2 px, so the grouping ratio is 8:2 = 4x (better-layout: >= 2x).
      Masthead 88 px and hero 126 px kept; illustration strip 55 px kept.
  M6  Map window is lon -170..190 (not the spec's literal -180..180):
      Wellington (174.78 E) would clip at the right edge of a 250 px
      full-world map (x = 246 of 250). Projection stays equirectangular
      with a declared uniform scale (see MAP section).
  M7  "08:33 KST" (#20) has no body/index slot (the verbatim index line
      has no room for it at 12 px): it rides in the map sub-caption
      ("pins 01-11 - dots 12-27 - 20 SEOUL 08:33 KST") so the tag exists
      on the page, per spec section 11 item 5.
  M8  Timeline ticks are inline (time + label on one row, 13 px mono bold
      + 12 px sans) because a 22 px strip cannot stack time/label/rule in
      three rows; times and labels are verbatim.
  M9  Card SOURCE lines are 9 px, not 11 px: verbatim lines measure
      189-210 px at 11 px vs a 182 px text column, so #04/#05 bled into
      the next card (#05's final "6" was painted over by #06's body).
      At 9 px the longest (#05) is ~172 px. Hero source stays 11 px.
  M10 Masthead date is 76 px, not 84 px: at 84 px the glyph ink bottom
      (~Y_MAST+108) struck through the deck line; at 76 px ink ends
      ~Y_MAST+84, clear of the deck at Y_DECK. Masthead box stays 88 px.
  M11 (round 1, RT-01): NO map repulsion — pins/dots drawn EXACTLY at true
      lon/lat (nudge 0.0 px, max 0.0 px); pin diameter 14 -> 11 px; numbers
      moved to haloed callouts (region colour, 9 px bold, 2 px white
      stroke) at fixed per-pin offsets, joined by leader lines that are
      clearly visible (4 px white underlay + 2 px INK core). The old
      cap-14 px repulsion displaced pins up to 13.6 px = 20.6 deg (RT-01:
      Brussels drawn at 71.4 N). Drawn positions are now validated by
      inversion (DRAWNCHECK lines in the log). Known minor overlaps: a
      callout number's white halo can touch a neighbouring marker's edge
      (e.g. "08" halo grazes the Sanam dot top, "10" halo grazes the Mecca
      dot top) — numbers stay readable, dots stay identifiable; see
      fix-round1.md.
  M12 (round 1, RT-02): kicker in non-illustrated cards moved by+1 -> by+8,
      below the 6 px region bar (the bar struck through kicker capitals of
      #06-#11). No height change (block stays 16 px); slack still 14 px.
  M13 (round 1, RT-06): region chips EU 4/AF 5 -> EU 5/AF 4, following the
      research file (briefs-extra.md E01: Canary Islands = Europe (Spain))
      and compose_vector.py D8 (EU 5/AF 4); total stays 27. Dot #12 was
      already drawn EU blue. Spec §8b corrected the same way (see
      fix-round1.md).

Skills applied (see build-cards.md for the mapping):
  - better-layout: grouping by space (M5), shared edges x=12/1012,
    one spacing step per level, order by importance, min-height rows,
    clip planning (every headline measured before drawing).
  - generate2dmap "Plan before art": projection/scale/anchor declared
    in the MAP section; every pin from real lon/lat; land check per pin.
  - procedural-gen: zero randomness; data first (layout measured from
    data, then rendered); validation asserts; 2x separate-process digest.
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/home/hatch/workspace/makefun/news-image-20261127-work/entry-cards.png"
THUMB = "/home/hatch/workspace/makefun/news-image-20261127-work/thumb-cards-300x300.png"

PAPER = (245, 237, 218)
INK = (22, 21, 19)
RED = (169, 50, 38)
BLUE_EU = (47, 85, 151)
NAVY = (30, 58, 95)
NAVY_DARK = (20, 40, 66)
RUST = (166, 58, 46)
OCHRE = (156, 107, 26)
TEAL = (46, 110, 106)
GREEN = (46, 125, 60)       # region ASIA (from compose_vector.py)
PURPLE = (122, 74, 130)     # region SOUTH AMERICA (from compose_vector.py)
SLATE = (90, 90, 85)
TINT = (233, 223, 198)
LAND = (210, 198, 168)      # map land: darker tint of PAPER (spec 4.1)
LAND_LINE = (140, 128, 100)
WHITE = (253, 249, 238)
YELLOW = (232, 196, 80)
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


def pill(d, x, y, text, fill, h=15, fnt=None):
    """Status pill: white bold text on filled rect, height 15 (M3)."""
    fnt = fnt or sans_b(10)
    tw = d.textlength(text, font=fnt)
    w = int(tw) + 12
    d.rectangle([x, y, x + w, y + h], fill=fill)
    d.text((x + 6, y + 2), text, font=fnt, fill=WHITE)
    return w


def num_badge(d, x, y, num, color):
    """Number badge 22x16, white Sans Bold 10 on region colour (spec 3.2)."""
    d.rectangle([x, y, x + 22, y + 16], fill=color)
    d.text((x + 11, y + 2), num, font=sans_b(10), fill=WHITE, anchor="ma")


def check(d, x, y, s=13, color=RED, w=3):
    """Vector check mark: two lines, never a glyph."""
    d.line([(x, y + s * 0.55), (x + s * 0.4, y + s * 0.95),
            (x + s, y)], fill=color, width=w)


# ------------------------------------------------------------------ DATA
# Region colours (verbatim from compose_vector.py).
REG = {"ME": RUST, "EU": BLUE_EU, "NA": NAVY, "AF": OCHRE,
       "OC": TEAL, "ASIA": GREEN, "SA": PURPLE}

# Cards 01-11. Headlines are the section-6 finals (approved cuts applied,
# nothing further cut). hl_size: 30 hero, 28 target, 26 floor (M1: #05/#07).
# body=None means deleted per spec 6 rule 4 (headline 3+ lines) / 9.2.
# source=None for 06-11: no verified source in compose_vector.py or
# briefs-extra.md — never invent one (spec 8a note).
CARDS = [
    {"num": "01", "kicker": "MIDDLE EAST \u2014 GULF OF OMAN", "reg": "ME",
     "pill": "DEVELOPING", "pill_fill": RUST, "hl_size": 30,
     "headline": "US DISABLES SHIP BREACHING IRAN BLOCKADE",
     "body": ("CENTCOM says the Palau-flagged bulk carrier Pacific Archer was stopped "
              "in the Gulf of Oman. Its propulsion was disabled; the civilian crew "
              "was unharmed."),
     "why": ("WHY IT MATTERS: The Gulf chokepoint stays shut \u2014 oil and shipping "
             "face another escalation."),
     "source": "SOURCE: REUTERS + AP, 27 NOV 2026"},
    {"num": "02", "kicker": "EUROPE \u2014 BRUSSELS", "reg": "EU",
     "pill": "NO DEAL", "pill_fill": RED, "hl_size": 28,
     "headline": "EU SUMMIT FAILS: \u20ac45BN UKRAINE LOAN",
     "body": None, "why": None,
     "source": "SOURCE: XINHUA / AP, 27 NOV 2026"},
    {"num": "03", "kicker": "NORTH AMERICA \u2014 UNITED STATES", "reg": "NA",
     "pill": "BREACH", "pill_fill": NAVY, "hl_size": 28,
     "headline": "HACKERS BREACH US AIR FORCE CLOUD",
     "body": None, "why": None,
     "source": "SOURCE: REUTERS, 27 NOV 2026"},
    {"num": "04", "kicker": "NORTH AMERICA \u2014 EAST COAST", "reg": "NA",
     "pill": "BLACKOUT", "pill_fill": NAVY, "hl_size": 28,
     "headline": "BLACK FRIDAY IN THE DARK",
     # spec 6 rule 3b: TWO secondary details cut so the body fits the
     # 2-line cap (rule 4): "at its Thu peak" AND "Macy's parade postponed
     # to Saturday" (RT-05: the Macy's cut was NOT disclosed in build-cards.md
     # §"Potongan teks" — disclosed here + in fix-round1.md; no text added).
     # Peak figure 980,000 + 600,000 still out Friday are intact.
     # Measured: 2 lines at 14 px in 182 px.
     "body": "Storm cut power to 980,000; 600,000 still out Fri.",
     "why": None,
     "source": "SOURCE: NPR / PEOPLE, 27 NOV 2026"},
    {"num": "05", "kicker": "AFRICA \u2014 MOMBASA", "reg": "AF",
     "pill": "VERDICT", "pill_fill": OCHRE, "hl_size": 26,
     "headline": "CULT LEADER GUILTY OVER 123 DEATHS",
     "body": None, "why": None,   # deleted per spec 6 rule 4 + 9.2
     "source": "SOURCE: REUTERS / BBC, 27 NOV 2026"},
    {"num": "06", "kicker": "OCEANIA \u2014 WELLINGTON", "reg": "OC",
     "pill": "DEADLOCK", "pill_fill": TEAL, "hl_size": 28,
     "headline": "NZ DEADLOCK 65\u201365",
     "body": "Coalition 1 short; no majority.", "why": None, "source": None},
    {"num": "07", "kicker": "MIDDLE EAST \u2014 SAUDI ARABIA", "reg": "ME",
     "pill": "STRIKE", "pill_fill": RUST, "hl_size": 26,
     "date_pill": "(26 NOV)",
     "headline": "HOUTHI HITS ARAMCO \u2014 1 KILLED",
     "body": None, "why": None, "source": None},
    {"num": "08", "kicker": "AFRICA \u2014 GLOBAL (WHO)", "reg": "AF",
     "pill": "GUIDANCE", "pill_fill": OCHRE, "hl_size": 28,
     "headline": "WHO ISSUES NEW EBOLA GUIDANCE",
     "body": None, "why": None, "source": None},
    {"num": "09", "kicker": "NORTH AMERICA \u2014 OTTAWA", "reg": "NA",
     "pill": "LARGELY UPHELD", "pill_fill": NAVY, "hl_size": 28,
     "headline": "CANADA COURT UPHOLDS BILL 21",
     "body": None, "why": None, "source": None},
    {"num": "10", "kicker": "MIDDLE EAST \u2014 GAZA", "reg": "ME",
     "pill": "WAR", "pill_fill": RUST, "hl_size": 28,
     "headline": "GAZA STRIKES CONTINUE",
     "body": "Israeli strikes continue in Gaza.", "why": None, "source": None},
    {"num": "11", "kicker": "EUROPE \u2014 MADRID", "reg": "EU",
     "pill": "VOTE", "pill_fill": BLUE_EU, "hl_size": 28,
     "headline": "SPAIN VOTES SUNDAY",
     "body": "Campaign ends before Sunday's vote.", "why": None, "source": None},
]

# Index 12-27: (number, segments) — each segment (text, bold?).
# Verbatim from compose_vector.py section 8b; number + city/place bold (M4).
INDEX = [
    ("12", [("12 \u2022 ", True), ("8 MIGRANTS DEAD OFF ", False),
            ("CANARY ISLANDS", True), (" (27 NOV)", False)]),
    ("13", [("13 \u2022 ", True), ("NIGER: 13 SOLDIERS KILLED IN ", False),
            ("SANAM", True), (" (26 NOV)", False)]),
    ("14", [("14 \u2022 ", True), ("INDIA", True),
            (" FREES 164 FROM CYBER-SCAM RING (27 NOV)", False)]),
    ("15", [("15 \u2022 ", True), ("NIGERIA: 17 VILLAGERS KILLED IN ", False),
            ("PLATEAU", True), (" (25 NOV)", False)]),
    ("16", [("16 \u2022 ", True), ("$254M FASHION ORDERS SHIFT TO ", False),
            ("INDIA", True), (" (1\u201318 NOV)", False)]),
    ("17", [("17 \u2022 ", True), ("TRUMP BACKS ", False), ("IRAQ", True),
            (" PM ON STATE CONTROL (27 NOV)", False)]),
    ("18", [("18 \u2022 ", True),
            ("FLOTILLA BACK (27 NOV); CORVETTE SUNK 22 NOV", False)]),
    ("19", [("19 \u2022 ", True),
            ("CPTPP OPENS TALKS WITH 3 APPLICANTS (27 NOV)", False)]),
    ("20", [("20 \u2022 ", True), ("SEOUL", True),
            (" RETURNS 6 FISHERMEN; 1 DEFECTS (27 NOV)", False)]),
    ("21", [("21 \u2022 ", True), ("ERDOGAN RATIFIES ", False), ("MECCA", True),
            (" DEFENCE PACT (27 NOV)", False)]),
    ("22", [("22 \u2022 ", True), ("AUSTRALIA", True),
            (" SANCTIONS 2 IRAN-LINKED MEN (27 NOV)", False)]),
    ("23", [("23 \u2022 ", True), ("NASA", True),
            (" UNVEILS FIRST SPACE-CROP SYSTEM (27 NOV)", False)]),
    ("24", [("24 \u2022 ", True), ("WALL ST", True),
            (" RALLIES: NASDAQ +2.31% (27 NOV)", False)]),
    ("25", [("25 \u2022 ", True), ("ITALY", True),
            (" INTO 4TH STRAIGHT DAVIS CUP FINAL (27 NOV)", False)]),
    ("26", [("26 \u2022 ", True), ("BRAZIL", True),
            (" RALLIES (27 NOV); TRABUCO ACCEPTED 26 NOV", False)]),
    ("27", [("27 \u2022 ", True), ("STEELERS", True), (" 27\u20135; ", False),
            ("FOREST", True), (" 3\u20132 CHELSEA (27 NOV)", False)]),
]

# Fixed zones — VERBATIM from compose_vector.py (spec section 5).
TOPBAR_L = "THE WORLD IN ONE DAY"
TOPBAR_R = "27 DATED STORIES \u2022 7 REGIONS \u2022 14 FIELDS \u2022 5 VECTOR SCENES"
MASTHEAD_DAY = "FRIDAY"
MASTHEAD_DATE = "27 NOVEMBER 2026"
DECK = ("A ship stopped in the Gulf. A \u20ac45bn loan stalled in Brussels. "
        "America\u2019s Air Force cloud breached.")
REGIONS = [("MIDDLE EAST 5", RUST), ("EUROPE 5", BLUE_EU),
           ("NORTH AMERICA 6", NAVY), ("AFRICA 4", OCHRE),
           ("OCEANIA 2", TEAL), ("ASIA 4", GREEN), ("SOUTH AMERICA 1", PURPLE)]
TICKS = [("01:00", "NZ COUNT FINAL"), ("10:59", "FRIDAY BLACKOUT"),
         ("11:12", "CLOUD BREACH"), ("17:57", "SHIP DISABLED"),
         ("18:15", "CENTCOM CONFIRMS"), ("23:44", "EU NO-DEAL")]
FIGURES = [
    ("15TH", "SHIP DISABLED SINCE BLOCKADE BEGAN"),
    ("\u20ac45BN", "UKRAINE LOAN DELAYED \u2014 NO DEAL"),
    ("24/27", "EU STATES BACK THE LOAN"),
    ("600K", "STILL NO POWER ON BLACK FRIDAY"),
    ("123", "DEATHS \u2014 CULT LEADER GUILTY"),
    ("65\u201365", "NZ DEADLOCK \u2014 NO MAJORITY"),
]
DATECHECK_HEAD = "DATE CHECK"
DATECHECK_SUB = "STALE TRAPS WE DID NOT PRINT AS 27 NOV"
DATECHECK_BODY = (
    "APACHE HELICOPTER \u201cSHOT DOWN BY IRAN\u201d \u2014 JUNE 2026, NOT 27 NOV "
    "\u2022 STORM SHADOW TO UKRAINE \u2014 MAY 2023 \u2022 EBOLA 12,021 CASES \u2014 "
    "REPORTED 26 NOV; ONLY WHO GUIDANCE IS 27 NOV")
FOOTER_SRC = "SOURCES: REUTERS \u2022 AP \u2022 BBC \u2022 WHO \u2022 NPR \u2022 XINHUA \u2022 NASA"
FOOTER_DATE = ("FRIDAY, 27 NOVEMBER 2026 \u2014 THE WORLD IN ONE DAY "
               "\u2022 ALL DATED 27 NOV UNLESS MARKED")

# ------------------------------------------------------------------ MAP
# generate2dmap "Plan before art" — projection, scale and anchor declared
# explicitly here (deviation M6: window shifted so Wellington does not clip):
#   projection: equirectangular, lon/lat -> x/y, UNIFORM scale 0.66 px/deg
#   window: lon -170..+190 (360 deg -> 237.6 px, centred in the 250 px panel
#           with a +6.2 px left offset), lat +84..-58 (142 deg -> 93.7 px,
#           +1.1 px top offset inside the 96 px draw area)
#   anchor: lon -170 deg at panel x+6, lat +84 deg at panel y+1
# Coordinates are standard atlas values for the named places (Wikipedia /
# standard city coordinates). Sanam (14.83 N, 3.92 E) and El Hierro
# (27.75 N, 18.00 W) were verified by web lookup on 28 Nov 2026; the rest
# are well-known city coordinates. Pin 03 does NOT exist (Cloud One — no
# single site); pin 19 does NOT exist (CPTPP — Asia-Pacific, no one site).
# land_expected=False: 01 (ship in the Gulf of Oman), 12 (El Hierro is too
# small for the coarse coastline), 18 (flotilla/corvette offshore).
MAP_SCALE = 0.66
MAP_LON0, MAP_LAT0 = -170.0, 84.0
MAP_OFF_X, MAP_OFF_Y = 6.2, 1.1

# (id, label, lon, lat, kind, region, land_expected)
MAP_MARKERS = [
    ("01", "01", 58.5, 24.5, "pin", "ME", False),    # Gulf of Oman (ship)
    ("02", "02", 4.35, 50.85, "pin", "EU", True),    # Brussels
    ("04", "04", -74.01, 40.71, "pin", "NA", True),  # New York (East Coast)
    ("05", "05", 39.67, -4.05, "pin", "AF", True),   # Mombasa
    ("06", "06", 174.78, -41.29, "pin", "OC", True), # Wellington
    ("07", "07", 50.11, 26.28, "pin", "ME", True),   # Dhahran (Aramco)
    ("08", "08", 6.14, 46.20, "pin", "EU", True),    # Geneva (WHO)
    ("09", "09", -75.70, 45.42, "pin", "NA", True),  # Ottawa
    ("10", "10", 34.47, 31.50, "pin", "ME", True),   # Gaza
    ("11", "11", -3.70, 40.42, "pin", "EU", True),   # Madrid
    ("12", "12", -18.00, 27.75, "dot", "EU", False), # El Hierro (island)
    ("13", "13", 3.92, 14.83, "dot", "AF", True),    # Sanam, Niger
    ("14-16", "14\u00b716", 77.21, 28.61, "dot", "ASIA", True),  # Delhi, shared
    ("15", "15", 8.89, 9.93, "dot", "AF", True),     # Jos, Plateau State
    ("17", "17", 44.36, 33.31, "dot", "ME", True),   # Baghdad
    ("18", "18", 33.80, 31.50, "dot", "EU", False),  # Gaza coast (offshore)
    ("20", "20", 126.98, 37.57, "dot", "ASIA", True),  # Seoul
    ("21", "21", 39.82, 21.42, "dot", "ME", True),   # Mecca
    ("22", "22", 149.13, -35.28, "dot", "OC", True), # Canberra
    ("23", "23", -80.61, 28.39, "dot", "NA", True),  # Cape Canaveral (NASA)
    ("24", "24", -74.01, 40.71, "dot", "NA", True),  # New York (Wall St)
    ("25", "25", 11.34, 44.49, "dot", "EU", True),   # Bologna (Davis Cup)
    ("26", "26", -47.88, -15.79, "dot", "SA", True), # Brasilia
    ("27a", "27", -79.99, 40.44, "dot", "NA", True), # Pittsburgh
    ("27b", "27", -1.17, 52.95, "dot", "EU", True),  # Nottingham
]

# Coarse continent outlines (lon, lat). Schematic on purpose: at 250 px a
# simplified coastline is the honest choice; pins are validated against
# these same polygons (see the land check in the QA prints).
CONTINENTS = [
    [(-168, 66), (-160, 58), (-152, 60), (-145, 60), (-135, 58), (-130, 54),
     (-126, 49), (-124, 40), (-121, 34), (-117, 32), (-112, 29), (-109, 24),
     (-105, 20), (-101, 18), (-96, 16), (-92, 15), (-88, 14), (-84, 12),
     (-82, 9), (-80, 8), (-78, 7), (-80, 9), (-83, 10), (-85, 12), (-87, 13),
     (-88, 15), (-90, 18), (-91, 19), (-90, 21), (-87, 21), (-86, 22),
     (-84, 25), (-81, 26), (-80, 28), (-81, 31), (-78, 34), (-75, 35),
     (-74, 39), (-71, 41), (-70, 43), (-68, 44), (-66, 45), (-65, 44),
     (-62, 46), (-60, 47), (-64, 49), (-65, 50), (-60, 52), (-55, 52),
     (-60, 55), (-65, 58), (-65, 60), (-68, 58), (-72, 62), (-75, 62),
     (-78, 62), (-80, 66), (-85, 66), (-90, 69), (-95, 69), (-100, 68),
     (-110, 68), (-120, 70), (-130, 70), (-140, 70), (-150, 70),
     (-160, 71), (-168, 66)],
    [(-58, 64), (-54, 68), (-50, 72), (-44, 76), (-36, 76), (-28, 74),
     (-22, 70), (-26, 66), (-32, 64), (-40, 60), (-48, 60), (-55, 60)],
    [(-79, 9), (-77, 7), (-77, 4), (-79, 1), (-81, -3), (-80, -6),
     (-77, -10), (-75, -14), (-72, -18), (-70, -22), (-70, -26),
     (-70, -31), (-72, -36), (-73, -41), (-74, -46), (-74, -50),
     (-70, -54), (-66, -55), (-65, -52), (-66, -48), (-63, -42),
     (-59, -37), (-55, -34), (-51, -31), (-48, -27), (-43, -23),
     (-40, -20), (-38, -15), (-35, -9), (-35, -6), (-38, -4), (-41, -3),
     (-44, -2), (-48, 0), (-51, 2), (-54, 5), (-57, 7), (-60, 8),
     (-63, 10), (-68, 11), (-71, 12), (-75, 10), (-79, 9)],
    [(-17, 15), (-16, 20), (-15, 25), (-12, 28), (-9, 31), (-6, 33),
     (-2, 35), (2, 37), (8, 37), (11, 34), (15, 32), (20, 32), (25, 31),
     (30, 31), (32, 31), (34, 28), (36, 24), (37, 21), (39, 18), (41, 15),
     (43, 12), (48, 11), (51, 11), (48, 6), (44, 2), (41, -1), (40, -4),
     (39, -8), (38, -12), (36, -16), (35, -20), (33, -25), (29, -30),
     (26, -33), (21, -35), (18, -33), (16, -29), (14, -24), (13, -19),
     (12, -14), (12, -9), (13, -5), (10, -2), (9, 2), (6, 4), (2, 6),
     (-3, 5), (-8, 5), (-12, 8), (-15, 11), (-17, 14)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (4, 52), (8, 55), (8, 57),
     (11, 59), (6, 61), (10, 64), (15, 68), (20, 70), (25, 71), (30, 70),
     (35, 68), (40, 68), (45, 68), (50, 69), (55, 69), (60, 69), (65, 71),
     (70, 73), (75, 74), (80, 73), (85, 75), (90, 75), (95, 76), (100, 77),
     (105, 77), (110, 74), (115, 73), (120, 73), (125, 72), (130, 72),
     (135, 72), (140, 72), (145, 72), (150, 70), (155, 70), (160, 69),
     (165, 66), (170, 66), (178, 65), (178, 62), (172, 60), (165, 60),
     (160, 56), (158, 52), (155, 54), (150, 59), (145, 59), (142, 54),
     (140, 48), (138, 44), (136, 42), (134, 42), (131, 42), (129, 39),
     (127, 37), (127, 35), (129, 33), (131, 34), (134, 34), (137, 35),
     (139, 37), (141, 40), (141, 44), (143, 45), (144, 43), (142, 40),
     (140, 37), (137, 35), (134, 34), (131, 33), (129, 32), (127, 33),
     (125, 35), (123, 38), (121, 38), (120, 36), (119, 33), (121, 30),
     (122, 28), (120, 25), (117, 24), (114, 22), (111, 21), (109, 19),
     (107, 16), (105, 10), (104, 9), (102, 7), (100, 8), (99, 11),
     (98, 14), (97, 16), (95, 16), (93, 18), (92, 21), (90, 22),
     (88, 22), (86, 20), (84, 19), (82, 17), (80, 15), (80, 13),
     (78, 11), (77, 8), (75, 11), (73, 15), (72, 19), (70, 21),
     (68, 23), (66, 25), (64, 25), (62, 25), (60, 25), (58, 25),
     (56.5, 26.5), (59, 23.5), (59.5, 22), (58, 20), (56, 18),
     (54, 16), (51, 14.5), (48, 14), (45, 13), (43, 12.5), (42, 14),
     (41, 16), (40, 18), (39, 21), (38.5, 24), (37.5, 27), (36, 28.5),
     (35, 29), (34.3, 31.4), (34.9, 32.2), (35.9, 33.3), (36.2, 36.2),
     (33, 36.2), (30, 36.4), (27.5, 36.9), (26.5, 36.6), (24, 36.2),
     (23, 36.8), (22.5, 38), (22, 39.5), (21, 40.5), (19.5, 41.5),
     (19, 42), (18.5, 41), (18, 40.5), (16.5, 40), (16, 38.8),
     (15.8, 38.2), (16.3, 39.3), (15.5, 40), (14.5, 41), (13.5, 42.2),
     (12.5, 43.3), (11, 44), (9.5, 44.3), (8.5, 44), (7.5, 43.8),
     (6.5, 43.2), (5, 43.3), (3.5, 42.4), (2, 41.8), (0.5, 40.5),
     (-0.5, 39), (-1, 37.5), (-2, 36.8), (-4, 36.7), (-5.5, 36),
     (-6, 36.5), (-8, 37), (-8.8, 38.5), (-9, 39), (-9, 41), (-9, 43)],
    [(-5, 50), (-3, 53), (-5, 56), (-4, 58), (-2, 57), (0, 54), (1, 51),
     (-1, 50), (-3, 50)],
    [(130, 31), (132, 33), (134, 34), (136, 34), (138, 35), (139, 36),
     (140, 38), (141, 40), (141, 43), (143, 44), (145, 44), (143, 42),
     (141, 39), (139, 37), (137, 35), (135, 34), (133, 34), (131, 32)],
    [(113, -22), (114, -28), (115, -33), (117, -35), (120, -34),
     (124, -33), (128, -32), (132, -32), (135, -35), (137, -38),
     (140, -38), (142, -39), (145, -38), (147, -39), (150, -37),
     (152, -34), (153, -31), (153, -27), (151, -24), (147, -20),
     (143, -15), (142, -11), (139, -15), (136, -12), (133, -12),
     (130, -13), (127, -14), (124, -16), (121, -18), (118, -20),
     (114, -21), (113, -22)],
    [(174, -37), (176, -38), (178, -38), (177, -40), (175.5, -41.35),
     (174.5, -41.35), (173.5, -40), (173, -38.5), (174, -37)],
    [(167, -45), (169, -44), (171, -42), (173, -41), (172, -43),
     (170, -45), (168, -46), (167, -45)],
    [(44, -16), (47, -15), (50, -16), (49, -19), (47, -23), (45, -25),
     (44, -22), (43, -20), (44, -16)],
    [(109, 1), (111, 2), (114, 3), (117, 5), (118, 2), (117, -1),
     (115, -3), (112, -3), (110, -1), (109, 1)],
    [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (104, -5),
     (101, -1), (98, 2), (95, 5)],
    [(105, -6), (108, -7), (111, -7), (114, -8), (113, -8), (110, -7),
     (107, -7), (105, -6)],
    [(131, -1), (134, -2), (137, -3), (140, -4), (143, -6), (146, -7),
     (147, -9), (145, -8), (142, -8), (139, -7), (136, -4), (133, -2)],
]


def point_in_poly(lon, lat, poly):
    """Ray casting on lon/lat (equirectangular = same topology)."""
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)):
            xints = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xints:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(point_in_poly(lon, lat, p) for p in CONTINENTS)


def map_xy(lon, lat):
    """Equirectangular, uniform scale, declared anchor (see MAP header)."""
    return ((lon - MAP_LON0) * MAP_SCALE + MAP_OFF_X,
            (MAP_LAT0 - lat) * MAP_SCALE + MAP_OFF_Y)


# ------------------------------------------------------------------ LAYOUT
# Grid (spec 3.1, with measured adjustments M1/M5 logged in the header).
# Content frame: x 12..1012 (1000 wide). 5 columns, gap 8, padding 6.
COL_X = [12, 214, 416, 618, 820]
COL_W = [194, 194, 194, 194, 192]
TEXT_W = [w - 12 for w in COL_W]          # 182, 182, 182, 182, 180
ILL_H = 55                                # Row 2 illustration strip
GAP_GROUP = 8                             # M5: 8, not 10 (spec 3.3 step 4)
GAP_IN = 2                                # within-card gap -> 4x grouping

Y_TOPBAR, H_TOPBAR = 12, 22
Y_MAST, H_MAST = 34, 88
Y_DECK, H_DECK = 122, 20
Y_CHIPS, H_CHIPS = 142, 16
Y_UTC, H_UTC = 158, 22
Y_HERO, H_HERO = 188, 126
Y_KEYF, H_KEYF = 322, 50


def stack_height(card, tw, ill):
    """Card content height from DATA (no drawing): blocks + 2 px gaps."""
    blocks = []
    if ill:
        blocks.append(ILL_H)
        blocks.append(13)                     # kicker line (10 px bold)
    else:
        blocks.append(16)                 # badge/kicker row (Row 3)
    blocks.append(15)                     # pill line (M3)
    lh = card["hl_size"] + 1
    hl = wrap(_md, card["headline"], serif_b(card["hl_size"]), tw)
    blocks.append(len(hl) * lh)
    if card.get("body"):
        bl = wrap(_md, card["body"], sans(14), tw)
        assert len(bl) <= 2, f"card {card['num']} body {len(bl)} lines"
        blocks.append(len(bl) * 15)
    if card.get("source"):
        blocks.append(12)
    return sum(blocks) + GAP_IN * (len(blocks) - 1), len(hl)


_md = ImageDraw.Draw(Image.new("RGB", (10, 10)))
ROW2_H, ROW3_H = 0, 0
HL_LINES = {}
for _i, _c in enumerate(CARDS[1:6]):
    _h, _n = stack_height(_c, TEXT_W[_i], ill=True)
    HL_LINES[_c["num"]] = _n
    ROW2_H = max(ROW2_H, _h)
for _i, _c in enumerate(CARDS[6:11]):
    _h, _n = stack_height(_c, TEXT_W[_i], ill=False)
    HL_LINES[_c["num"]] = _n
    ROW3_H = max(ROW3_H, _h)
# Hero headline/body/WHY line counts (measured, asserted at draw time).
HERO_HL = wrap(_md, CARDS[0]["headline"], serif_b(30), 744)
HERO_BODY = wrap(_md, CARDS[0]["body"], sans(14), 744)
HERO_WHY = wrap(_md, CARDS[0]["why"], sans_b(13), 744)
assert len(HERO_HL) == 1 and len(HERO_BODY) == 2 and len(HERO_WHY) == 1

Y_ROW2 = Y_KEYF + H_KEYF + GAP_GROUP
Y_ROW3 = Y_ROW2 + ROW2_H + GAP_GROUP
Y_BOT, H_BOT = Y_ROW3 + ROW3_H + GAP_GROUP, 134
Y_DC, H_DC = Y_BOT + H_BOT + GAP_GROUP, 52
Y_FOOT, H_FOOT = Y_DC + H_DC + GAP_GROUP, 24
TOTAL_END = Y_FOOT + H_FOOT
assert TOTAL_END <= 1012, f"total {TOTAL_END} exceeds frame 1012"


# ------------------------------------------------------------------ ILLUSTRATIONS
# Adaptations of the compose_vector.py scenes to the new formats.
# Hero #01: 240x126 (was 190x158). Row 2 #02-#05: 182x55 horizontal strips
# (was 76x134 vertical) — same elements, simplified, nothing new added.
# Every element keeps >= 6 px clearance from its module edge (old F5 rule).

def ill_ship(d, x0, y0, w, h):
    """#01 bulk carrier, Gulf of Oman. Flat vector, intact ship, no sinking."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PAPER)
    d.rectangle([x0, y0, x0 + w, y0 + int(h * 0.33)], fill=TINT)
    d.rectangle([x0, y0 + int(h * 0.33), x0 + w, y0 + int(h * 0.58)],
                fill=NAVY_DARK)
    d.rectangle([x0, y0 + int(h * 0.58), x0 + w, y0 + int(h * 0.81)],
                fill=NAVY)
    d.rectangle([x0, y0 + int(h * 0.81), x0 + w, y0 + h], fill=TEAL)
    # funnel smoke: 3 grey ellipses (thin smoke, not fire)
    for sx, sy in [(0.58, 0.30), (0.62, 0.24), (0.66, 0.18)]:
        d.ellipse([x0 + w * sx, y0 + h * sy, x0 + w * sx + 14,
                   y0 + h * sy + 8], fill=GREY)
    # hull: bulk carrier, level, intact
    hy = int(h * 0.58)
    d.rectangle([x0 + 12, y0 + hy, x0 + w - 12, y0 + hy + 20], fill=INK)
    d.polygon([(x0 + w - 12, y0 + hy), (x0 + w - 2, y0 + hy + 8),
               (x0 + w - 12, y0 + hy + 20)], fill=INK)
    d.rectangle([x0 + 12, y0 + hy - 6, x0 + 34, y0 + hy], fill=INK)
    # 3 deck cranes (yellow)
    for fx in (0.22, 0.38, 0.53):
        cx = x0 + w * fx
        d.line([(cx, y0 + hy - 26), (cx, y0 + hy)], fill=YELLOW, width=3)
        d.line([(cx, y0 + hy - 26), (cx + 16, y0 + hy - 12)], fill=YELLOW,
               width=3)
        d.line([(cx + 16, y0 + hy - 12), (cx + 16, y0 + hy)], fill=YELLOW,
               width=2)
    # funnel
    d.rectangle([x0 + w * 0.62, y0 + hy - 20, x0 + w * 0.62 + 14, y0 + hy],
                fill=RUST)
    # small white splash at stern (disabled propulsion, not explosion)
    d.polygon([(x0 + 2, y0 + hy + 20), (x0 + 10, y0 + hy + 12),
               (x0 + 18, y0 + hy + 20), (x0 + 12, y0 + hy + 28),
               (x0 + 6, y0 + hy + 26)], fill=WHITE)
    # red dashed blockade line
    by = y0 + h - 8
    for bx in range(x0 + 4, x0 + w - 4, 12):
        d.line([(bx, by), (bx + 7, by)], fill=RED, width=2)
    # callout chips (inset >= 6 px from edges)
    d.rectangle([x0 + w - 74, y0 + 6, x0 + w - 6, y0 + 24], fill=WHITE,
                outline=INK)
    d.text((x0 + w - 70, y0 + 9), "15TH SHIP", font=sans_b(10), fill=INK)
    d.rectangle([x0 + w - 108, y0 + h - 30, x0 + w - 6, y0 + h - 12],
                fill=WHITE, outline=INK)
    d.text((x0 + w - 104, y0 + h - 27), "CREW UNHARMED", font=sans_b(10),
           fill=INK)


def ill_summit(d, x0, y0, w, h):
    """#02 EU summit table, horizontal strip. Badge takes top-left."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=TINT)
    d.text((x0 + 78, y0 + 6), "24/27", font=serif_b(16), fill=BLUE_EU,
           anchor="ma")
    # EU flag + Ukraine flag (blue over yellow — F1 fix kept)
    d.rectangle([x0 + 28, y0 + 24, x0 + 48, y0 + 36], fill=BLUE_EU)
    for dx, dy in [(3, 2), (10, 2), (6, 6)]:
        d.ellipse([x0 + 28 + dx, y0 + 24 + dy, x0 + 32 + dx, y0 + 28 + dy],
                  fill=YELLOW)
    d.rectangle([x0 + 52, y0 + 24, x0 + 72, y0 + 36], fill=BLUE_EU)
    d.rectangle([x0 + 52, y0 + 30, x0 + 72, y0 + 36], fill=YELLOW)
    # round table + document
    d.ellipse([x0 + 76, y0 + 22, x0 + 110, y0 + 44], fill=INK)
    d.rectangle([x0 + 86, y0 + 28, x0 + 100, y0 + 38], fill=WHITE)
    d.line([(x0 + 88, y0 + 31), (x0 + 98, y0 + 31)], fill=INK, width=1)
    d.line([(x0 + 88, y0 + 35), (x0 + 98, y0 + 35)], fill=INK, width=1)
    # NO DEAL stamp + euro figure (right)
    d.rectangle([x0 + w - 72, y0 + 6, x0 + w - 6, y0 + 24], outline=RED,
                width=2)
    d.text((x0 + w - 39, y0 + 9), "NO DEAL", font=sans_b(10), fill=RED,
           anchor="ma")
    d.text((x0 + w - 39, y0 + 28), "\u20ac45BN", font=serif_b(14), fill=INK,
           anchor="ma")


def ill_cloud(d, x0, y0, w, h):
    """#03 Cloud One: ACCESS REVOKED chip + 3 racks + warning cluster."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=NAVY_DARK)
    # chip (below badge row, inset >= 6 px)
    d.rectangle([x0 + 28, y0 + 6, x0 + 92, y0 + 30], fill=WHITE, outline=RED)
    d.text((x0 + 60, y0 + 8), "ACCESS", font=sans_b(9), fill=RED, anchor="ma")
    d.text((x0 + 60, y0 + 18), "REVOKED", font=sans_b(9), fill=RED,
           anchor="ma")
    # 3 server racks
    for i in range(3):
        rx = x0 + 98 + i * 20
        d.rectangle([rx, y0 + 6, rx + 16, y0 + 48], fill=INK, outline=WHITE)
        for j in range(3):
            col = GREEN if (i + j) % 2 == 0 else YELLOW
            d.ellipse([rx + 3, y0 + 10 + j * 13, rx + 7, y0 + 14 + j * 13],
                      fill=col)
            d.line([(rx + 9, y0 + 12 + j * 13), (rx + 14, y0 + 12 + j * 13)],
                   fill=WHITE, width=1)
    # warning triangle + open padlock (one cluster, right)
    cx, cy = x0 + w - 16, y0 + 16
    d.polygon([(cx, cy - 9), (cx + 9, cy + 7), (cx - 9, cy + 7)], fill=RED)
    d.text((cx, cy - 5), "!", font=sans_b(10), fill=WHITE, anchor="ma")
    d.arc([x0 + w - 26, y0 + 30, x0 + w - 6, y0 + 42], start=180, end=360,
          fill=YELLOW, width=3)
    d.rectangle([x0 + w - 28, y0 + 36, x0 + w - 4, y0 + 46], fill=YELLOW)


def ill_storm(d, x0, y0, w, h):
    """#04 blackout vs Black Friday: split dark/lit + chip."""
    d.rectangle([x0, y0, x0 + w // 2, y0 + h], fill=NAVY_DARK)
    d.rectangle([x0 + w // 2, y0, x0 + w, y0 + h], fill=PAPER)
    # lightning zigzag (left half, clear of badge)
    d.polygon([(x0 + 40, y0 + 4), (x0 + 47, y0 + 4), (x0 + 42, y0 + 14),
               (x0 + 49, y0 + 14), (x0 + 38, y0 + 30), (x0 + 43, y0 + 16),
               (x0 + 37, y0 + 16)], fill=YELLOW)
    # dark house, no lights + fallen tree
    d.rectangle([x0 + 58, y0 + 26, x0 + 82, y0 + 46], fill=INK)
    d.polygon([(x0 + 56, y0 + 26), (x0 + 70, y0 + 16), (x0 + 84, y0 + 26)],
              fill=INK)
    d.line([(x0 + 58, y0 + 52), (x0 + 80, y0 + 38)], fill=INK, width=3)
    # lit shopfront (right half)
    d.rectangle([x0 + w // 2 + 8, y0 + 24, x0 + w - 8, y0 + 46],
                fill=YELLOW)
    d.rectangle([x0 + w // 2 + 12, y0 + 28, x0 + w // 2 + 20, y0 + 36],
                fill=INK)
    d.rectangle([x0 + w // 2 + 24, y0 + 28, x0 + w // 2 + 32, y0 + 36],
                fill=INK)
    # shopping bags
    d.rectangle([x0 + w // 2 + 10, y0 + 48 - 6, x0 + w // 2 + 20, y0 + 48],
                fill=RED)
    d.rectangle([x0 + w // 2 + 24, y0 + 48 - 6, x0 + w // 2 + 34, y0 + 48],
                fill=BLUE_EU)
    # callout chip, 2 lines (bottom-right, inset >= 6 px)
    d.rectangle([x0 + w - 76, y0 + h - 26, x0 + w - 6, y0 + h - 6],
                fill=WHITE, outline=INK)
    d.text((x0 + w - 41, y0 + h - 24), "600K", font=sans_b(9), fill=INK,
           anchor="ma")
    d.text((x0 + w - 41, y0 + h - 14), "STILL OUT", font=sans_b(9),
           fill=INK, anchor="ma")


def ill_court(d, x0, y0, w, h):
    """#05 Mombasa courthouse + scales + 123. No faces, no violence."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=TINT)
    # pediment + 3 columns (right of badge)
    d.polygon([(x0 + 30, y0 + 26), (x0 + 78, y0 + 12), (x0 + 126, y0 + 26)],
              fill=INK)
    for i in range(3):
        cx = x0 + 40 + i * 28
        d.rectangle([cx, y0 + 28, cx + 8, y0 + 48], fill=INK)
    d.rectangle([x0 + 30, y0 + 48, x0 + 126, y0 + 52], fill=INK)
    # scales of justice (centre-right)
    cx, cy = x0 + 148, y0 + 30
    d.line([(cx, cy - 6), (cx, cy + 12)], fill=INK, width=2)
    d.line([(cx - 11, cy - 6), (cx + 11, cy - 6)], fill=INK, width=2)
    d.polygon([(cx - 15, cy + 5), (cx - 7, cy + 5), (cx - 11, cy + 11)],
              fill=INK)
    d.polygon([(cx + 7, cy + 5), (cx + 15, cy + 5), (cx + 11, cy + 11)],
              fill=INK)
    d.text((x0 + w - 14, y0 + h - 24), "123", font=serif_b(18), fill=RUST,
           anchor="ma")

# ------------------------------------------------------------------ DRAW
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# Z0 frame (content 12..1012)
d.rectangle([12, 12, 1012, 1012], outline=INK, width=3)

# Z1 top bar (verbatim)
d.rectangle([12, Y_TOPBAR, 1012, Y_TOPBAR + H_TOPBAR], fill=INK)
d.text((22, Y_TOPBAR + 4), TOPBAR_L, font=sans_b(14), fill=WHITE)
d.text((1002 - text_w(d, TOPBAR_R, sans_b(14)), Y_TOPBAR + 4), TOPBAR_R,
       font=sans_b(14), fill=WHITE)

# Z2 masthead (verbatim)
fr, sp = MASTHEAD_DAY, 6
tot = sum(text_w(d, c, sans_b(16)) for c in fr) + sp * (len(fr) - 1)
x = 512 - tot / 2
for c in fr:
    d.text((x, Y_MAST), c, font=sans_b(16), fill=INK)
    x += text_w(d, c, sans_b(16)) + sp
# Date 76 px (not 84): at 84 px the glyph ink bottom (~y+108) struck
# through the deck line at Y_DECK; at 76 px ink ends ~Y_MAST+84 < Y_DECK.
d.text((512, Y_MAST + 16), MASTHEAD_DATE, font=serif_b(76), fill=INK,
       anchor="ma")

# Z3 deck (verbatim, 1 line)
d.text((512, Y_DECK + 1), DECK, font=serif_i(19), fill=RED, anchor="ma")

# Z4 region chips (verbatim counts)
parts, total = [], 0
for i, (lab, col) in enumerate(REGIONS):
    tw = text_w(d, lab, sans_b(12))
    total += 12 + tw
    if i:
        total += text_w(d, " \u2022 ", sans_b(12))
x = 512 - total / 2
for i, (lab, col) in enumerate(REGIONS):
    if i:
        sep = " \u2022 "
        d.text((x, Y_CHIPS + 2), sep, font=sans_b(12), fill=INK)
        x += text_w(d, sep, sans_b(12))
    d.ellipse([x, Y_CHIPS + 4, x + 8, Y_CHIPS + 12], fill=col)
    d.text((x + 12, Y_CHIPS + 2), lab, font=sans_b(12), fill=INK)
    x += 12 + text_w(d, lab, sans_b(12))
print(f"CHIPS total width={total:.0f} (limit 1000)")

# Z5 timeline UTC (verbatim times/labels; M8: inline time + label per tick)
d.text((12, Y_UTC + 5), "UTC", font=mono_b(12), fill=INK)
slot_x0, slot_w = 44, (1012 - 44) / 6
for i, (t, lab) in enumerate(TICKS):
    cx = slot_x0 + slot_w * (i + 0.5)
    comb = text_w(d, t, mono_b(13)) + 4 + text_w(d, lab, sans(12))
    sx = cx - comb / 2
    d.text((sx, Y_UTC + 5), t, font=mono_b(13), fill=INK)
    d.text((sx + text_w(d, t, mono_b(13)) + 4, Y_UTC + 5), lab,
           font=sans(12), fill=INK)
    d.line([(cx, Y_UTC + 1), (cx, Y_UTC + 4)], fill=INK, width=2)
d.line([(12, Y_UTC + H_UTC - 1), (1012, Y_UTC + H_UTC - 1)], fill=INK,
       width=1)

# Z6 hero #01 (full-width, illustration left 240x124 + text right)
d.rectangle([12, Y_HERO, 1012, Y_HERO + H_HERO], outline=INK, width=1)
ill_ship(d, 13, Y_HERO + 1, 240, H_HERO - 2)
num_badge(d, 13, Y_HERO + 1, "01", RUST)
d.line([(254, Y_HERO + 1), (254, Y_HERO + H_HERO - 1)], fill=INK, width=1)
hx, hw, hy = 262, 744, Y_HERO + 7
c0 = CARDS[0]
d.ellipse([hx, hy + 2, hx + 8, hy + 10], fill=RUST)
d.text((hx + 12, hy), c0["kicker"], font=sans_b(11), fill=INK)
kw = text_w(d, c0["kicker"], sans_b(11))
pill(d, hx + 12 + int(kw) + 8, hy - 1, c0["pill"], c0["pill_fill"])
hy += 17 + GAP_IN
for ln in HERO_HL:
    d.text((hx, hy), ln, font=serif_b(30), fill=INK)
    hy += 31
hy += GAP_IN
for ln in HERO_BODY:
    d.text((hx, hy), ln, font=sans(14), fill=INK)
    hy += 15
hy += GAP_IN
for ln in HERO_WHY:
    d.text((hx, hy), ln, font=sans_b(13), fill=INK)
    hy += 14
hy += GAP_IN
d.text((hx, hy), c0["source"], font=sans(11), fill=SLATE)
hy += 12
print(f"HERO text bottom={hy} limit={Y_HERO + H_HERO}")
assert hy <= Y_HERO + H_HERO

# Z7 key figures strip (verbatim; TINT background = grouping cue, spec 10)
d.rectangle([12, Y_KEYF, 1012, Y_KEYF + H_KEYF], fill=TINT)
cell_w = 1000 / 6
for i, (num, lab) in enumerate(FIGURES):
    cx = 12 + cell_w * (i + 0.5)
    if i:
        bx = 12 + cell_w * i
        d.line([(bx, Y_KEYF + 4), (bx, Y_KEYF + H_KEYF - 4)], fill=INK,
               width=1)
    d.text((cx, Y_KEYF + 2), num, font=serif_b(26), fill=INK, anchor="ma")
    lines = wrap(d, lab, sans_b(10), cell_w - 10)
    assert len(lines) <= 2, f"figure {num} label {len(lines)} lines"
    ly = Y_KEYF + 29
    for ln in lines[:2]:
        d.text((cx, ly), ln, font=sans_b(10), fill=INK, anchor="ma")
        ly += 12
    print(f"FIG {num}: label lines={len(lines)} {lines}")

# Z8/Z9 card rows
ILL = [ill_summit, ill_cloud, ill_storm, ill_court, None]


def draw_card(card, bx, by, bw, tw, ill_fn):
    """Draw one card; returns bottom y (must equal by + stack height)."""
    col = REG[card["reg"]]
    y = by
    if ill_fn:
        ill_fn(d, bx, by, bw, ILL_H)
        num_badge(d, bx, by, card["num"], col)
        y = by + ILL_H + GAP_IN
        # kicker, no dot: the badge already carries the region colour (M2)
        d.text((bx + 6, y), card["kicker"], font=sans_b(10), fill=INK)
        y += 13 + GAP_IN
    else:
        d.rectangle([bx, by, bx + bw, by + 6], fill=col)
        num_badge(d, bx, by, card["num"], col)
        # RT-02: kicker was drawn at by+1, ON the 6 px region bar (by..by+6),
        # so the bar struck through the capitals of #06-#11. Kicker now at
        # by+8 (2 px clear of the bar bottom); badge (bx..bx+22) does not
        # collide (kicker starts bx+28); pill line starts by+18, kicker ink
        # ends ~by+17.3 (no descenders in any kicker). Block height stays 16.
        d.text((bx + 28, by + 8), card["kicker"], font=sans_b(10),
               fill=INK)
        y = by + 16 + GAP_IN
    px = bx + 6
    px += pill(d, px, y, card["pill"], card["pill_fill"])
    if card.get("date_pill"):
        px += 6
        pill(d, px, y, card["date_pill"], RED)
    y += 15 + GAP_IN
    lh = card["hl_size"] + 1
    for ln in wrap(d, card["headline"], serif_b(card["hl_size"]), tw):
        d.text((bx + 6, y), ln, font=serif_b(card["hl_size"]), fill=INK)
        y += lh
    if card.get("body"):
        y += GAP_IN
        for ln in wrap(d, card["body"], sans(14), tw):
            d.text((bx + 6, y), ln, font=sans(14), fill=INK)
            y += 15
    if card.get("source"):
        y += GAP_IN
        # 9 px (not 11): verbatim source lines measure 189-210 px at 11 px
        # vs a 182 px text column, so #04/#05 bled into the next card and
        # #05's "6" was painted over by #06's body. At 9 px the longest
        # (#05) is ~172 px and fits. Hero source stays 11 px (744 px col).
        d.text((bx + 6, y), card["source"], font=sans(9), fill=SLATE)
        y += 12
    return y


for i, card in enumerate(CARDS[1:6]):
    bottom = draw_card(card, COL_X[i], Y_ROW2, COL_W[i], TEXT_W[i], ILL[i])
    exp, _n = stack_height(card, TEXT_W[i], ill=True)
    print(f"ROW2 #{card['num']}: bottom={bottom} box={Y_ROW2 + ROW2_H} "
          f"hl_lines={_n} hl_size={card['hl_size']}")
    assert bottom <= Y_ROW2 + ROW2_H, f"row2 #{card['num']} overflow"
for i, card in enumerate(CARDS[6:11]):
    bottom = draw_card(card, COL_X[i], Y_ROW3, COL_W[i], TEXT_W[i], None)
    exp, _n = stack_height(card, TEXT_W[i], ill=False)
    print(f"ROW3 #{card['num']}: bottom={bottom} box={Y_ROW3 + ROW3_H} "
          f"hl_lines={_n} hl_size={card['hl_size']}")
    assert bottom <= Y_ROW3 + ROW3_H, f"row3 #{card['num']} overflow"

# Z10 bottom: index 12-27 (left) + map (right 250 px)
d.text((12, Y_BOT), "ALSO ON FRIDAY 27 NOVEMBER", font=sans_b(13), fill=RED)
_w = text_w(d, "ALSO ON FRIDAY 27 NOVEMBER", sans_b(13))
d.text((12 + _w, Y_BOT), " \u2014 16 MORE STORIES", font=sans_b(13),
       fill=INK)
for col_i, col_x in enumerate((12, 388)):
    for row_i in range(8):
        num, segs = INDEX[col_i * 8 + row_i]
        ry = Y_BOT + 16 + row_i * 15
        sx = col_x
        for txt, bold in segs:
            fnt = sans_b(12) if bold else sans(12)
            d.text((sx, ry), txt, font=fnt, fill=INK)
            sx += text_w(d, txt, fnt)
        tot_w = sx - col_x
        print(f"IDX {num}: width={tot_w:.0f} (limit 364)")
        assert tot_w <= 364, f"index {num} too wide {tot_w}"

# --- map (see MAP header for projection/scale/anchor) ---
MAP_X, MAP_Y, MAP_W, MAP_H = 762, Y_BOT, 250, 134
d.text((MAP_X, MAP_Y), "WHERE IT HAPPENED", font=sans_b(11), fill=INK)
# M7: the 08:33 KST tag for #20 rides in the map sub-caption.
d.text((MAP_X, MAP_Y + 12),
       "pins 01\u201311 \u2022 dots 12\u201327 \u2022 20 SEOUL 08:33 KST",
       font=sans(10), fill=INK)
map_x0, map_y0, map_w, map_h = MAP_X, MAP_Y + 24, 250, 96
for poly in CONTINENTS:
    pts = [(map_x0 + map_xy(lon, lat)[0], map_y0 + map_xy(lon, lat)[1])
           for lon, lat in poly]
    d.polygon(pts, fill=LAND, outline=LAND_LINE)


# RT-01 FIX (round 1): NO repulsion at all. The old repulsion (cap 14 px pin
# / 8 px dot) displaced pins up to 13.6 px = 20.6 deg: pin 02 (Brussels)
# drawn at 71.4 N, pin 01 over India, pin 10 over Bulgaria. At 0.66 px/deg
# the Europe cluster (Brussels/Geneva/Nottingham ~3 px apart true) CANNOT
# be separated by moving pins: any northward push puts Brussels in the North
# Sea (the coast is ~1.5 px north of true). So every marker is drawn
# EXACTLY at its true lon/lat (nudge 0.0 px, all pins and dots) and only the
# pin NUMBERS move: each number is a haloed callout (region colour, 9 px
# bold, 2 px white stroke) at a fixed per-pin offset, joined to its pin by
# a leader line that is CLEARLY visible (4 px white underlay + 2 px INK
# core). Same-colour overlaps (Brussels/Geneva, Gaza/Baghdad, NY/Ottawa)
# merge into one blob that still covers every true location; numbers +
# leaders disambiguate. Dots stay at true positions too (unlabeled except
# 14-16/27a/27b, which get a 1 px white stroke). Drawn positions are
# validated by inversion below (DRAWNCHECK): every drawn centre must invert
# to its true lon/lat (<=0.1 deg) and pass the land check AT THE DRAWN
# position — the check the old build never ran.
PIN_NUM_OFF = {"01": (4, -14), "02": (-12, -8), "04": (0, -16),
               "05": (12, 9), "06": (0, -14), "07": (8, 12),
               "08": (4, 14), "09": (-13, -2), "10": (0, 13),
               "11": (-14, -2)}
DOT_LABEL_OFF = {"14-16": (5, -4), "27a": (-14, 9), "27b": (8, -10)}  # RT2-01 (fix round 2): 27b (8,0)->(8,-10); (8,0) menutupi dot 25 Bologna (8/40 px biru tersisa); (+5,-4) lama menimpa pin 02 — jangan kembalikan


# True positions (drawn exactly here; no repulsion — see RT-01 note above).
markers = []
for mid, label, lon, lat, kind, reg, land_exp in MAP_MARKERS:
    px, py = map_xy(lon, lat)
    markers.append({"id": mid, "label": label, "lon": lon, "lat": lat,
                    "kind": kind, "color": REG[reg], "land_exp": land_exp,
                    "tx": map_x0 + px, "ty": map_y0 + py,
                    "x": map_x0 + px, "y": map_y0 + py})
for m in markers:
    on = on_land(m["lon"], m["lat"])
    status = "OK" if on == m["land_exp"] else "FAIL"
    print(f"LANDCHECK {m['id']}: on_land={on} expected={m['land_exp']} "
          f"{status} ({m['lon']}, {m['lat']})")
    assert status == "OK", f"land check failed for {m['id']}"
for m in markers:
    # DRAWN-position validation (RT-01): invert the DRAWN centre back to
    # lon/lat and land-check it there — not the true coordinate.
    dlon = (m["x"] - map_x0 - MAP_OFF_X) / MAP_SCALE + MAP_LON0
    dlat = MAP_LAT0 - (m["y"] - map_y0 - MAP_OFF_Y) / MAP_SCALE
    on = on_land(dlon, dlat)
    status = "OK" if on == m["land_exp"] else "FAIL"
    print(f"DRAWNCHECK {m['id']}: drawn=({dlon:.2f},{dlat:.2f}) "
          f"true=({m['lon']},{m['lat']}) d=0.0px on_land={on} "
          f"expected={m['land_exp']} {status}")
    assert status == "OK", f"drawn-position land check failed for {m['id']}"
    assert abs(dlon - m["lon"]) < 0.1 and abs(dlat - m["lat"]) < 0.1, \
        f"drawn position off true for {m['id']}"
print("MAPNUDGE max=0.0px (all markers drawn at true lon/lat)")
# Leader lines first (under pins/dots): white halo + INK core, clearly
# visible over land and sea. Pin numbers last, haloed, so the line end is
# covered by the number's white stroke, never crossing the glyphs.
for m in markers:
    if m["kind"] == "pin":
        nx = m["x"] + PIN_NUM_OFF[m["id"]][0]
        ny = m["y"] + PIN_NUM_OFF[m["id"]][1]
        d.line([(m["x"], m["y"]), (nx, ny)], fill=WHITE, width=4)
        d.line([(m["x"], m["y"]), (nx, ny)], fill=INK, width=2)
for m in markers:
    if m["kind"] == "pin":
        # 11 px diameter (was 14): smaller pin, still covers its true spot.
        d.ellipse([m["x"] - 5.5, m["y"] - 5.5, m["x"] + 5.5, m["y"] + 5.5],
                  fill=m["color"], outline=WHITE, width=1)
    else:
        d.ellipse([m["x"] - 3.5, m["y"] - 3.5, m["x"] + 3.5, m["y"] + 3.5],
                  fill=m["color"], outline=WHITE, width=1)
        if m["id"] in DOT_LABEL_OFF:
            dx, dy = DOT_LABEL_OFF[m["id"]]
            d.text((m["x"] + dx, m["y"] + dy), m["label"], font=sans_b(8),
                   fill=INK, stroke_width=1, stroke_fill=WHITE)
for m in markers:
    if m["kind"] == "pin":
        nx = m["x"] + PIN_NUM_OFF[m["id"]][0]
        ny = m["y"] + PIN_NUM_OFF[m["id"]][1]
        d.text((nx, ny), m["label"], font=sans_b(9), fill=m["color"],
               anchor="mm", stroke_width=2, stroke_fill=WHITE)
d.text((MAP_X, MAP_Y + 122), "03 CLOUD ONE \u2014 NO SINGLE SITE",
       font=sans_b(10), fill=RED)

# Z11 DATE CHECK (verbatim)
d.rectangle([12, Y_DC, 1012, Y_DC + H_DC], outline=RED, width=2)
d.text((30, Y_DC + 5), DATECHECK_HEAD, font=sans_b(14), fill=RED)
_hx = 30 + text_w(d, DATECHECK_HEAD, sans_b(14)) + 8
check(d, _hx, Y_DC + 6, s=12, color=RED, w=3)
d.text((_hx + 18, Y_DC + 6), DATECHECK_SUB, font=sans_b(11), fill=RED)
dc_lines = wrap(d, DATECHECK_BODY, sans(13), 960)
print("DATE CHECK lines:", len(dc_lines), dc_lines)
assert len(dc_lines) == 2
for i, ln in enumerate(dc_lines):
    d.text((30, Y_DC + 24 + i * 13), ln, font=sans(13), fill=INK)

# Z12 footer (verbatim, 2 lines; region-recount line dropped as duplicate
# of the region chips — spec section 5)
d.text((512, Y_FOOT), FOOTER_SRC, font=sans_b(11), fill=INK, anchor="ma")
d.text((512, Y_FOOT + 12), FOOTER_DATE, font=sans_b(12), fill=INK,
       anchor="ma")

# ---------------------------------------------------------------- save + QA
print(f"ZONES topbar={H_TOPBAR} mast={H_MAST} deck={H_DECK} chips={H_CHIPS} "
      f"utc={H_UTC} hero={H_HERO} keyfig={H_KEYF} row2={ROW2_H} "
      f"row3={ROW3_H} bottom={H_BOT} datecheck={H_DC} footer={H_FOOT}")
print(f"TOTAL_END y={TOTAL_END} (frame bottom 1012, slack {1012 - TOTAL_END})")
print(f"HL_LINES {HL_LINES}")
print(f"COUNTS stories=27 regions=5+5+6+4+2+4+1=27 fields=14 "
      f"scenes=5 pins={sum(1 for m in markers if m['kind'] == 'pin')} "
      f"dots={sum(1 for m in markers if m['kind'] == 'dot')} "
      f"ticks={len(TICKS)} figures={len(FIGURES)}")
img.save(OUT, format="PNG")
raw = open(OUT, "rb").read()
print("SIZE", len(raw), "bytes; DIM", img.size)
print("SHA256", hashlib.sha256(raw).hexdigest())
thumb = img.resize((300, 300), Image.LANCZOS)
thumb.save(THUMB)
print("THUMB saved", THUMB)
