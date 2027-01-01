#!/usr/bin/env python3
"""Figures of the ASRP press archive (EN + RU, desktop + phone twin): the research hub's engine and theme, with the
press archive's own editorial layer.

Engine, ported from ASRP_Research_Hub (public):
  * tools/build_hub_figures.py: DejaVu advance widths, text_w, wrap, plural_ru, LayoutError and Canvas (the size
    floor, fit and in-canvas guards abort the build instead of clipping), header() / footer();
  * tools/build_visuals.py: the card (rx 18, bg gradient), legend chips and the navigation icons (_icon / icons);
  * the theme tools/theme/asrp-dark.json (a byte copy of the hub's; see tools/theme/README.md).
Press layer (tools/theme/press.json, read on top of the hub theme; it adds tokens and never changes the hub's):
  * concept "the fold": the archive drawn as a broadsheet front page. Masthead with a thick-and-thin violet rule, a
    bold title and a mono dateline; under it the fold line, with what other outlets wrote above the fold and what ASRP
    people wrote below it. Section figures open with the same rule, kicker, title and dateline;
  * one glyph per venue in every figure (glyph()): independent press = cyan clipping, ASRP's own channel = solid gold
    diamond (the hub's "ASRP's own imprint" glyph), ASRP author on a third-party platform = gold diamond in a grey
    host frame. Fill = link status (filled: the original opens; outline: not checked yet; crossed: not found).
    The three groups never share a glyph or a lane, so an ASRP publication cannot read as independent coverage.

Nothing here counts: every number comes from the `f` dict of tools/showcase/showcase_facts.py and the piece list of
tools/press_data.py, the same data the pages print. tools/showcase/build_pages.py calls build(f, pieces) and writes

    guide/figures/NAME.<lang>.svg                 desktop, 1000 units wide (13 units = 11 px in GitHub's 846 px column)
    guide/figures/phone/NAME-mobile.<lang>.svg    phone twin, 380 units wide (12 units = 11.3 px in a 358 px column)
    guide/icons/NAME.svg                          navigation icons of the README "Start here" table (alt="")

Text is drawn only with glyphs every listed font has (no arrows or check marks as characters: those are paths).
Stdlib only.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HUB_THEME = json.loads((ROOT / "tools" / "theme" / "asrp-dark.json").read_text(encoding="utf-8"))
PRESS = json.loads((ROOT / "tools" / "theme" / "press.json").read_text(encoding="utf-8"))
if PRESS.get("colors") or PRESS.get("fonts"):
    raise SystemExit("tools/theme/press.json adds no colour and no font: the press uses the hub palette (roles only)")
_HC = HUB_THEME["colors"]
if set(PRESS["roles"]) & set(_HC) or not set(PRESS["roles"].values()) <= set(_HC):
    raise SystemExit("tools/theme/press.json roles must be new names that point at hub colour tokens")
# Press roles (rule, kicker, title, asof, fold) resolve to hub colours: the same values the hub banner uses.
THEME = {**HUB_THEME, "colors": {**_HC, **{r: _HC[tok] for r, tok in PRESS["roles"].items()}}}
GEN = "tools/showcase/figures.py"

# ------------------------------------------------------------------ hub engine (build_hub_figures.py L47-164)
# DejaVu Sans advance widths (1/1000 em), regular and bold — the widest common fallback font,
# so a label that fits here also fits in Arial/Helvetica/Liberation. Measured once from DejaVuSans*.ttf.
_CH = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюяёЁ·—–→←↔…×✓○●◆▲■□◇△“”«»№'
_WR = [318, 401, 460, 838, 636, 950, 780, 275, 390, 390, 500, 838, 318, 361, 318, 337, 636, 636, 636, 636, 636, 636, 636, 636, 636, 636, 337, 337, 838, 838, 838, 531, 1000, 684, 686, 698, 770, 632, 575, 775, 752, 295, 295, 656, 557, 863, 748, 787, 603, 787, 695, 635, 611, 732, 684, 989, 685, 611, 685, 390, 337, 390, 838, 500, 500, 613, 635, 550, 635, 615, 352, 635, 634, 278, 278, 579, 278, 974, 634, 612, 635, 635, 411, 521, 392, 634, 592, 818, 592, 592, 525, 636, 337, 636, 838, 684, 686, 686, 610, 781, 632, 1077, 641, 748, 748, 710, 752, 863, 752, 787, 752, 603, 698, 611, 609, 861, 685, 776, 686, 1069, 1094, 833, 882, 686, 698, 1080, 695, 613, 617, 589, 525, 691, 615, 901, 532, 650, 650, 604, 639, 754, 654, 612, 654, 635, 550, 583, 592, 855, 592, 681, 591, 915, 942, 707, 790, 589, 549, 842, 602, 615, 632, 318, 1000, 500, 838, 838, 838, 1000, 838, 838, 873, 873, 769, 769, 945, 945, 769, 769, 518, 518, 612, 612, 1040]
_WB = [348, 456, 521, 838, 696, 1002, 872, 306, 457, 457, 523, 838, 380, 415, 380, 365, 696, 696, 696, 696, 696, 696, 696, 696, 696, 696, 400, 400, 838, 838, 838, 580, 1000, 774, 762, 734, 830, 683, 683, 821, 837, 372, 372, 775, 637, 995, 837, 850, 733, 850, 770, 720, 682, 812, 774, 1103, 771, 724, 725, 457, 365, 457, 838, 500, 500, 675, 716, 593, 716, 678, 435, 716, 712, 343, 343, 665, 343, 1042, 712, 687, 716, 716, 493, 595, 478, 712, 652, 924, 645, 652, 582, 712, 365, 712, 838, 774, 762, 762, 637, 891, 683, 1224, 710, 837, 837, 817, 831, 995, 837, 850, 837, 733, 734, 682, 771, 992, 771, 928, 808, 1235, 1326, 939, 1036, 762, 734, 1174, 770, 675, 698, 633, 522, 808, 678, 995, 581, 701, 701, 679, 732, 817, 691, 687, 691, 716, 593, 580, 652, 992, 645, 741, 687, 1062, 1105, 751, 904, 632, 593, 972, 642, 678, 683, 380, 1000, 500, 838, 838, 838, 1000, 838, 838, 873, 873, 769, 769, 945, 945, 769, 769, 657, 657, 646, 646, 1203]

_W_REG = dict(zip(_CH, _WR))
_W_BOLD = dict(zip(_CH, _WB))
_W_REG['\u00a0'], _W_BOLD['\u00a0'] = _W_REG[' '], _W_BOLD[' ']

DESKTOP_W, PHONE_W = 1000, 380
# GitHub README column: ~846 px at a 1440 desktop (13 units = 11 px). Phone twin 380 wide: 12 units = 12.3 px on a
# 390 px screen, the same density as the hub's other twins (14 units at 440; tests/test_mobile.py).
FLOOR = {DESKTOP_W: 13, PHONE_W: 12}


class LayoutError(SystemExit):
    pass


_CYR = re.compile("[\u0400-\u04FF]")


def text_w(s: str, size: float, bold: bool = False, mono: bool = False) -> float:
    if mono and _CYR.search(s):  # drawn in the sans (see Canvas.text): measure the wider of the two
        return max(len(s) * 0.602 * size * 1.02, text_w(s, size, bold))
    if mono:
        return len(s) * 0.602 * size * 1.02
    tab = _W_BOLD if bold else _W_REG
    return sum(tab.get(ch, 1000) for ch in s) * size / 1000 * 1.03  # 3 % safety margin


def wrap(s: str, size: float, maxw: float, bold: bool = False, mono: bool = False) -> list[str]:
    tw = text_w
    words, lines, cur = [], [], ""
    for w in s.split(" "):  # a word too long for the line may break only after its own hyphen
        if "-" in w[1:-1] and tw(w, size, bold, mono) > maxw and not mono:
            parts = w.split("-")
            words += [p + "-" for p in parts[:-1]] + [parts[-1]]
            words.append(None)  # marker: glue the hyphen pieces without a space
        else:
            words.append(w)
    words = _glue(words)
    for w in words:
        cand = (cur + w if cur.endswith("-") else f"{cur} {w}") if cur else w
        if tw(cand, size, bold, mono) <= maxw:
            cur = cand
            continue
        if cur:
            lines.append(cur)
        cur = w
        if not mono and tw(cur, size, bold) > maxw:
            raise LayoutError(f"word too long to wrap without breaking it ({maxw:.0f}px): {cur!r}")
        while tw(cur, size, bold, mono) > maxw:  # very long mono token (repo name): break by char
            k = len(cur)
            while k > 1 and tw(cur[:k], size, bold, mono) > maxw:
                k -= 1
            lines.append(cur[:k])
            cur = cur[k:]
    if cur:
        lines.append(cur)
    return lines


def _glue(words):
    """Hyphen pieces carry a trailing '-' and are joined without a space when they share a line."""
    return [w for w in words if w is not None]


def plural_ru(n: int, one: str, few: str, many: str) -> str:
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


class Canvas:
    def __init__(self, w: int, theme: dict = THEME):
        self.w, self.els, self.floor = w, [], FLOOR[w]
        self.C, self.F = theme["colors"], theme["fonts"]
        self.pad = 28 if w == DESKTOP_W else 20

    def add(self, s: str) -> None:
        self.els.append(s)

    def text(self, x, y, s, size, *, weight=400, fill=None, anchor="start", mono=False,
             maxw=None, spacing=0.0) -> float:
        if size < self.floor:
            raise LayoutError(f"font {size}px below floor {self.floor}px: {s!r}")
        w = text_w(s, size, weight >= 600, mono) + spacing * len(s)
        if maxw is not None and w > maxw + 0.01:
            raise LayoutError(f"TEXT DOES NOT FIT ({w:.0f} > {maxw:.0f}px): {s!r}")
        x0 = x if anchor == "start" else x - w / 2 if anchor == "middle" else x - w
        if x0 < 8 or x0 + w > self.w - 8:
            raise LayoutError(f"text leaves canvas ({x0:.0f}..{x0 + w:.0f} of {self.w}): {s!r}")
        # Common monospace fonts (Menlo, Consolas, Courier) lack Cyrillic and browsers then fall back to a serif:
        # a mono run with Cyrillic in it is drawn in the sans.
        fam = self.F["mono"] if mono and not _CYR.search(s) else self.F["sans"]
        sp = f' letter-spacing="{spacing}"' if spacing else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{escape(fam)}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill or self.C["text"]}" text-anchor="{anchor}"{sp}>'
                 f'{escape(s)}</text>')
        return w

    def para(self, x, y, s, size, maxw, lh, **kw) -> float:
        """Wrapped paragraph; y is the first baseline; returns the baseline after the last line."""
        for ln in wrap(s, size, maxw, kw.get("weight", 400) >= 600, kw.get("mono", False)):
            self.text(x, y, ln, size, maxw=maxw, **kw)
            y += lh
        return y

    def rule(self, y, x0=None, x1=None, heavy=False, col=None):
        """Newspaper rule: heavy = a 3-unit bar over a hairline (the masthead / section rule), else a hairline."""
        x0, x1, col = self.pad if x0 is None else x0, self.w - self.pad if x1 is None else x1, col or self.C["rule"]
        if heavy:
            self.add(f'<rect x="{x0:.1f}" y="{y:.1f}" width="{x1 - x0:.1f}" height="3" fill="{col}"/>')
            self.add(f'<rect x="{x0:.1f}" y="{y + 6:.1f}" width="{x1 - x0:.1f}" height="1" fill="{col}"/>')
            return y + 7
        self.add(f'<rect x="{x0:.1f}" y="{y:.1f}" width="{x1 - x0:.1f}" height="1" fill="{col}"/>')
        return y + 1

    def rect(self, x, y, w, h, fill, rx=6, stroke=None, dash=None, sw=1.0):
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{st}{da}/>')

    def svg(self, h: float, title: str, desc: str, lang: str) -> str:
        h = int(math.ceil(h))
        C = self.C
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {h}" width="{self.w}" '
                f'height="{h}" role="img" aria-labelledby="t d" xml:lang="{lang}"><title id="t">{escape(title)}</title>'
                f'<desc id="d">{escape(desc)}</desc><defs><linearGradient id="bgg" x1="0" y1="0" x2="1" '
                f'y2="1"><stop offset="0" stop-color="{C["bg"]}"/><stop offset="1" stop-color="{C["bg2"]}"/>'
                f'</linearGradient></defs>'
                f'<rect width="{self.w}" height="{h}" rx="18" fill="url(#bgg)"/>'
                f'<rect x="0.5" y="0.5" width="{self.w - 1}" height="{h - 1}" rx="18" fill="none" '
                f'stroke="{C["border"]}"/>')
        return head + "".join(self.els) + "</svg>\n"


# ------------------------------------------------------------------ vocabulary
VENUES = ("third-party", "asrp-channel", "asrp-author-platform")  # tools/press_data.py VENUES, in drawing order
T = {
    "en": {
        "kicker": "ASRP PRESS ARCHIVE",
        "asof": lambda f: f"As of {f['as_of']}: {f['pieces']} entries in the archive",
        "tp": "third-party", "ap": "ASRP publication", "tp_n": lambda n: f"{n} third-party pieces",
        "ap_n": lambda n: f"{n} ASRP publications",
        "venue": {"third-party": "Third-party entries", "asrp-channel": "ASRP's own channels",
                  "asrp-author-platform": "ASRP authors on third-party platforms", None: "ASRP publication, site unknown"},
        "venue_short": {"third-party": "third-party entries: a piece by another outlet", "asrp-channel": "ASRP's own channel",
                        "asrp-author-platform": "ASRP author on a third-party platform", None: "ASRP publication, site unknown"},
        "venue_note": {"third-party": "Written by other outlets about ASRP; kept as they wrote it.",
                       "asrp-channel": "ASRP's own sites and accounts.",
                       "asrp-author-platform": "Written by ASRP people on someone else's platform: not independent editorial coverage.",
                       None: "ASRP publication whose original link names no site."},
        "status_lead": "Link status:",
        "status": {"live": "filled: the original opens", "unverified": "outline: not checked yet",
                   "not-found": "crossed: original not found"},
        "src": "Data: press-mentions/*/meta.yaml", "src_k": "Data: knowledge/findings, sources.yaml, claims.yaml",
        "fp": "data fingerprint",
        "opens_note": "\u201cOriginal opens\u201d means the outlet's page loaded when checked; it does not mean the piece's statements were checked.",
        "same_name": "an encyclopedia article that names an organisation called “Advanced Scientific – Research Projects”; it is counted here as a third-party piece, but it is not confirmed that it means ASRP",
    },
    "ru": {
        "kicker": "АРХИВ ПРЕССЫ ASRP",
        "asof": lambda f: f"На {f['as_of']}: в архиве {f['pieces']} {plural_ru(f['pieces'], 'запись', 'записи', 'записей')}",
        "tp": "третьи лица", "ap": "публикация ASRP", "tp_n": lambda n: f"материалов третьих лиц: {n}",
        "ap_n": lambda n: f"публикаций ASRP: {n}",
        "venue": {"third-party": "Сторонние записи", "asrp-channel": "Собственные каналы ASRP",
                  "asrp-author-platform": "Авторы ASRP на сторонних платформах", None: "Публикация ASRP, сайт неизвестен"},
        "venue_short": {"third-party": "сторонние записи: материал другого издания", "asrp-channel": "собственный канал ASRP",
                        "asrp-author-platform": "автор ASRP на сторонней платформе", None: "публикация ASRP, сайт неизвестен"},
        "venue_note": {"third-party": "Написано другими изданиями об ASRP; хранится так, как они написали.",
                       "asrp-channel": "Собственные сайты и аккаунты ASRP.",
                       "asrp-author-platform": "Написано людьми ASRP на чужой площадке: не независимая редакционная публикация.",
                       None: "Публикация ASRP, в ссылке на оригинал которой нет сайта."},
        "status_lead": "Состояние ссылки:",
        "status": {"live": "залито: оригинал открывается", "unverified": "контур: ещё не проверено",
                   "not-found": "крест: оригинал не найден"},
        "src": "Данные: press-mentions/*/meta.yaml", "src_k": "Данные: knowledge/findings, sources.yaml, claims.yaml",
        "fp": "отпечаток данных",
        "opens_note": "«Оригинал открывается» значит, что страница издания загрузилась при проверке; это не проверка утверждений материала.",
        "same_name": "энциклопедическая статья, где названа организация «Advanced Scientific – Research Projects»; здесь она считается материалом третьего лица, но то, что это ASRP, не подтверждено",
    },
}
ATTR = ("third-party", "asrp-publication")


def fingerprint(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:10]


def header(cv: Canvas, lang: str, f: dict, title: str, sub: str) -> float:
    """Section head of the press layer: thick-and-thin violet rule, violet kicker, title, gold dateline (the archive's
    as-of), muted subtitle. Returns the next baseline."""
    pad, maxw, C = cv.pad, cv.w - 2 * cv.pad, cv.C
    desktop = cv.w == DESKTOP_W
    y = cv.rule(22, heavy=True)
    cv.text(pad, y + 22, T[lang]["kicker"], 13, weight=700, fill=C["kicker"], spacing=1.6, maxw=maxw)
    tsize = 28 if desktop else 22
    y = cv.para(pad, y + 22 + tsize + 12, title, tsize, maxw, tsize + 6, weight=700, fill=C["title"])
    a = 14 if desktop else 13
    y = cv.para(pad, y + 2, T[lang]["asof"](f), a, maxw, a + 6, weight=700, fill=C["asof"])
    return cv.para(pad, y, sub, 14 if desktop else 13, maxw, 20, fill=C["muted"]) + 4


def footer(cv: Canvas, lang: str, y: float, fp: str, src: str) -> float:
    pad = cv.pad
    s = f'{src} · {T[lang]["fp"]} {fp} · {GEN}'
    cv.rule(y, col=cv.C["border"])
    return cv.para(pad, y + 22, s, 13 if cv.w == DESKTOP_W else 12, cv.w - 2 * pad, 18, mono=True,
                   fill=cv.C["muted"]) + 4


def note(cv: Canvas, y: float, s: str, size=None) -> float:
    size = size or (13 if cv.w == DESKTOP_W else 12)
    return cv.para(cv.pad, y, s, size, cv.w - 2 * cv.pad, size + 6, fill=cv.C["muted"])


def _diamond(x, y, k, fill, extra=""):
    return f'<path d="M{x:.1f} {y - k:.1f}L{x + k:.1f} {y:.1f}L{x:.1f} {y + k:.1f}L{x - k:.1f} {y:.1f}Z" fill="{fill}"{extra}/>'


def _cross(C, x, y, d):
    return (f'<path d="M{x - d:.1f} {y - d:.1f}L{x + d:.1f} {y + d:.1f}M{x + d:.1f} {y - d:.1f}L{x - d:.1f} {y + d:.1f}" '
            f'stroke="{C["blocked"]}" stroke-width="1.8" stroke-linecap="round"/>')


def glyph(C: dict, venue: str | None, x: float, y: float, r: float = 5.0, status: str = "live", bg: str | None = None) -> str:
    """One piece centred at (x, y); shape and colour = venue, fill = link status.
    third-party: a cyan clipping (a slip of newsprint, two type lines cut out); asrp-channel: a solid gold diamond;
    asrp-author-platform: an gold diamond inside a grey host frame (ASRP text on someone else's platform);
    None (ASRP publication, site unknown): a dashed gold diamond. Outline = not checked yet; red cross = not found."""
    bg = bg or C["bg"]
    live = status == "live"
    if venue == "third-party":
        w, h = 1.6 * r, 2.1 * r
        x0, y0, col = x - w / 2, y - h / 2, C["accent"]
        lw = max(1.0, r * 0.24)
        body = (f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" rx="1" fill="{col}"/>' if live else
                f'<rect x="{x0 + .7:.1f}" y="{y0 + .7:.1f}" width="{w - 1.4:.1f}" height="{h - 1.4:.1f}" rx="1" fill="{bg}" '
                f'stroke="{col}" stroke-width="1.4"/>')
        if status != "not-found":
            ln = bg if live else col
            for fy in (.5, .74):
                body += (f'<path d="M{x0 + w * .22:.1f} {y0 + h * fy:.1f}H{x0 + w * .78:.1f}" stroke="{ln}" '
                         f'stroke-width="{lw:.1f}"/>')
        return body + (_cross(C, x, y, r * .62) if status == "not-found" else "")
    col = C["implemented"]
    if venue == "asrp-author-platform":
        s = 2.3 * r
        frame = (f'<rect x="{x - s / 2:.1f}" y="{y - s / 2:.1f}" width="{s:.1f}" height="{s:.1f}" rx="1.5" fill="{bg}" '
                 f'stroke="{C["muted"]}" stroke-width="1.3"/>')
        k = r * .82
        inner = _diamond(x, y, k, col) if live else _diamond(x, y, k - .5, bg, f' stroke="{col}" stroke-width="1.3"')
        return frame + inner + (_cross(C, x, y, r * .62) if status == "not-found" else "")
    k = r * 1.25
    if venue is None:
        return _diamond(x, y, k - .6, bg, f' stroke="{col}" stroke-width="1.4" stroke-dasharray="2 1.6"')
    out = _diamond(x, y, k, col) if live else _diamond(x, y, k - .6, bg, f' stroke="{col}" stroke-width="1.6"')
    return out + (_cross(C, x, y, r * .62) if status == "not-found" else "")


def mark(C: dict, attribution: str, x: float, y: float, r: float = 5.0, status: str = "live", bg: str | None = None) -> str:
    """Glyph by attribution only (no venue known): third-party = clipping, ASRP publication = solid gold diamond."""
    return glyph(C, "third-party" if attribution == "third-party" else "asrp-channel", x, y, r, status, bg)


def tick(C: dict, x: float, y: float, col: str) -> str:
    """A drawn check mark (fonts may lack the character), 11 units wide, baseline-aligned at (x, y)."""
    return (f'<path d="M{x:.1f} {y - 5:.1f}L{x + 4:.1f} {y - 1:.1f}L{x + 11:.1f} {y - 10:.1f}" fill="none" stroke="{col}" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')


def chip(cv: Canvas, x: float, y: float, label: str, col: str, glyph_: str | None = None, size: int = 14) -> float:
    """build_visuals.legend_chips(): a 30-unit pill, rx 15, stroke at .65 opacity, glyph inside. Returns its width."""
    wc = text_w(label, size, True) + (44 if glyph_ else 28)
    cv.add(f'<rect x="{x:.0f}" y="{y:.0f}" width="{wc:.0f}" height="30" rx="15" fill="{cv.C["bg"]}" '
           f'stroke="{col}" stroke-opacity=".65" stroke-width="1.4"/>')
    if glyph_:
        cv.add(glyph(cv.C, glyph_, x + 17, y + 15, 5))
    cv.text(x + (30 if glyph_ else 14), y + 20, label, size, weight=700, fill=col, maxw=wc - 20)
    return wc


def legend(cv: Canvas, lang: str, y: float, venues=VENUES) -> float:
    """Venue glyphs on the first line(s); then, on a row of its own led by "Link status:", each status drawn in both
    glyph families (clipping and framed diamond), since status applies to every venue. Returns the next baseline."""
    t, size, x0, C = T[lang], 13, cv.pad, cv.C
    maxw, cx = cv.w - 2 * cv.pad, x0
    for v in venues:
        lab = t["venue"][v]
        w = 20 + text_w(lab, size, True) + 22
        if cx + w > x0 + maxw and cx > x0:
            cx, y = x0, y + 24
        cv.add(glyph(C, v, cx + 7, y - 4.5, 5.5))
        if 20 + text_w(lab, size, True) > maxw:
            y = cv.para(cx + 20, y, lab, size, maxw - 20, 19, weight=700, fill=C["text"]) - 19
            cx = x0 + maxw
            continue
        cv.text(cx + 20, y, lab, size, weight=700, fill=C["text"], maxw=maxw - (cx - x0) - 20)
        cx += w
    y += 26
    lead = t["status_lead"]
    cx = x0 + cv.text(x0, y, lead, size, weight=700, fill=C["muted"]) + 12
    for st in STATUS_ORDER:
        lab = t["status"][st]
        w = 38 + text_w(lab, size) + 22
        if cx + w > x0 + maxw:
            cx, y = x0, y + 24
        cv.add(glyph(C, "third-party", cx + 6, y - 4.5, 5.5, st) + glyph(C, "asrp-author-platform", cx + 22, y - 4.5, 5.5, st))
        cv.text(cx + 36, y, lab, size, fill=C["muted"], maxw=maxw - (cx - x0) - 36)
        cx += w
    return y + 28


# ------------------------------------------------------------------ hero banner: the fold
HERO = {
    "en": {"kicker": "ADVANCED SCIENTIFIC RESEARCH PROJECTS · ASRP", "title": "Press Archive", "mark": "ASRP",
           "sub": "What other outlets wrote about ASRP sits above the fold; what ASRP people wrote sits below it. Kept for the record.",
           "dateline": lambda f: f"{f['pieces']} ENTRIES · {f['outlets_confirmed']} LINKED SITES · {f['date_first']} – {f['date_last']}",
           "dateline_1": lambda f: f"{f['pieces']} ENTRIES · {f['outlets_confirmed']} LINKED SITES",
           "dateline_2": lambda f: f"{f['date_first']} – {f['date_last']}",
           "asof": lambda f: f"AS OF {f['as_of']}",
           "above_s": "ABOVE THE FOLD · OTHER OUTLETS", "below_s": "BELOW THE FOLD · ASRP PEOPLE",
           "index": "IN THIS ARCHIVE", "nodate": "no date",
           "idx": {"third-party": "pieces by other outlets: independent press", "asrp-channel": "on ASRP's own channels",
                   "asrp-author-platform": "by ASRP authors on third-party platforms", None: "ASRP publications, site unknown"},
           "bracket": lambda n: f"{n} ASRP publications: not independent editorial coverage",
           "undated": lambda n: f"Entries without a date: {n} (independent press); not drawn in this version",
           "desc": lambda f, rows, und, vrows, vund: (
               f"ASRP Press Archive. As of {f['as_of']} (latest link check recorded in the entries): {f['pieces']} entries from "
               f"{f['outlets_confirmed']} sites with source links, {f['date_first']} to {f['date_last']}, drawn as a front page with a fold line. "
               f"Above the fold: {f['attribution']['third-party']} third-party pieces by other outlets (cyan clippings). "
               f"Below it: {f['attribution']['asrp-publication']} ASRP publications, not independent editorial coverage: "
               f"{f['venue']['asrp-channel']} on ASRP's own channels (solid gold diamonds) and {f['venue']['asrp-author-platform']} "
               "by ASRP authors on third-party platforms (gold diamonds in a grey frame). "
               "By year, third-party · ASRP publication: " + "; ".join(f"{y}: {a} · {b}" for y, a, b in rows)
               + (f"; no date: {und[0]} · {und[1]}" if sum(und) else "") + ". "
               "ASRP publications by year, own channel · ASRP author on a third-party platform: "
               + "; ".join(f"{y}: {a} · {b}" for y, a, b in vrows) + (f"; no date: {vund[0]} · {vund[1]}" if sum(vund) else "") + ".")},
    "ru": {"kicker": "ПЕРСПЕКТИВНЫЕ НАУЧНО-ИССЛЕДОВАТЕЛЬСКИЕ РАЗРАБОТКИ", "title": "Архив прессы", "mark": "ПНИР",
           "sub": "Что писали об ASRP другие издания — над сгибом; что писали люди ASRP — под ним. Сохранено для архива.",
           "dateline": lambda f: f"ЗАПИСЕЙ {f['pieces']} · САЙТОВ ПО ССЫЛКАМ {f['outlets_confirmed']} · {f['date_first']} – {f['date_last']}",
           "dateline_1": lambda f: f"ЗАПИСЕЙ {f['pieces']} · САЙТОВ ПО ССЫЛКАМ {f['outlets_confirmed']}",
           "dateline_2": lambda f: f"{f['date_first']} – {f['date_last']}",
           "asof": lambda f: f"НА {f['as_of']}",
           "above_s": "НАД СГИБОМ · ДРУГИЕ ИЗДАНИЯ", "below_s": "ПОД СГИБОМ · ЛЮДИ ASRP",
           "index": "В АРХИВЕ", "nodate": "без даты",
           "idx": {"third-party": "материалы других изданий: независимая пресса", "asrp-channel": "на собственных каналах ASRP",
                   "asrp-author-platform": "авторов ASRP на сторонних платформах", None: "публикации ASRP, сайт неизвестен"},
           "bracket": lambda n: f"Публикации ASRP ({n}): не независимые редакционные публикации",
           "undated": lambda n: f"Записей без даты: {n} (независимая пресса); в этой версии рисунка их нет",
           "desc": lambda f, rows, und, vrows, vund: (
               f"Архив прессы ASRP. На {f['as_of']} (последняя проверка ссылок, записанная в записях): записей — {f['pieces']}, "
               f"сайтов со ссылками на оригиналы — {f['outlets_confirmed']}, с {f['date_first']} по {f['date_last']}; нарисовано как первая полоса газеты с линией сгиба. "
               f"Над сгибом: материалы третьих лиц, других изданий — {f['attribution']['third-party']} (голубые вырезки). "
               f"Под ним: публикации ASRP — {f['attribution']['asrp-publication']}, не независимые редакционные публикации: "
               f"на собственных каналах ASRP — {f['venue']['asrp-channel']} (залитые золотые ромбы), авторов ASRP на сторонних "
               f"платформах — {f['venue']['asrp-author-platform']} (золотые ромбы в серой рамке). "
               "По годам, третьи лица · публикации ASRP: " + "; ".join(f"{y}: {a} · {b}" for y, a, b in rows)
               + (f"; без даты: {und[0]} · {und[1]}" if sum(und) else "") + ". "
               "Публикации ASRP по годам, собственный канал · автор ASRP на сторонней платформе: "
               + "; ".join(f"{y}: {a} · {b}" for y, a, b in vrows) + (f"; без даты: {vund[0]} · {vund[1]}" if sum(vund) else "") + ".")},
}


def _years(f):
    ab = f["attribution_by_year"]
    rows = [(y, ab[y]["third-party"], ab[y]["asrp-publication"]) for y in ab if y != "none"]
    und = (ab["none"]["third-party"], ab["none"]["asrp-publication"]) if "none" in ab else (0, 0)
    return rows, und


def _venue_years(f, pieces):
    """{year or None: [pieces in drawing order]} over the years of f['attribution_by_year'], and the ASRP split rows."""
    years = [y for y in f["attribution_by_year"] if y != "none"]
    slots = {y: [] for y in years}
    for p in pieces:
        slots.setdefault(p["date"][:4] if p["date"] else None, []).append(p)
    if None in slots and not slots[None]:
        del slots[None]
    rank = {v: i for i, v in enumerate(VENUES + (None,))}
    for k in slots:
        slots[k].sort(key=lambda p: (rank[p["venue"]], p["date"] or "", p["slug"]))
    cnt = lambda ps, v: sum(p["venue"] == v for p in ps)  # noqa: E731
    vrows = [(y, cnt(slots[y], "asrp-channel"), cnt(slots[y], "asrp-author-platform")) for y in years]
    vund = (cnt(slots.get(None, []), "asrp-channel"), cnt(slots.get(None, []), "asrp-author-platform"))
    return slots, vrows, vund


def _fold(cv, x0, x1, label_y, slots, cols, px, py, r, labels, tab_size, nodate):
    """The fold chart. Third-party clippings stack up from the fold, ASRP diamonds hang below it; one glyph per entry,
    `cols` per row; the year sits on the fold in a tab; counts over / under each stack. Returns the bottom baseline."""
    C = cv.C
    keys = list(slots)
    above = {k: [p for p in slots[k] if p["venue"] == "third-party"] for k in keys}
    below = {k: [p for p in slots[k] if p["venue"] != "third-party"] for k in keys}
    rows_a = max(math.ceil(len(v) / cols) for v in above.values())
    rows_b = max(math.ceil(len(v) / cols) for v in below.values())
    cv.text(x0, label_y, labels[0], tab_size, weight=700, fill=C["accent"], spacing=1.2, maxw=x1 - x0)
    first = tab_size / 2 + 9 + r * 1.3  # centre of the first row: clear of the year tab
    fold = label_y + 10 + tab_size + 7 + r * 1.3 + (rows_a - 1) * py + first
    cw = (x1 - x0) / len(keys)
    cv.add(f'<path d="M{x0:.1f} {fold:.1f}H{x1:.1f}" stroke="{C["fold"]}" stroke-width="1.5" stroke-dasharray="7 4"/>')
    for i, k in enumerate(keys):
        cx = x0 + cw * (i + .5)
        for grp, sgn, col in ((above[k], -1, C["accent"]), (below[k], 1, C["implemented"])):
            for j, p in enumerate(grp):
                rr, cc = divmod(j, cols)
                in_row = min(cols, len(grp) - rr * cols)  # a short row is centred on its column
                mx, my = cx + (cc - (in_row - 1) / 2) * px, fold + sgn * (first + rr * py)
                cv.add(glyph(C, p["venue"], mx, my, r, "live", None))
            if grp:
                n_rows = math.ceil(len(grp) / cols)
                edge = fold + sgn * (first + (n_rows - 1) * py + r * 1.3)
                cv.text(cx, edge - 7 if sgn < 0 else edge + tab_size + 4, str(len(grp)), tab_size, anchor="middle",
                        weight=700, fill=col)
        lab = k if k else nodate
        tw = text_w(lab, tab_size, True, True) + 14
        cv.rect(cx - tw / 2, fold - tab_size / 2 - 5, tw, tab_size + 10, C["panel"], rx=4, stroke=C["border"])
        cv.text(cx, fold + tab_size * .36, lab, tab_size, anchor="middle", weight=700, mono=True,
                fill=C["title"] if k else C["muted"])
    depth = lambda k: fold + first + (max(1, math.ceil(len(below[k]) / cols)) - 1) * py + r * 1.3 + tab_size + 4  # noqa: E731
    bottom = max(depth(k) for k in keys)
    lw = text_w(labels[1], tab_size, True) + 1.2 * len(labels[1])
    spanned = [k for i, k in enumerate(keys) if x0 + cw * i < x0 + lw]  # the label sits just under the columns it spans
    ly = max(depth(k) for k in spanned) + 26
    cv.text(x0, ly, labels[1], tab_size, weight=700, fill=C["implemented"], spacing=1.2, maxw=x1 - x0)
    return max(bottom, ly)


def _index(cv, lang, f, x, y, wbox, num, lab, r, venues):
    """The index box: one line per venue (glyph, count, label), the two ASRP lines under an gold bracket and its
    caption, a dashed fold between independent and ASRP. Draws its own panel. Returns its bottom."""
    t, C = HERO[lang], cv.C
    start = len(cv.els)
    pad_i = 18 if cv.w == DESKTOP_W else 14
    yy = y + 28
    cv.text(x + pad_i, yy, t["index"], 13 if cv.w == DESKTOP_W else 12, weight=700, fill=C["kicker"], spacing=1.4)
    yy += 16
    nx = x + pad_i + 2 * r + 12 + text_w("00", num, True)
    lx, lw = nx + 12, x + wbox - pad_i - (nx + 12)
    asrp_top = asrp_bot = None
    lsz = 14 if cv.w == DESKTOP_W else 13
    for v in venues:
        if v != "third-party" and asrp_top is None:
            yy += 4
            cv.add(f'<path d="M{x + pad_i:.1f} {yy:.1f}H{x + wbox - pad_i:.1f}" stroke="{C["fold"]}" stroke-width="1.2" '
                   f'stroke-dasharray="7 4"/>')
            yy += 6
            asrp_top = yy
        n = f["venue"].get(v, 0) if v else 0
        lines = wrap(t["idx"][v], lsz, lw, True)
        hh = max(num + 10, len(lines) * (lsz + 5) + 8)
        base = yy + 10 + num * .8
        cv.add(glyph(C, v, x + pad_i + r + 4, base - num * .32, r))
        cv.text(nx, base, str(n), num, weight=700, anchor="end", fill=C["title"])
        ly = yy + 10 + (hh - 8 - len(lines) * (lsz + 5)) / 2 + lsz
        for ln in lines:
            cv.text(lx, ly, ln, lsz, weight=700, fill=C["accent"] if v == "third-party" else C["implemented"], maxw=lw)
            ly += lsz + 5
        yy += hh + 4
        if v != "third-party":
            asrp_bot = yy
    if asrp_top is not None:
        cv.add(f'<path d="M{x + 9:.1f} {asrp_top + 4:.1f}V{asrp_bot - 4:.1f}" stroke="{C["implemented"]}" stroke-width="3" '
               f'stroke-linecap="round"/>')
        n_ap = f["attribution"]["asrp-publication"]
        yy = cv.para(x + pad_i, yy + 12, t["bracket"](n_ap), lsz - 1, wbox - 2 * pad_i, lsz + 4, fill=C["implemented"]) - 4
    bottom = yy + 14
    cv.els.insert(start, f'<rect x="{x:.1f}" y="{y:.1f}" width="{wbox:.1f}" height="{bottom - y:.1f}" rx="12" '
                         f'fill="{C["panel"]}" stroke="{C["border"]}"/>')
    return bottom


def banner(f: dict, pieces: list, lang: str, w: int) -> str:
    t, (rows, und) = HERO[lang], _years(f)
    slots, vrows, vund = _venue_years(f, pieces)
    venues = [v for v in VENUES + (None,) if any(p["venue"] == v for p in pieces)]
    cv = Canvas(w)
    C, pad = cv.C, cv.pad
    desktop = w == DESKTOP_W
    maxw = w - 2 * pad
    if desktop:
        cv.text(pad, 40, t["kicker"], 13, weight=700, fill=C["kicker"], spacing=1.6, maxw=maxw - 80)
        cv.text(w - pad, 40, t["mark"], 15, anchor="end", weight=700, fill=C["accent"])
        y = cv.rule(52, heavy=True)
        tw = cv.text(pad, y + 64, t["title"], 60, weight=700, fill=C["title"])
        sx = pad + tw + 36
        cv.para(sx, y + 28, t["sub"], 15, w - pad - sx, 21, fill=C["muted"])
        y = cv.rule(y + 88)
        cv.text(pad, y + 19, t["dateline"](f), 13, mono=True, fill=C["text"], maxw=maxw - 190)
        cv.text(w - pad, y + 19, t["asof"](f), 13, mono=True, weight=700, fill=C["asof"], anchor="end")
        y = cv.rule(y + 29)
        ck = [k for k in slots]
        chart_bottom = _fold(cv, pad, 622, y + 36, {k: slots[k] for k in ck}, 4, 17, 17, 5.4,
                             (t["above_s"], t["below_s"]), 13, t["nodate"])
        box_bottom = _index(cv, lang, f, 652, y + 22, w - pad - 652, 30, 14, 7, venues)
        h = max(chart_bottom, box_bottom) + 26
    else:
        kl = wrap(t["kicker"], 13, maxw - 60 - 1.2 * 50, True)
        y = 34
        for ln in kl:
            cv.text(pad, y, ln, 13, weight=700, fill=C["kicker"], spacing=1.2, maxw=maxw - 50)
            y += 19
        cv.text(w - pad, 34, t["mark"], 15, anchor="end", weight=700, fill=C["accent"])
        y = cv.rule(y - 6, heavy=True)
        cv.text(pad, y + 48, t["title"], 37, weight=700, fill=C["title"], maxw=maxw)
        y = cv.para(pad, y + 76, t["sub"], 14, maxw, 20, fill=C["muted"]) - 6
        y = cv.rule(y + 8)
        cv.text(pad, y + 19, t["dateline_1"](f), 12, mono=True, fill=C["text"], maxw=maxw)
        cv.text(pad, y + 37, t["dateline_2"](f), 12, mono=True, fill=C["text"], maxw=maxw)
        cv.text(w - pad, y + 37, t["asof"](f), 12, mono=True, weight=700, fill=C["asof"], anchor="end")
        y = cv.rule(y + 47)
        dated = {k: v for k, v in slots.items() if k}
        y = _fold(cv, pad, w - pad, y + 32, dated, 3, 13, 14, 4.2, (t["above_s"], t["below_s"]), 12, t["nodate"])
        n_und = sum(und)
        if n_und:
            y = cv.para(pad, y + 22, t["undated"](n_und), 12, maxw, 17, fill=C["muted"]) - 17
        y = _index(cv, lang, f, pad, y + 20, maxw, 26, 13, 6, venues)
        h = y + 20
    title = f"ASRP {t['title']}" if lang == "en" else f"{t['title']} ASRP"
    return cv.svg(h, title, t["desc"](f, rows, und, vrows, vund), lang)


# ------------------------------------------------------------------ outlets x languages, one section per venue
OL = {
    "en": {"title": "Which outlets the pieces come from, and in which language",
           "sub": "One section per kind of venue, one row per outlet (the site of the original), one glyph per piece.",
           "col_outlet": "Outlet", "lang": {"ru": "In Russian", "en": "In English"}, "col_n": "Pieces",
           "notfound": "outlet of the original not found",
           "n": lambda n: f"{n} {'piece' if n == 1 else 'pieces'}",
           "one_each": lambda k: f"One piece each ({k} outlets)", "total": lambda f: (
               f"Third-party entries {f['venue']['third-party']} · ASRP's own channels {f['venue']['asrp-channel']} · "
               f"ASRP authors on third-party platforms {f['venue']['asrp-author-platform']}"),
           "two_sections": lambda lst: f"An outlet can sit in two sections: {lst}.",
           "platform_note": lambda lst: f"Platforms where many authors publish, one row each: {lst}.",
           "mirror_note": "qje.su: the original is read at its mirror phasetoday.com.",
           "short": {"ru": "RU", "en": "EN"}},
    "ru": {"title": "Из каких изданий материалы и на каком языке",
           "sub": "Раздел — вид площадки, строка — издание (сайт оригинала), значок — материал.",
           "col_outlet": "Издание", "lang": {"ru": "На русском", "en": "На английском"}, "col_n": "Всего",
           "notfound": "издание оригинала не найдено",
           "n": lambda n: f"{n} {plural_ru(n, 'материал', 'материала', 'материалов')}",
           "one_each": lambda k: f"По одному материалу ({k} {plural_ru(k, 'издание', 'издания', 'изданий')})", "total": lambda f: (
               f"Сторонние записи {f['venue']['third-party']} · собственные каналы ASRP {f['venue']['asrp-channel']} · "
               f"авторы ASRP на сторонних платформах {f['venue']['asrp-author-platform']}"),
           "two_sections": lambda lst: f"Одно издание может стоять в двух разделах: {lst}.",
           "platform_note": lambda lst: f"Площадки, где публикуется много авторов, — одной строкой каждая: {lst}.",
           "mirror_note": "qje.su: оригинал читается на зеркале phasetoday.com.",
           "short": {"ru": "RU", "en": "EN"}},
}
PLATFORMS = {"habr.com", "youtube.com", "dzen.ru", "linkedin.com", "astanahub.com"}
SAME_NAME = "same-name-check"
STATUS_ORDER = ("live", "unverified", "not-found")


def _order(ps):
    return sorted(ps, key=lambda p: (STATUS_ORDER.index(p["status"]), p["date"] or "", p["slug"]))


def outlet_groups(f, pieces, venue="all"):
    """[(row, pieces)] in the order of f['by_outlet'] (most pieces first; the not-found row last); with a venue, only
    that venue's pieces."""
    g = {}
    for p in pieces:
        if venue == "all" or p["venue"] == venue:
            g.setdefault(p["row"] or "not-found", []).append(p)
    order = sorted((r for r in g if r != "not-found"), key=lambda r: (-len(g[r]), list(f["by_outlet"]).index(r)
                                                                       if r in f["by_outlet"] else 999, r))
    return [(r, _order(g[r])) for r in order + (["not-found"] if "not-found" in g else [])]


def _section_head(cv, lang, y, v, n):
    """Section rule, glyph, section title, count at the right, the venue's one-line note. Returns the next y."""
    t, C = T[lang], cv.C
    desktop = cv.w == DESKTOP_W
    col = C["accent"] if v == "third-party" else C["implemented"]
    y = cv.rule(y, heavy=True, col=col)
    tz = 19 if desktop else 16
    right = OL[lang]["n"](n)
    rw = text_w(right, 14 if desktop else 13, True)
    base = y + 13 + tz * .35 + 6
    cv.add(glyph(C, v, cv.pad + 7, base - tz * .35, 6 if desktop else 5.5))
    cv.text(cv.w - cv.pad, base, right, 14 if desktop else 13, weight=700, fill=col, anchor="end")
    base = cv.para(cv.pad + 22, base, t["venue"][v], tz, cv.w - 2 * cv.pad - rw - 34, tz + 5, weight=700,
                   fill=C["title"]) - tz - 5
    y = base + (22 if desktop else 20)
    return cv.para(cv.pad, y, t["venue_note"][v], 13 if desktop else 12, cv.w - 2 * cv.pad, 18, fill=C["muted"]) - 6


def outlets(f: dict, pieces: list, lang: str, w: int) -> str:
    t, cv = OL[lang], Canvas(w)
    C = cv.C
    desktop = w == DESKTOP_W
    langs = [l for l in ("ru", "en") if any(p["language"] == l for p in pieces)]
    if any(p["language"] not in ("ru", "en") for p in pieces):
        raise LayoutError("a piece language has no column: " + ", ".join(sorted({p["language"] for p in pieces} - {"ru", "en"})))
    venues = [v for v in VENUES + (None,) if any(p["venue"] == v for p in pieces)]
    sections = [(v, outlet_groups(f, pieces, v)) for v in venues]
    sn = {r for _, gs in sections for r, g in gs if any(SAME_NAME in (p.get("tags") or []) for p in g)}
    name = lambda r: (t["notfound"] if r == "not-found" else r + (" *" if r in sn else ""))  # noqa: E731
    y = header(cv, lang, f, t["title"], t["sub"])
    y = legend(cv, lang, y + 10, venues)
    desc = [T[lang]["asof"](f) + ".", t["sub"]]
    for v, gs in sections:
        rowdesc = [f"{name(r)}: {len(g)} (" + ", ".join(f"{t['short'][l]} {sum(p['language'] == l for p in g)}" for l in langs
                                                       if any(p["language"] == l for p in g)) + ")" for r, g in gs]
        desc.append(f"{T[lang]['venue'][v]}, {sum(len(g) for _, g in gs)}: " + "; ".join(rowdesc) + ".")
    s = 5.4 if desktop else 4.8
    pitch = 2 * s + 6
    if desktop:
        xs = {"name": cv.pad + 10, "ru": 330, "en": 640, "n": cv.w - cv.pad - 10}
        y += 4
        cv.text(xs["name"], y, t["col_outlet"], 13, weight=700, fill=C["muted"])
        for l in langs:
            cv.text(xs[l], y, t["lang"][l], 13, weight=700, fill=C["muted"])
        cv.text(xs["n"], y, t["col_n"], 13, weight=700, fill=C["muted"], anchor="end")
        y += 18
        rh = 26
        for v, gs in sections:
            y = _section_head(cv, lang, y, v, sum(len(g) for _, g in gs)) + 4
            for i, (r, g) in enumerate(gs):
                bg = C["panel"] if i % 2 == 0 else None
                if bg:
                    cv.rect(cv.pad, y, cv.w - 2 * cv.pad, rh, bg, rx=4)
                cv.text(xs["name"], y + 18, name(r), 14, maxw=xs["ru"] - xs["name"] - 12, fill=C["muted"] if r == "not-found" else None)
                for l in langs:
                    for j, p in enumerate(q for q in g if q["language"] == l):
                        cv.add(glyph(C, p["venue"], xs[l] + s + 2 + j * pitch, y + rh / 2, s, p["status"], bg or C["bg"]))
                cv.text(xs["n"], y + 18, str(len(g)), 14, weight=700, anchor="end")
                y += rh
            y += 22
        cv.rule(y - 4, col=C["border"])
        cv.text(xs["n"], y + 18, str(f["pieces"]), 14, weight=700, anchor="end")
        cv.text(xs["name"], y + 18, t["total"](f), 14, weight=700, maxw=xs["n"] - xs["name"] - 40)
        y += 46
    else:
        for v, gs in sections:
            y = _section_head(cv, lang, y, v, sum(len(g) for _, g in gs)) + 6
            multi = [(r, g) for r, g in gs if len(g) > 1 or r == "not-found"]
            single = [(r, g) for r, g in gs if len(g) == 1 and r != "not-found"]
            rh = 46
            for i, (r, g) in enumerate(multi):
                bg = C["panel"] if i % 2 == 0 else None
                if bg:
                    cv.rect(cv.pad - 6, y, cv.w - 2 * cv.pad + 12, rh, bg, rx=4)
                right = str(len(g))
                cv.text(cv.w - cv.pad, y + 18, right, 13, weight=700, anchor="end")
                cv.text(cv.pad, y + 18, name(r), 13, weight=700, fill=C["muted"] if r == "not-found" else None,
                        maxw=cv.w - 2 * cv.pad - text_w(right, 13, True) - 10)
                x = cv.pad
                for l in langs:
                    items = [p for p in g if p["language"] == l]
                    if not items:
                        continue
                    cv.text(x, y + 37, t["short"][l], 12, weight=700, fill=C["muted"])
                    x += 24
                    for j, p in enumerate(items):
                        cv.add(glyph(C, p["venue"], x + s + j * pitch, y + 33, s, p["status"], bg or C["bg"]))
                    x += len(items) * pitch + 14
                y += rh
            if single:
                y += 22 if multi else 8
                cv.text(cv.pad, y, t["one_each"](len(single)), 13, weight=700, fill=C["muted"])
                y += 6
                colw = (cv.w - 2 * cv.pad) / 2
                for i, (r, g) in enumerate(single):
                    p = g[0]
                    cx, yy = cv.pad + (i % 2) * colw, y + (i // 2) * 24
                    cv.add(glyph(C, p["venue"], cx + s + 1, yy + 14, s, p["status"]))
                    cv.text(cx + 2 * s + 9, yy + 19, f"{name(r)} · {t['short'][p['language']]}", 12, maxw=colw - 2 * s - 12)
                y += ((len(single) + 1) // 2) * 24
            y += 26
        cv.rule(y - 8, col=C["border"])
        y = cv.para(cv.pad, y + 14, t["total"](f), 13, cv.w - 2 * cv.pad, 19, weight=700) + 6
    desc.append(t["total"](f) + ".")
    twice = sorted({r for r in (r for _, gs in sections for r, _ in gs) if r != "not-found"
                    and sum(any(r == q for q, _ in gs) for _, gs in sections) > 1})
    if twice:
        line = t["two_sections"](", ".join(twice))
        y = note(cv, y, line) + 2
        desc.append(line)
    if sn:
        line = "* " + ", ".join(sorted(sn)) + ": " + T[lang]["same_name"] + "."
        y = note(cv, y, line) + 2
        desc.append(line)
    if any(r == "qje.su" for _, gs in sections for r, _ in gs):
        y = note(cv, y, t["mirror_note"]) + 2
        desc.append(t["mirror_note"])
    pl = sorted({r for _, gs in sections for r, _ in gs if r in PLATFORMS})
    if pl:
        line = t["platform_note"](", ".join(pl))
        y = note(cv, y, line) + 2
        desc.append(line)
    y = note(cv, y, T[lang]["opens_note"]) + 2
    desc.append(T[lang]["opens_note"])
    fp = fingerprint([(p["slug"], p["row"], p["language"], p["attribution"], p["venue"], p["status"]) for p in pieces])
    y = footer(cv, lang, y + 10, fp, T[lang]["src"])
    return cv.svg(y, f'{T[lang]["kicker"]} — {t["title"]}', " ".join(desc), lang)


# ------------------------------------------------------------------ what is kept (prototype flow, M5.2)
KP = {
    "en": {"title": "What the archive keeps of each piece",
           "sub": "From the original publication to the copy in this repository and its translations.",
           "b1": "Original publication", "b2": "Archive copy in this repository", "b3": "Machine translations",
           "b1_lines": lambda f: [f"link to the original recorded: {f['original_link_recorded']}",
                                  f"the original opens: {f['status']['live']}",
                                  f"not checked yet: {f['status']['unverified']}",
                                  f"original not found: {f['status']['not-found']}",
                                  f"web.archive.org copy linked: {f['archive_copy_linked']}"],
           "b2_lines": lambda f: [f"entry page + metadata (outlet, date, link, status): {f['pieces']}",
                                  f"Russian text kept: {f['full_text']} (article.ru.md)",
                                  f"metadata and link only: {f['metadata_only']}",
                                  f"pieces with images from the original page: {f['pieces_with_images']} ({f['images']} images)"],
           "b3_lines": lambda f: [f"EN + ES + DE: {f['translated_en_es_de']}", f"Russian text only: {f['russian_only']}",
                                  f"no text to translate: {f['metadata_only']}"],
           "b3_note": "Translations were made by a language model.",
           "label_h": "Label on every entry page (counted on disk)",
           "label_tp": lambda k, n: f"Third-party label on {k} of {n} third-party entry pages",
           "label_ap": lambda k, n: f"\u201cASRP publication / Публикация ASRP\u201d label on {k} of {n} ASRP-publication pages",
           "label_err": "Where an outlet got a fact about ASRP wrong, its text stays as the outlet wrote it.",
           "src": "Data: piece folders in press-mentions/ (files present, meta.yaml, entry README)"},
    "ru": {"title": "Что архив хранит о каждом материале",
           "sub": "От оригинальной публикации — к копии в этом репозитории и её переводам.",
           "b1": "Оригинальная публикация", "b2": "Копия в этом репозитории", "b3": "Машинные переводы",
           "b1_lines": lambda f: [f"ссылка на оригинал записана: {f['original_link_recorded']}",
                                  f"оригинал открывается: {f['status']['live']}",
                                  f"ещё не проверено: {f['status']['unverified']}",
                                  f"оригинал не найден: {f['status']['not-found']}",
                                  f"есть копия web.archive.org: {f['archive_copy_linked']}"],
           "b2_lines": lambda f: [f"страница записи + метаданные (издание, дата, ссылка, статус): {f['pieces']}",
                                  f"русский текст сохранён: {f['full_text']} (article.ru.md)",
                                  f"только метаданные и ссылка: {f['metadata_only']}",
                                  f"материалы с изображениями со страницы оригинала: {f['pieces_with_images']} (изображений: {f['images']})"],
           "b3_lines": lambda f: [f"EN + ES + DE: {f['translated_en_es_de']}", f"только русский текст: {f['russian_only']}",
                                  f"нет текста для перевода: {f['metadata_only']}"],
           "b3_note": "Переводы сделаны языковой моделью.",
           "label_h": "Метка на каждой странице записи (посчитано на диске)",
           "label_tp": lambda k, n: f"Метка третьего лица — на {k} из {n} страниц материалов третьих лиц",
           "label_ap": lambda k, n: f"Метка «Публикация ASRP» — на {k} из {n} страниц публикаций ASRP",
           "label_err": "Если издание ошиблось в факте об ASRP, его текст остаётся таким, как его написало издание.",
           "src": "Данные: папки материалов в press-mentions/ (файлы, meta.yaml, README записи)"},
}


def kept(f: dict, lang: str, w: int) -> str:
    t, cv = KP[lang], Canvas(w)
    C = cv.C
    y = header(cv, lang, f, t["title"], t["sub"])
    boxes = [(t["b1"], t["b1_lines"](f), C["accent"]), (t["b2"], t["b2_lines"](f), C["accent2"]),
             (t["b3"], t["b3_lines"](f) + [t["b3_note"]], C["planned"])]
    desc = [T[lang]["asof"](f) + "."] + [f"{b[0]}: " + "; ".join(x.rstrip(".") for x in b[1]) + "." for b in boxes]
    sz, lh = (14, 20) if w == DESKTOP_W else (13, 19)

    def body(x, yy, bw, b, draw=True):
        title, lines, col = b
        inner = bw - 32
        tz = 16 if w == DESKTOP_W else 15
        y2 = yy + 30
        for part in wrap(title, tz, inner, True):
            if draw:
                cv.text(x + 16, y2, part, tz, weight=700, fill=col, maxw=inner)
            y2 += tz + 6
        y2 += 4
        for ln in lines:
            for part in wrap(ln, sz, inner):
                if draw:
                    cv.text(x + 16, y2, part, sz, maxw=inner, fill=C["muted"] if ln == t["b3_note"] else None)
                y2 += lh
            y2 += 4
        return y2 + 6 - yy

    def arrow(x1, y1, x2, y2):
        cv.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{C["muted"]}" stroke-width="2.5"/>')
        p = (f'M{x2:.1f} {y2:.1f}L{x2 - 10:.1f} {y2 - 6:.1f}L{x2 - 10:.1f} {y2 + 6:.1f}Z' if x2 > x1 else
             f'M{x2:.1f} {y2:.1f}L{x2 - 6:.1f} {y2 - 10:.1f}L{x2 + 6:.1f} {y2 - 10:.1f}Z')
        cv.add(f'<path d="{p}" fill="{C["muted"]}"/>')

    y += 10
    if w == DESKTOP_W:
        gapx = 40
        bw = (cv.w - 2 * cv.pad - 2 * gapx) / 3
        hmax = max(body(0, 0, bw, b, False) for b in boxes)
        for i, b in enumerate(boxes):
            x = cv.pad + i * (bw + gapx)
            cv.rect(x, y, bw, hmax, C["panel"], rx=12, stroke=b[2], sw=1.5)
            body(x, y, bw, b)
            if i < 2:
                arrow(x + bw + 6, y + 40, x + bw + gapx - 6, y + 40)
        y += hmax + 26
    else:
        bw = cv.w - 2 * cv.pad
        for i, b in enumerate(boxes):
            hb = body(0, 0, bw, b, False)
            cv.rect(cv.pad, y, bw, hb, C["panel"], rx=12, stroke=b[2], sw=1.5)
            body(cv.pad, y, bw, b)
            y += hb
            if i < 2:
                arrow(cv.w / 2, y + 4, cv.w / 2, y + 28)
                y += 34
        y += 22
    # the label band: two measured lines (green tick only when both are complete)
    at, lab = f["attribution"], f["labels_on_pages"]
    complete = all(lab[a] == at[a] for a in ATTR)
    inner = cv.w - 2 * cv.pad - 32
    # each count line opens with the glyph of its group (clipping / diamond) and a drawn check mark when complete
    lines = [(t["label_h"], 15 if w == DESKTOP_W else 14, 700, C["title"], None),
             (t["label_tp"](lab["third-party"], at["third-party"]), sz, 700, C["verified"] if complete else C["text"], "third-party"),
             (t["label_ap"](lab["asrp-publication"], at["asrp-publication"]), sz, 700, C["verified"] if complete else C["text"], "asrp"),
             (t["label_err"], sz, 400, C["muted"], None)]
    ind = 54
    hh = 20 + sum(len(wrap(s_, z, inner - (ind if g else 0), wt >= 600)) * lh + 4 for s_, z, wt, _, g in lines) + 10
    cv.rect(cv.pad, y, cv.w - 2 * cv.pad, hh, C["panel_hi"], rx=12, stroke=C["implemented"], dash="7 5", sw=1.5)
    yy = y + 30
    for s_, z, wt, col, g in lines:
        x = cv.pad + 16
        if g:
            if g == "asrp":  # the ASRP label covers both ASRP venues: diamond and framed diamond
                cv.add(glyph(C, "asrp-channel", x + 6, yy - 5, 5.5) + glyph(C, "asrp-author-platform", x + 22, yy - 5, 5.5))
            else:
                cv.add(glyph(C, g, x + 6, yy - 5, 5.5))
            if complete:
                cv.add(tick(C, x + 34, yy, C["verified"]))
        yy = cv.para(x + (ind if g else 0), yy, s_, z, inner - (ind if g else 0), lh, weight=wt, fill=col) + 4
    desc += [t["label_h"] + ": " + t["label_tp"](lab["third-party"], at["third-party"]) + "; "
             + t["label_ap"](lab["asrp-publication"], at["asrp-publication"]) + ".", t["label_err"]]
    y += hh + 26
    fp = fingerprint({k: f[k] for k in ("pieces", "status", "full_text", "metadata_only", "translated_en_es_de", "russian_only",
                                         "pieces_with_images", "images", "original_link_recorded", "archive_copy_linked",
                                         "labels_on_pages", "attribution")})
    y = footer(cv, lang, y, fp, t["src"])
    return cv.svg(y, f'{T[lang]["kicker"]} — {t["title"]}', " ".join(desc), lang)


# ------------------------------------------------------------------ what it rests on (main's content, re-themed)
RO = {
    "en": {"title": "What the press statements rest on",
           "sub": lambda k: f"{k['findings']} findings recorded from {k['documents']} pieces in the knowledge corner (knowledge/findings/). A finding records what a piece says; it is not an ASRP result.",
           "heading": "What each finding rests on",
           "labels": {"self": "the piece's own words only", "implicit": "unnamed sources: “scientists say”",
                      "named": "a named person, body or work, no reference", "explicit": "a printed reference: title, link or DOI",
                      "mixed": "a mix of the above"},
           "ev_h": "Strength of evidence of the same findings",
           "ev": lambda ev, hi: [("E0 only claimed", ev["E0"]), ("E1 a document, no data shown", ev["E1"]), ("E2, E3, E4", hi)],
           "cl_h": "Hub claims: statements about the whole corpus (knowledge/claims.yaml)",
           "cl": lambda k: [("hold as worded", k["claims_hold"]), ("reworded, check pending", k["claims_pending"]), ("open: the verifier found only a narrower wording", k["claims_open"])]},
    "ru": {"title": "На чём стоят утверждения прессы",
           "sub": lambda k: f"Выводов: {k['findings']}, записаны по материалам ({k['documents']}) в уголке знаний (knowledge/findings/). Вывод записывает, что говорит материал; это не результат ASRP.",
           "heading": "На что опирается каждый вывод",
           "labels": {"self": "только собственные слова материала", "implicit": "безымянные источники: «учёные говорят»",
                      "named": "названный человек, организация или работа без ссылки", "explicit": "напечатанная ссылка: название, адрес или DOI",
                      "mixed": "смесь перечисленного"},
           "ev_h": "Сила доказательства тех же выводов",
           "ev": lambda ev, hi: [("E0 только заявлено", ev["E0"]), ("E1 есть документ, данных нет", ev["E1"]), ("E2, E3, E4", hi)],
           "cl_h": "Утверждения хаба: о корпусе в целом (knowledge/claims.yaml)",
           "cl": lambda k: [("держатся в этой формулировке", k["claims_hold"]), ("переформулированы, ждут проверки", k["claims_pending"]), ("открыты: проверка нашла только более узкую", k["claims_open"])]},
}


def rests(f: dict, lang: str, w: int) -> str:
    t, cv, k = RO[lang], Canvas(w), f["k"]
    C = cv.C
    desktop = w == DESKTOP_W
    y = header(cv, lang, f, t["title"], t["sub"](k))
    rows = [(t["labels"].get(key, key), v) for key, v in k["rests_on"].items()]
    ev = k["evidence_level"]
    hi = ev["E2"] + ev["E3"] + ev["E4"]
    y += 14
    cv.text(cv.pad, y, t["heading"], 16 if desktop else 15, weight=700)
    y += 12
    top = max(v for _, v in rows) or 1
    lab_w = 400 if desktop else 0
    bar_x = cv.pad + lab_w + (12 if desktop else 0)
    bar_max = cv.w - cv.pad - bar_x - 60
    for label, v in rows:
        if desktop:
            by = y + 6
            y = cv.para(cv.pad, y + 19, label, 14, lab_w - 8, 19) + 11 - 19
        else:
            y = cv.para(cv.pad, y + 18, label, 13, cv.w - 2 * cv.pad, 18) - 10
            by = y
            y += 26
        bw = max(2, bar_max * v / top)
        cv.rect(bar_x, by, bw, 18, C["accent2"], rx=3)
        cv.text(bar_x + bw + 8, by + 14, str(v), 14 if desktop else 13, weight=700)
    y += 18

    def stacked(head, parts, cols):
        nonlocal y
        y = cv.para(cv.pad, y + 16, head, 15 if desktop else 14, cv.w - 2 * cv.pad, 21, weight=700) - 6
        total = sum(v for _, v in parts) or 1
        x, bw = cv.pad, cv.w - 2 * cv.pad
        for (_, v), col in zip(parts, cols):
            if v:
                ww = bw * v / total
                cv.rect(x, y, ww, 22, col, rx=3)
                x += ww
        y += 22 + 20
        cx = cv.pad
        for (lab, v), col in zip(parts, cols):
            s = f"{lab}: {v}"
            ww = 18 + text_w(s, 13) + 20
            if cx + ww > cv.w - cv.pad and cx > cv.pad:
                cx, y = cv.pad, y + 22
            cv.rect(cx, y - 11, 11, 11, col, rx=2)
            if cx + ww > cv.w - cv.pad:  # one item wider than the line: it wraps under its own swatch
                y = cv.para(cx + 17, y, s, 13, cv.w - cv.pad - cx - 17, 19, fill=C["text"]) - 19
                cx = cv.w
                continue
            cv.text(cx + 17, y, s, 13, fill=C["text"], maxw=cv.w - cv.pad - cx - 17)
            cx += ww
        y += 18

    evp = t["ev"](ev, hi)
    stacked(t["ev_h"], evp, [C["planned"], C["accent2"], C["text"]])
    clp = t["cl"](k)
    stacked(t["cl_h"], clp, [C["accent"], C["implemented"], C["border"]])
    desc = [T[lang]["asof"](f) + ".", t["sub"](k), f"{t['heading']}: " + "; ".join(f"{a} {b}" for a, b in rows) + ".",
            f"{t['ev_h']}: " + ", ".join(f"{a}: {b}" for a, b in evp) + ".", f"{t['cl_h']}: " + ", ".join(f"{a}: {b}" for a, b in clp) + "."]
    fp = fingerprint(k)
    y = footer(cv, lang, y + 10, fp, T[lang]["src_k"])
    return cv.svg(y, f'{T[lang]["kicker"]} — {t["title"]}', " ".join(desc), lang)


# ------------------------------------------------------------------ navigation icons (build_visuals._icon / icons)
def _icon(body: str, stroke: str) -> str:
    C = THEME["colors"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" role="img" aria-hidden="true">'
            f'<rect x="2" y="2" width="60" height="60" rx="12" fill="{C["panel"]}" stroke="{stroke}" stroke-width="3"/>'
            f'{body}</svg>\n')


def icons() -> dict[str, str]:
    """The hub's icons this archive uses, plus `figures` (a clippings motif) and `registry` (a box with a clock)."""
    C = THEME["colors"]
    a, a2, v, im, mu, tx = C["accent"], C["accent2"], C["verified"], C["implemented"], C["muted"], C["text"]
    sw = 'fill="none" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"'
    return {
        "overview": _icon(f'<circle cx="32" cy="32" r="17" stroke="{a}" {sw}/><path d="M32 18 L36 32 L32 46 L28 32 Z" fill="{im}"/>'
                          f'<circle cx="32" cy="32" r="3" fill="{tx}"/>', a),
        "publications": _icon(f'<path d="M19 12 H38 L46 20 V52 H19 Z" stroke="{a2}" {sw}/><path d="M38 12 V20 H46" stroke="{a2}" {sw}/>'
                              f'<path d="M25 28 H40 M25 35 H40 M25 42 H34" stroke="{mu}" stroke-width="2.4" stroke-linecap="round"/>', a2),
        "knowledge": _icon(f'<path d="M14 50 H50" stroke="{mu}" {sw}/>'
                           f'<rect x="16" y="38" width="6" height="10" rx="1.5" fill="{mu}"/><rect x="25" y="32" width="6" height="16" rx="1.5" fill="{a2}"/>'
                           f'<rect x="34" y="24" width="6" height="24" rx="1.5" fill="{a}"/><rect x="43" y="16" width="6" height="32" rx="1.5" fill="none" stroke="{v}" stroke-width="2" stroke-dasharray="3 2"/>', a),
        "ecosystem": _icon(f'<path d="M32 32 L17 19 M32 32 L47 19 M32 32 L17 45 M32 32 L47 45 M17 19 L47 19 M17 45 L47 45" stroke="{mu}" stroke-width="2"/>'
                           f'<circle cx="32" cy="32" r="7" fill="{a}"/><circle cx="17" cy="19" r="4.5" fill="{v}"/><circle cx="47" cy="19" r="4.5" fill="{a2}"/>'
                           f'<circle cx="17" cy="45" r="4.5" fill="{im}"/><circle cx="47" cy="45" r="4.5" fill="{v}"/>', a),
        "disclaimer": _icon(f'<path d="M32 13 L52 49 H12 Z" stroke="{im}" {sw}/><path d="M32 26 V38" stroke="{im}" stroke-width="3.4" stroke-linecap="round"/>'
                            f'<circle cx="32" cy="44" r="2.4" fill="{im}"/>', im),
        "figures": _icon(f'<path d="M12 50 H52" stroke="{mu}" {sw}/><path d="M12 20 H52 M12 34 H52" stroke="{mu}" stroke-width="1.6" stroke-dasharray="2 3"/>'
                         f'<circle cx="20" cy="20" r="4" fill="{a}"/><circle cx="40" cy="20" r="4" fill="{a}"/>'
                         f'<path d="M29 29 L34 34 L29 39 L24 34 Z" fill="{im}"/><rect x="41" y="30" width="8" height="8" fill="{a2}"/>'
                         f'<path d="M22 45 V50 M32 45 V50 M42 45 V50" stroke="{mu}" stroke-width="2"/>', a),
        "registry": _icon(f'<rect x="12" y="24" width="30" height="26" rx="3" stroke="{a2}" {sw}/><path d="M12 32 H42" stroke="{a2}" {sw}/>'
                          f'<path d="M22 40 H32" stroke="{mu}" stroke-width="2.4" stroke-linecap="round"/>'
                          f'<circle cx="44" cy="22" r="9" fill="{C["panel"]}" stroke="{im}" stroke-width="2.6"/><path d="M44 17 V22 L48 24" stroke="{im}" {sw}/>', a2),
        "sitemap": _icon(f'<rect x="24" y="12" width="16" height="10" rx="2" stroke="{a}" {sw}/>'
                         f'<path d="M32 22 V30 M16 30 H48 M16 30 V38 M32 30 V38 M48 30 V38" stroke="{mu}" {sw}/>'
                         f'<rect x="10" y="38" width="12" height="10" rx="2" fill="{v}"/><rect x="26" y="38" width="12" height="10" rx="2" fill="{a2}"/>'
                         f'<rect x="42" y="38" width="12" height="10" rx="2" fill="{im}"/>', a),
    }


# ------------------------------------------------------------------ build
FIGS = ["hero-banner", "outlets-languages", "what-is-kept", "what-it-rests-on"]


def build(f: dict, pieces: list) -> dict[str, str]:
    """{path under guide/: svg}. Every figure in EN and RU, desktop and phone twin, plus the icons."""
    out = {}
    for lang in ("en", "ru"):
        for w, fmt in ((DESKTOP_W, "figures/{n}.{l}.svg"), (PHONE_W, "figures/phone/{n}-mobile.{l}.svg")):
            out[fmt.format(n="hero-banner", l=lang)] = banner(f, pieces, lang, w)
            out[fmt.format(n="outlets-languages", l=lang)] = outlets(f, pieces, lang, w)
            out[fmt.format(n="what-is-kept", l=lang)] = kept(f, lang, w)
            out[fmt.format(n="what-it-rests-on", l=lang)] = rests(f, lang, w)
    for name, svg in icons().items():
        out[f"icons/{name}.svg"] = svg
    return out
