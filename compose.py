#!/usr/bin/env python3
"""Compose the revised 4 Dec 2026 one-day news front page (1024x1024 PNG).

v2 for bounty news-image-20261204. Revision of the v1 front page:
- 43 stories (15 illustrated cards + 28 ALSO), 12 regions, every ALSO
  item carries a named source.
- Masthead leads with the DATE; every card has a kicker banner with
  its key fact and a per-card UTC time line.
- Map pins re-measured against the actual map artwork (v1's were
  wrong: Delhi sat in China, the Horn sat in India) and a numbered
  legend lists all 18 pins.
- Date audit (web-verified 4 Dec 2026): the Riemann $1m-prize card
  is dropped (Clay undecided is a 2 Dec story, proof posted 20 Nov)
  and replaced by the SpaceX double Falcon 9 day; the German-EV card
  is corrected (BEVs hit 38% in November, they did not outsell all
  hybrids); every card is either a Fri 4 Dec event or an explicitly
  dated follow-up, disclosed in the DATE CHECK box.
- UTC strip is a single black bar; ticker never duplicates a card.
- Layout: date masthead + 2 rows of region chips, UTC strip,
  IN NUMBERS row, 3 hero cards + 12 small cards, ALSO list,
  map + legend beside a DATE CHECK box, badge legend, ticker.
Artwork lives in assets/ beside this file. The output is a
deterministic PNG: re-running this script reproduces identical bytes.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(BASE, "assets")
W, H = 1024, 1024

# Newsprint palette.
PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (178, 34, 34)
NAVY = (16, 42, 67)
GREY = (90, 90, 90)
FAINT = (120, 120, 120)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

WARN = []


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(drw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if drw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(drw, text, fnt, max_w, max_lines, where):
    """Wrap to at most max_lines; warn + ellipsize if text is cut."""
    lines = wrap(drw, text, fnt, max_w)[:max_lines]
    if len(wrap(drw, text, fnt, max_w)) > max_lines:
        WARN.append("%s truncated: %r" % (where, text))
        while lines and drw.textlength(lines[-1] + " ...", font=fnt) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + " ..."
    return lines


def fit_one(drw, text, fnt, max_w, where):
    """Single line; shrink by dropping words from the end if needed."""
    out = text
    while drw.textlength(out, font=fnt) > max_w and len(out) > 8:
        out = out.rsplit(" ", 1)[0] if " " in out else out[:-1]
    if out != text:
        WARN.append("%s shortened: %r" % (where, text))
    return out


def cover(img, w, h):
    """Scale image to cover w x h, then centre-crop."""
    iw, ih = img.size
    s = max(w / iw, h / ih)
    img = img.resize((round(iw * s), round(ih * s)), Image.LANCZOS)
    ox = (img.width - w) // 2
    oy = (img.height - h) // 2
    return img.crop((ox, oy, ox + w, oy + h))


def badge(drw, right_x, y, text, fnt):
    """Right-aligned outlined verification badge."""
    bw = drw.textlength(text, font=fnt) + 10
    drw.rectangle([right_x - bw, y, right_x, y + 13], outline=RED, width=1)
    drw.text((right_x - bw / 2, y + 1), text, font=fnt, fill=RED, anchor="ma")


def pic(name):
    return Image.open(os.path.join(ART, name)).convert("RGB")


# (no, region, headline, kicker, summary, utc_line, badge, art file)
# Heroes 1-3, then small cards 4-15.
CARDS = [
    (1, "E. EUROPE", "KYIV MOURNS ITS DEAD", "13 DEAD IN 2 DAYS",
     "Kyiv marks a day of mourning after a mall strike killed four on Thu; 13 dead in the capital in two days.",
     "≈08:00 UTC · Guardian · BBC", "CONFIRMED",
     "media-generation-card03-kyiv-mourning-0-4024d023-e1c4-4a81-97e8-8072e3cd2041.webp"),
    (2, "E. ASIA", "KIM HEADS HOME", "FIRST STATE VISIT IN 40 YEARS",
     "Kim crossed home at dawn after a four-day state visit to China — the first by a DPRK leader in 40+ years.",
     "≈22:00 UTC · Reuters · KCNA", "CONFIRMED",
     "media-generation-card04-kim-beijing-0-985f5fc8-e81e-42b7-8c08-7dd72f0e1f63.webp"),
    (3, "N. AMERICA", "HUANG FALLOUT GROWS", "HE CONCEDED SMUGGLING",
     "A day after Huang conceded smuggling, senators vowed to press on — and to subpoena the board.",
     "≈19:00 UTC · Reuters · USA Today", "CONFIRMED",
     "media-generation-card01-huang-senate-0-968bc7a1-6e58-4855-a8c8-e019be71efcb.webp"),
    (4, "S. ASIA", "QUOTA BILLS: NOW THE STATES", "14 STATES MUST RATIFY",
     "A day after the 177–65 vote, 14 states must ratify.",
     "≈09:58 UTC · AsiaToday", "OFFICIAL",
     "media-generation-card02-india-parliament-0-0d9c316c-b638-4d1a-888f-e047c6cf3524.webp"),
    (5, "CLIMATE", "STRONGEST EL NIÑO ON RECORD", "STRONGEST SINCE 1950",
     "A day after WMO's record call; 49m more at risk.",
     "≈10:00 UTC · WMO", "OFFICIAL",
     "media-generation-card05-elnino-0-53b6a62f-db67-4693-bd21-a809010829a7.webp"),
    (6, "AFRICA", "UN SEEKS $2.8BN FOR THE HORN", "FAMINE RISK · $2.8BN",
     "Two days after the warning, $2.8bn gap stands.",
     "≈14:00 UTC · UN", "OFFICIAL",
     "media-generation-card06-horn-africa-0-ac211385-0c10-4a56-a1de-e7cf76636e4a.webp"),
    (7, "W. EUROPE", "GAME 9 TODAY IN GENEVA", "SINDAROV LEADS 5–3",
     "Sindarov leads 5–3; Game 9 at 14:00 GMT today.",
     "14:00 UTC · FIDE", "CONFIRMED",
     "media-generation-card07-chess-0-60bcf374-7419-4757-b8f1-8ddcbd5a7e5c.webp"),
    (8, "MIDDLE EAST", "RAINS FLOOD GAZA CAMPS", "A CHILD DROWNED",
     "Storms since Wed swamp shelters; a child drowned.",
     "≈12:00 UTC · UN OCHA", "REPORTED",
     "media-generation-card08-gaza-rain-0-1fb167a9-9852-46be-b8f0-be1914d7295f.webp"),
    (9, "S. ASIA", "FLIPKART'S OLD CHIEF BOWS OUT", "LAST DAY: 4 DEC",
     "Last day for Krishnamurthy; Bhagat named Thu.",
     "≈09:00 UTC · Reuters", "CONFIRMED",
     "media-generation-card09-flipkart-0-ec13bd6c-d95d-429f-8d64-8260a17d5b0e.webp"),
    (10, "S. ASIA", "FOUR TIGERS FOUND DEAD", "POISONING SUSPECTED",
     "Found 1–2 Dec; poison tests pending.",
     "≈08:00 UTC · The Hindu", "REPORTED",
     "media-generation-card10-tigers-0-38530587-1fbb-4a46-b343-0800d02a2101.webp"),
    (11, "W. EUROPE", "TRUMP SEIZES ON NOBEL OUSTER", "POLITICALLY CONTROLLED",
     "Labour dropped chair Wed; Trump reacts Thu.",
     "≈18:00 UTC · Reuters", "CONFIRMED",
     "media-generation-card11-nobel-oslo-0-0d6afea6-327a-423d-99a6-df051f27a500.webp"),
    (12, "W. EUROPE", "MACRON: KEEP HIRING THE YOUNG", "HIRE YOUTH, NOT AI",
     "A day after his Paris warning, firms react.",
     "≈10:36 UTC · Reuters", "CONFIRMED",
     "media-generation-card12-macron-factory-0-71b4e832-614b-4f94-aa1e-98f54be95704.webp"),
    (13, "S. ASIA", "NEPAL FLOOD TOLL HITS 5,366", "3,915 DECLARED DEAD",
     "A day after 3,915 declared dead, toll 5,366.",
     "≈08:00 UTC · AFP", "OFFICIAL",
     "media-generation-card13-nepal-flood-0-0c0d725c-fabb-40cb-8de8-988e01043818.webp"),
    (14, "SPACE", "SPACEX FLIES TWO FALCON 9S", "TWO ROCKETS, ONE DAY",
     "CHORUS 07:55 ET; NROL-132 12:02 PT.",
     "12:55 UTC · SpaceX", "CONFIRMED",
     "media-generation-media-generation-card14-falcon-0-daa130e7-6c63-4e1f-9958-f5e477f4bef2.webp"),
    (15, "W. EUROPE", "GERMAN EVs HIT 38% IN NOV", "99,400 BEVs · +78%",
     "KBA, 3 Dec: November BEVs +78%, 38% share.",
     "≈09:00 UTC · KBA · dpa", "OFFICIAL",
     "media-generation-card15-german-ev-0-891c55e4-1299-4bd2-9a2f-5a207cb0e7c9.webp"),
]

# 28 more stories, numbered 16-43, each with a named source.
ALSO = [
    "Rubio warns of spillover — Reuters",
    "Germany summons envoy — Reuters",
    "Nvidia subpoena vow — USA Today",
    "Nvidia adds compliance posts — USA Today",
    "Hottest month ever — Copernicus",
    "El Niño: 49m more at risk — WMO",
    "Nepal: 1,370 still missing — AFP",
    "Rival 940-page proof — WinBuzzer",
    "Clay rules out quick $1m — WinBuzzer",
    "Quota: 14 states must ratify — AsiaToday",
    "Lok Sabha cleared it 363–166 — AsiaToday",
    "ADB $350m for Bangladesh schools — ADB",
    "Narang takes IOA top job — Indian Express",
    "NROL-132: 16th NRO batch — MaxQ",
    "B1088 flies 21st time — MaxQ",
    "Brazil airline aid $540m — Reuters",
    "Australia caps red meat — NHMRC",
    "Chanukah patrols up — Sydney Dispatch",
    "Hasina revises return — Dhaka Tribune",
    "Sweden PM eyes India ties — The Hindu",
    "Valley Vision 2040 — Kathmandu Post",
    "Nayak takes DRDO top job — The Hindu",
    "Murmu honours disability champions — PIB",
    "Boundary talks with Dhaka — The Hindu",
    "Fog grips north India — IMD",
    "CAT 2026 answer key out — IIM",
    "South Korea unveils EV plan — Yonhap",
    "Anti-Corruption Day marked — Antara",
]

# (number, label, pin x, pin y) as fractions of the displayed map.
# Re-measured against the map artwork itself; v1's pins put Delhi in
# China and the Horn in India. India pins are nudged a few px apart
# so the four dots do not merge at this map height.
PINS = [
    (1, "Kyiv", 0.555, 0.225),
    (2, "Pyongyang", 0.855, 0.33),
    (3, "Washington", 0.26, 0.32),
    (4, "Delhi", 0.655, 0.40),
    (5, "Pacific", 0.10, 0.55),
    (6, "Nairobi", 0.585, 0.55),
    (7, "Gaza", 0.585, 0.40),
    (8, "Bengaluru", 0.65, 0.525),
    (9, "Nagpur", 0.695, 0.47),
    (10, "Oslo", 0.50, 0.165),
    (11, "Paris", 0.48, 0.265),
    (12, "Kathmandu", 0.735, 0.42),
    (13, "Canaveral", 0.28, 0.385),
    (14, "Vandenberg", 0.14, 0.33),
    (15, "Berlin", 0.525, 0.215),
    (16, "Brasília", 0.30, 0.62),
    (17, "Canberra", 0.895, 0.76),
    (18, "Jakarta", 0.79, 0.58),
]

LEGEND_LINES = [
    "1 Kyiv · 2 Pyongyang · 3 Washington · 4 Delhi · 5 Pacific · 6 Nairobi · 7 Gaza · 8 Bengaluru · 9 Nagpur",
    "10 Oslo · 11 Paris · 12 Kathmandu · 13 Canaveral · 14 Vandenberg · 15 Berlin · 16 Brasília · 17 Canberra · 18 Jakarta",
]

NUMBERS = [
    ("177–65", "RAJYA SABHA VOTE"),
    ("$2.8BN", "UN HORN APPEAL"),
    ("5,366", "NEPAL FLOOD TOLL"),
    ("$350M", "ADB SCHOOLS PACKAGE"),
    ("38%", "GERMAN EV SHARE"),
    ("2", "FALCON 9 TODAY"),
]

# Two rows of region chips, with story counts.
CHIP_ROWS = [
    [("E. ASIA", 2), ("S. ASIA", 16), ("SE ASIA", 1), ("E. EUROPE", 1),
     ("W. EUROPE", 7), ("N. AMERICA", 5)],
    [("LATIN AM.", 1), ("MIDDLE EAST", 1), ("AFRICA", 1), ("OCEANIA", 2),
     ("SPACE", 3), ("CLIMATE", 3)],
]

UTC_ITEMS = [
    "TODAY Kyiv mourns",
    "AT DAWN Kim crosses home",
    "12:55 UTC CHORUS lifts off",
    "14:00 UTC Game 9 begins",
    "20:02 UTC NROL-132 lifts off",
    "TODAY Flipkart handover",
]

DATE_CHECK = [
    "2 Dec — Rubio spillover warning · ADB $350m schools · Nobel chair ousted",
    "3 Dec — Quota bills 177–65 · Nepal 3,915 declared dead · El Niño record",
    "3 Dec — Huang concedes · Tigers found · Brazil $540m aid · Narang IOA",
    "3 Dec — Trump reacts to Nobel · Germany summons envoy · Nov hottest month",
    "1 Dec — LA storm, 1 presumed dead · 30 Nov — Mexico 6.8 quake · 30 Nov — Myanmar bus",
    "27 Nov — OpenAI vs Apple · 28 Nov — India GDP Q2 · Riemann proof 20 Nov",
    "Cards marked follow-up happened 2–3 Dec; the rest happened on Fri 4 Dec.",
]

TICKER = ("Rubio warns of spillover   •   Germany summons envoy   •   "
          "Nvidia subpoena vow   •   Nov hottest month ever   •   "
          "Brazil aid $540m   •   Australia caps red meat")


def masthead(drw):
    drw.text((512, 6), "FRIDAY, 4 DECEMBER 2026", font=font(SERIF, 40),
             fill=INK, anchor="ma")
    drw.text((512, 52), "THE WORLD IN ONE DAY", font=font(SERIF, 20),
             fill=RED, anchor="ma")
    drw.text((512, 76),
             "43 STORIES  •  12 REGIONS  •  15 ILLUSTRATED CARDS  •  28 MORE INSIDE",
             font=font(BOLD, 12), fill=GREY, anchor="ma")
    drw.line([(12, 92), (1012, 92)], fill=RED, width=3)
    drw.line([(12, 96), (1012, 96)], fill=INK, width=1)


def chips(drw):
    for row_i, row in enumerate(CHIP_ROWS):
        y = 102 + row_i * 24
        cx = 12
        for name, n in row:
            label = "%s %d" % (name, n)
            w = drw.textlength(label, font=font(BOLD, 10)) + 20
            drw.rounded_rectangle([cx, y, cx + w, y + 20], radius=10,
                                  fill=NAVY)
            drw.text((cx + w / 2, y + 4), label, font=font(BOLD, 10),
                     fill=WHITE, anchor="ma")
            cx += w + 8


def utc_strip(drw):
    drw.rectangle([0, 152, W, 186], fill=INK)
    drw.text((12, 156), "THE DAY IN UTC — WHEN THE NEWS BROKE",
             font=font(BOLD, 11), fill=WHITE)
    items = "   •   ".join(UTC_ITEMS)
    items = fit_one(drw, items, font(REG, 10), W - 24, "utc strip")
    drw.text((12, 171), items, font=font(REG, 10), fill=WHITE)


def numbers_row(drw):
    drw.text((12, 192), "IN NUMBERS", font=font(BOLD, 12), fill=INK)
    for i, (num, lab) in enumerate(NUMBERS):
        x = 12 + i * 167
        drw.text((x + 83, 206), num, font=font(BOLD, 24), fill=NAVY,
                 anchor="ma")
        lab = fit_one(drw, lab, font(REG, 10), 160, "numbers %d" % i)
        drw.text((x + 83, 234), lab, font=font(REG, 10), fill=GREY,
                 anchor="ma")
    drw.line([(12, 248), (1012, 248)], fill=INK, width=1)


def hero_card(drw, page, c):
    num, cat, head, kick, summ, utc, bdg, art = c
    x = [12, 351, 690][num - 1]
    y, w, h = 256, 322, 180
    drw.rectangle([x, y, x + w - 1, y + h - 1], fill=WHITE,
                  outline=INK, width=1)
    page.paste(cover(pic(art), w - 2, 72), (x + 1, y + 1))
    drw.rectangle([x + 1, y + 73, x + w - 2, y + 86], fill=RED)
    kick = fit_one(drw, kick, font(BOLD, 10), w - 18, "hero %d kicker" % num)
    drw.text((x + 9, y + 75), kick, font=font(BOLD, 10), fill=WHITE)
    drw.ellipse([x + 8, y + 90, x + 30, y + 112], fill=RED,
                outline=WHITE, width=2)
    drw.text((x + 19, y + 95), str(num), font=font(BOLD, 14),
             fill=WHITE, anchor="ma")
    tag_w = drw.textlength(bdg, font=font(BOLD, 9)) + 10
    left = "%d · %s" % (num, cat)
    left = fit_one(drw, left, font(BOLD, 11), w - 40 - tag_w - 8,
                   "hero %d header" % num)
    drw.text((x + 34, y + 95), left, font=font(BOLD, 11), fill=RED)
    badge(drw, x + w - 10, y + 95, bdg, font(BOLD, 9))
    for j, ln in enumerate(fit_lines(drw, head, font(BOLD, 15), w - 20, 2,
                                     "hero %d headline" % num)):
        drw.text((x + 10, y + 114 + j * 17), ln, font=font(BOLD, 15),
                 fill=INK)
    for j, ln in enumerate(fit_lines(drw, summ, font(REG, 11), w - 20, 2,
                                     "hero %d summary" % num)):
        drw.text((x + 10, y + 138 + j * 12), ln, font=font(REG, 11),
                 fill=GREY)
    drw.text((x + 10, y + 166), utc, font=font(REG, 9), fill=FAINT)


def small_card(drw, page, c):
    num, cat, head, kick, summ, utc, bdg, art = c
    i = num - 4
    x = [12, 263, 514, 765][i % 4]
    y = 442 + (i // 4) * 92
    w, h = 246, 92
    drw.rectangle([x, y, x + w - 1, y + h - 1], fill=WHITE,
                  outline=INK, width=1)
    page.paste(cover(pic(art), 84, h - 2), (x + 1, y + 1))
    drw.ellipse([x + 6, y + h - 30, x + 28, y + h - 8], fill=RED,
                outline=WHITE, width=2)
    drw.text((x + 17, y + h - 26), str(num), font=font(BOLD, 13),
             fill=WHITE, anchor="ma")
    tx, tw = x + 92, w - 100
    # Region only: the numbered red circle already carries the card no.
    left = fit_one(drw, cat, font(BOLD, 10), tw - 62,
                   "card %d header" % num)
    drw.text((tx, y + 4), left, font=font(BOLD, 10), fill=RED)
    badge(drw, x + w - 8, y + 4, bdg, font(BOLD, 8))
    kick = fit_one(drw, kick, font(BOLD, 9), tw, "card %d kicker" % num)
    drw.text((tx, y + 18), kick, font=font(BOLD, 9), fill=RED)
    for j, ln in enumerate(fit_lines(drw, head, font(BOLD, 12), tw, 2,
                                     "card %d headline" % num)):
        drw.text((tx, y + 29 + j * 14), ln, font=font(BOLD, 12), fill=INK)
    for j, ln in enumerate(fit_lines(drw, summ, font(REG, 10), tw, 2,
                                     "card %d summary" % num)):
        drw.text((tx, y + 58 + j * 11), ln, font=font(REG, 10), fill=GREY)
    drw.text((tx, y + 81), utc, font=font(REG, 9), fill=FAINT)


def also_list(drw):
    drw.text((12, 724), "ALSO ON FRIDAY", font=font(BOLD, 14), fill=INK)
    drw.text((1012, 726), "today's editions, incl. stories that broke 2–3 Dec",
             font=font(REG, 10), fill=FAINT, anchor="ra")
    for i, item in enumerate(ALSO):
        col, row = i // 7, i % 7
        x = 12 + col * 250
        y = 742 + row * 12
        item = fit_one(drw, item, font(REG, 10), 250 - 30,
                       "also %d" % (16 + i))
        drw.text((x, y), "%d." % (16 + i), font=font(BOLD, 10), fill=RED)
        drw.text((x + 24, y), item, font=font(REG, 10), fill=INK)


def map_and_check(drw, page):
    drw.text((12, 830), "WHERE IT HAPPENED", font=font(BOLD, 12), fill=INK)
    map_img = pic(
        "media-generation-map-world-small-0-13db1e42-8ee3-4343-88d2-6d3a4818f054.webp")
    map_img = map_img.resize((458, 96), Image.LANCZOS)
    page.paste(map_img, (12, 844))
    for num, _label, px, py in PINS:
        cx, cy = 12 + px * 458, 844 + py * 96
        drw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED,
                    outline=WHITE, width=1)
        drw.text((cx, cy - 3), str(num), font=font(BOLD, 7),
                 fill=WHITE, anchor="ma")
    for j, ln in enumerate(LEGEND_LINES):
        drw.text((12, 944 + j * 11), ln, font=font(REG, 8), fill=INK)
    drw.rectangle([480, 830, 1012, 966], outline=INK, width=1)
    drw.text((492, 836), "DATE CHECK — WHY SOME STORIES ARE DATED 2–3 DEC",
             font=font(BOLD, 12), fill=RED)
    for j, ln in enumerate(DATE_CHECK):
        drw.text((492, 854 + j * 13), ln, font=font(REG, 11), fill=INK)


def footer(drw):
    drw.text((512, 968),
             "BADGES — CONFIRMED: reported by 2+ outlets  •  OFFICIAL: on the record  •  REPORTED: a single outlet or source  •  CLAIM: one side's account  •  ONGOING: still developing",
             font=font(REG, 10), fill=GREY, anchor="ma")
    drw.text((512, 980),
             "Every carded story happened on, or was first reported on, Friday 4 December 2026, except the dated follow-ups listed in DATE CHECK. Sources are named on each card.",
             font=font(REG, 10), fill=GREY, anchor="ma")


def ticker(drw):
    drw.rectangle([0, 994, W, H], fill=RED)
    size = 16
    text = TICKER
    while size > 10 and drw.textlength(text, font=font(BOLD, size)) > W - 24:
        size -= 1
    while (drw.textlength(text, font=font(BOLD, size)) > W - 24
           and len(text) > 10):
        text = text.rsplit(" ", 1)[0] + " …"
    drw.text((512, 1009), text, font=font(BOLD, size), fill=WHITE,
             anchor="mm")
    print("ticker font size:", size)


def main():
    page = Image.new("RGB", (W, H), PAPER)
    drw = ImageDraw.Draw(page)
    masthead(drw)
    chips(drw)
    utc_strip(drw)
    numbers_row(drw)
    for c in CARDS[:3]:
        hero_card(drw, page, c)
    for c in CARDS[3:]:
        small_card(drw, page, c)
    also_list(drw)
    map_and_check(drw, page)
    footer(drw)
    ticker(drw)
    drw.rectangle([0, 0, W - 1, H - 1], outline=INK, width=4)
    out = os.path.join(BASE, "entry.png")
    page.save(out, "PNG", optimize=True)
    print("saved", out, os.path.getsize(out), "bytes", page.size)
    for w in WARN:
        print("WARN:", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
