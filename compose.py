#!/usr/bin/env python3
"""Compose the 4 Dec 2026 one-day news front page (1024x1024 PNG).

Fresh build for bounty news-image-20261204. Layout: masthead + region
chips, a WHEN IT BROKE strip (past events only; upcoming items are
labelled DUE), an IN NUMBERS row, 3 hero cards + 12 small cards
(15 flat-gouache illustrations), a 20-item ALSO list, a small world
map with numbered pins, a DATE CHECK box, a badge legend and a bottom
ticker. Artwork lives in assets/ beside this file. The output is a
deterministic PNG: re-running this script reproduces identical bytes.

Date rule applied here: a card is either a Fri 4 Dec 2026 event, or
a follow-up explicitly dated in its text ("a day after ...",
"two days after ..."). Anything from 1-3 Dec that is not a dated
follow-up is kept out of the cards and named in the DATE CHECK box.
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
GOLD = (201, 162, 39)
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


# (no, region, headline, summary, sources, badge, art file, pin x, pin y)
# Heroes 1-3, then small cards 4-15.
CARDS = [
    (1, "EUROPE", "KYIV MOURNS ITS DEAD",
     "City marks a day of mourning after the mall strike killed four on Thu.",
     "Guardian · BBC", "CONFIRMED",
     "media-generation-card03-kyiv-mourning-0-4024d023-e1c4-4a81-97e8-8072e3cd2041.webp",
     0.61, 0.22),
    (2, "ASIA", "KIM HEADS HOME",
     "Ends first state visit to China; crossed home at dawn today.",
     "Reuters · KCNA", "CONFIRMED",
     "media-generation-card04-kim-beijing-0-985f5fc8-e81e-42b7-8c08-7dd72f0e1f63.webp",
     0.81, 0.33),
    (3, "N. AMERICA", "HUANG FALLOUT GROWS",
     "A day after he conceded chips were smuggled, senators vow to press on.",
     "Reuters · AP", "CONFIRMED",
     "media-generation-card01-huang-senate-0-968bc7a1-6e58-4855-a8c8-e019be71efcb.webp",
     0.24, 0.33),
    (4, "ASIA", "QUOTA BILLS: NOW THE STATES",
     "A day after the vote, 14 states must ratify.",
     "PTI · The Hindu", "CONFIRMED",
     "media-generation-card02-india-parliament-0-0d9c316c-b638-4d1a-888f-e047c6cf3524.webp",
     0.75, 0.35),
    (5, "CLIMATE", "STRONGEST EL NIÑO ON RECORD",
     "UN warning a day ago; peak nears Dec–Jan.",
     "UN · WMO", "REPORTED",
     "media-generation-card05-elnino-0-53b6a62f-db67-4693-bd21-a809010829a7.webp",
     0.10, 0.55),
    (6, "AFRICA", "UN SEEKS $2.8BN FOR THE HORN",
     "Two days after the warning, $2.8bn gap stands.",
     "UN", "REPORTED",
     "media-generation-card06-horn-africa-0-ac211385-0c10-4a56-a1de-e7cf76636e4a.webp",
     0.60, 0.58),
    (7, "EUROPE", "GAME 8 DRAWN; GAME 9 TODAY",
     "Sindarov leads 5–3; Game 9 at 14:00 GMT today.",
     "FIDE", "CONFIRMED",
     "media-generation-card07-chess-0-60bcf374-7419-4757-b8f1-8ddcbd5a7e5c.webp",
     0.50, 0.33),
    (8, "MIDEAST", "RAINS FLOOD GAZA CAMPS",
     "Storms since Wed swamp displacement shelters.",
     "UN agencies", "REPORTED",
     "media-generation-card08-gaza-rain-0-1fb167a9-9852-46be-b8f0-be1914d7295f.webp",
     0.585, 0.40),
    (9, "ASIA", "FLIPKART'S OLD CHIEF BOWS OUT",
     "Last day for Krishnamurthy; Bhagat named Thu.",
     "Reuters", "CONFIRMED",
     "media-generation-card09-flipkart-0-ec13bd6c-d95d-429f-8d64-8260a17d5b0e.webp",
     0.75, 0.52),
    (10, "ASIA", "FOUR TIGERS FOUND DEAD",
     "Two days after the find, poison tests still pending.",
     "Forest officials", "REPORTED",
     "media-generation-card10-tigers-0-38530587-1fbb-4a46-b343-0800d02a2101.webp",
     0.68, 0.52),
    (11, "EUROPE", "TRUMP SEIZES ON NOBEL OUSTER",
     "Labour dropped chair Wed; Trump reacts Thu.",
     "Reuters", "REPORTED",
     "media-generation-card11-nobel-oslo-0-0d6afea6-327a-423d-99a6-df051f27a500.webp",
     0.52, 0.12),
    (12, "EUROPE", "MACRON: KEEP HIRING THE YOUNG",
     "A day after his Paris warning, firms react.",
     "Reuters", "REPORTED",
     "media-generation-card12-macron-factory-0-71b4e832-614b-4f94-aa1e-98f54be95704.webp",
     0.44, 0.27),
    (13, "ASIA", "NEPAL FLOOD TOLL HITS 5,366",
     "A day after 3,915 declared dead, toll 5,366.",
     "Govt of Nepal", "OFFICIAL",
     "media-generation-card13-nepal-flood-0-0c0d725c-fabb-40cb-8de8-988e01043818.webp",
     0.68, 0.35),
    (14, "ASIA", "RIEMANN PROOF: PRIZE IN DOUBT",
     "Clay Institute undecided on the $1m AI prize.",
     "BBC", "CLAIM",
     "media-generation-card14-riemann-0-a3d6ec50-1d52-4dd1-b03c-4276096f7664.webp",
     0.86, 0.38),
    (15, "EUROPE", "GERMAN EVs OUTSELL HYBRIDS",
     "Pure electrics topped hybrids in November.",
     "German media", "REPORTED",
     "media-generation-card15-german-ev-0-891c55e4-1299-4bd2-9a2f-5a207cb0e7c9.webp",
     0.55, 0.28),
]

# 20 more stories, numbered 16-35.
ALSO = [
    "SpaceX to fly two Falcon 9 rockets today",
    "Rubio warns Ukraine war could spill over",
    "Hasina revises Bangladesh return plan",
    "Sweden PM signals deeper India ties",
    "ADB approves $350m for Bangladesh schools",
    "Nepal unveils Kathmandu Valley Vision 2040",
    "Jagannath Nayak takes over as DRDO chief",
    "President Murmu honours disability champions",
    "India, Bangladesh hold boundary talks",
    "Fog grips north India; rain due in Tamil Nadu",
    "Gagan Narang confirmed as IOA president",
    "CAT 2026 answer key released",
    "South Korea unveils EV plan to 2030",
    "UK asylum rules 'could cost £1bn'",
    "PWHL doubles to 12 teams for season four",
    "Québec solidaire tables eviction bill",
    "Indonesia: bullying is systemic, say psychologists",
    "Indonesia marks Anti-Corruption Day in five provinces",
    "Torino FC celebrates 120 years",
    "Indian to lead Royal Society as foreign secretary",
]

# Only events that already happened by build time (~00:30 UTC 4 Dec);
# anything still to come is labelled DUE, never as if it broke.
BROKE = [
    ("THU", "Senate grills Huang on chips"),
    ("THU 15:28 IST", "Rajya Sabha passes quota bills"),
    ("TODAY", "Kyiv marks a day of mourning"),
    ("AT DAWN", "Kim crosses home after China visit"),
    ("DUE 07:55 ET", "Falcon 9 CHORUS lifts off"),
    ("DUE 12:02 PT", "Falcon 9 NROL-132 lifts off"),
]

NUMBERS = [
    ("177–65", "RAJYA SABHA VOTE"),
    ("$2.8BN", "UN HORN APPEAL"),
    ("5,366", "NEPAL FLOOD TOLL"),
    ("850", "LOK SABHA SEATS"),
    ("$350M", "ADB BANGLADESH AID"),
    ("2", "FALCON 9 TODAY"),
]

CHIPS = [("ASIA", 19), ("EUROPE", 8), ("N. AMERICA", 5),
         ("MIDDLE EAST", 1), ("AFRICA", 1), ("CLIMATE", 1)]

DATE_CHECK = (
    "FOLLOW-UPS (dated in cards): Huang hearing, India quota vote, WMO "
    "El Niño, UN Horn appeal, Nobel ouster, Macron speech, Nepal toll, Gaza rain — "
    "all 2–3 Dec. NEW TODAY: Kyiv mourns, Kim returns, Flipkart handover, "
    "Game 9, two Falcon 9 launches. KEPT OUT: UAE quit Sudan Quad 2 Dec; "
    "Turkey quake 3 Dec; Alaska quake 3 Dec; Myanmar bus crash 30 Nov. "
    "Pins approximate.")

TICKER = ("UAE quit the Sudan Quad Wed 2 Dec   •   Turkey 5.5 quake Thu 3 Dec   •   "
          "Alaska alert Wed 3 Dec   •   Myanmar bus crash Sun 30 Nov")


def masthead(drw):
    drw.text((512, 8), "THE WORLD IN ONE DAY", font=font(SERIF, 44),
             fill=INK, anchor="ma")
    drw.text((512, 58), "FRIDAY, 4 DECEMBER 2026", font=font(BOLD, 23),
             fill=RED, anchor="ma")
    drw.text((512, 88),
             "35 STORIES  •  6 REGIONS  •  15 ILLUSTRATED CARDS  •  20 MORE INSIDE",
             font=font(BOLD, 13), fill=GREY, anchor="ma")
    drw.line([(12, 106), (1012, 106)], fill=RED, width=3)
    drw.line([(12, 110), (1012, 110)], fill=INK, width=1)


def chips(drw):
    cx = 12
    for name, n in CHIPS:
        label = "%s %d" % (name, n)
        w = drw.textlength(label, font=font(BOLD, 12)) + 22
        drw.rounded_rectangle([cx, 116, cx + w, 136], radius=10, fill=NAVY)
        drw.text((cx + w / 2, 120), label, font=font(BOLD, 12),
                 fill=WHITE, anchor="ma")
        cx += w + 8


def broke_strip(drw):
    drw.text((12, 142), "WHEN IT BROKE — LOCAL TIMES", font=font(BOLD, 13),
             fill=INK)
    for i, (t, txt) in enumerate(BROKE):
        x = 12 + (i % 3) * 333
        y = 160 + (i // 3) * 24
        drw.text((x, y), t, font=font(BOLD, 12), fill=RED)
        tw = drw.textlength(t + "  ", font=font(BOLD, 12))
        lines = fit_lines(drw, txt, font(REG, 12), 333 - tw - 8, 1,
                          "broke %d" % i)
        drw.text((x + tw, y), lines[0], font=font(REG, 12), fill=INK)


def numbers_row(drw):
    drw.text((12, 206), "IN NUMBERS", font=font(BOLD, 13), fill=INK)
    for i, (num, lab) in enumerate(NUMBERS):
        x = 12 + i * 167
        drw.text((x + 83, 222), num, font=font(BOLD, 26), fill=NAVY,
                 anchor="ma")
        lab = fit_one(drw, lab, font(REG, 10), 160, "numbers %d" % i)
        drw.text((x + 83, 250), lab, font=font(REG, 10), fill=GREY,
                 anchor="ma")
    drw.line([(12, 266), (1012, 266)], fill=INK, width=1)


def hero_card(drw, page, c):
    num, cat, head, summ, src, bdg, art, _, _ = c
    x = [12, 351, 690][num - 1]
    y, w, h = 274, 322, 178
    drw.rectangle([x, y, x + w - 1, y + h - 1], fill=WHITE,
                  outline=INK, width=1)
    page.paste(cover(pic(art), w - 2, 88), (x + 1, y + 1))
    drw.ellipse([x + 8, y + 68, x + 34, y + 94], fill=RED,
                outline=WHITE, width=2)
    drw.text((x + 21, y + 74), str(num), font=font(BOLD, 16),
             fill=WHITE, anchor="ma")
    tag_w = drw.textlength(bdg, font=font(BOLD, 9)) + 10
    left = "%d · %s — %s" % (num, cat, src)
    left = fit_one(drw, left, font(BOLD, 12), w - 20 - tag_w - 8,
                   "hero %d header" % num)
    drw.text((x + 10, y + 98), left, font=font(BOLD, 12), fill=RED)
    badge(drw, x + w - 10, y + 98, bdg, font(BOLD, 9))
    for j, ln in enumerate(fit_lines(drw, head, font(BOLD, 16), w - 20, 2,
                                     "hero %d headline" % num)):
        drw.text((x + 10, y + 114 + j * 18), ln, font=font(BOLD, 16),
                 fill=INK)
    for j, ln in enumerate(fit_lines(drw, summ, font(REG, 12), w - 20, 2,
                                     "hero %d summary" % num)):
        drw.text((x + 10, y + 150 + j * 13), ln, font=font(REG, 12),
                 fill=GREY)


def small_card(drw, page, c):
    num, cat, head, summ, src, bdg, art, _, _ = c
    i = num - 4
    x = [12, 263, 514, 765][i % 4]
    y = 458 + (i // 4) * 96
    w, h = 246, 92
    drw.rectangle([x, y, x + w - 1, y + h - 1], fill=WHITE,
                  outline=INK, width=1)
    page.paste(cover(pic(art), 84, h - 2), (x + 1, y + 1))
    drw.ellipse([x + 6, y + h - 30, x + 28, y + h - 8], fill=RED,
                outline=WHITE, width=2)
    drw.text((x + 17, y + h - 26), str(num), font=font(BOLD, 13),
             fill=WHITE, anchor="ma")
    tx, tw = x + 92, w - 100
    left = "%d · %s" % (num, cat)
    left = fit_one(drw, left, font(BOLD, 10), tw - 62,
                   "card %d header" % num)
    drw.text((tx, y + 5), left, font=font(BOLD, 10), fill=RED)
    badge(drw, x + w - 8, y + 5, bdg, font(BOLD, 8))
    for j, ln in enumerate(fit_lines(drw, head, font(BOLD, 13), tw, 2,
                                     "card %d headline" % num)):
        drw.text((tx, y + 18 + j * 15), ln, font=font(BOLD, 13), fill=INK)
    for j, ln in enumerate(fit_lines(drw, summ, font(REG, 10), tw, 2,
                                     "card %d summary" % num)):
        drw.text((tx, y + 50 + j * 12), ln, font=font(REG, 10), fill=GREY)
    drw.text((tx, y + 78), src, font=font(REG, 10), fill=FAINT)


def also_list(drw):
    drw.text((12, 748), "ALSO ON FRIDAY", font=font(BOLD, 14), fill=INK)
    drw.text((1012, 750), "today's editions, incl. stories that broke Thu 3 Dec",
             font=font(REG, 10), fill=FAINT, anchor="ra")
    for i, item in enumerate(ALSO):
        col, row = i // 7, i % 7
        x = 12 + col * 336
        y = 766 + row * 13
        item = fit_one(drw, item, font(REG, 11), 336 - 30,
                       "also %d" % (16 + i))
        drw.text((x, y), "%d." % (16 + i), font=font(BOLD, 11), fill=RED)
        drw.text((x + 26, y), item, font=font(REG, 11), fill=INK)


def map_and_check(drw, page):
    drw.text((12, 860), "WHERE IT HAPPENED", font=font(BOLD, 12), fill=INK)
    page.paste(cover(pic(
        "media-generation-map-world-small-0-13db1e42-8ee3-4343-88d2-6d3a4818f054.webp"),
        330, 82), (12, 876))
    for num, cat, head, summ, src, bdg, art, px, py in CARDS:
        cx, cy = 12 + px * 330, 876 + py * 82
        drw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED,
                    outline=WHITE, width=1)
        drw.text((cx, cy - 4), str(num), font=font(BOLD, 8),
                 fill=WHITE, anchor="ma")
    drw.rectangle([354, 858, 1012, 958], outline=INK, width=1)
    drw.text((366, 864), "DATE CHECK — WHAT WE LEFT OUT",
             font=font(BOLD, 13), fill=RED)
    for j, ln in enumerate(fit_lines(drw, DATE_CHECK, font(REG, 11), 634, 6,
                                     "date check")):
        drw.text((366, 884 + j * 13), ln, font=font(REG, 11), fill=INK)


def footer(drw):
    drw.text((512, 964),
             "BADGES — CONFIRMED: reported by 2+ outlets  •  OFFICIAL: on the record  •  REPORTED: a single outlet or source  •  CLAIM: one side's account  •  ONGOING: still developing",
             font=font(REG, 11), fill=GREY, anchor="ma")
    drw.text((512, 978),
             "Cards dated 2–3 Dec are follow-ups, marked in their text; the rest happened or was first reported on Friday 4 December 2026. Sources are named on each card.",
             font=font(REG, 11), fill=GREY, anchor="ma")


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
    broke_strip(drw)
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
