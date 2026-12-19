#!/usr/bin/env python3
"""Figures of the ASRP press archive in the research hub's visual system (EN + RU, desktop + phone twin).

One engine for every figure, ported from ASRP_Research_Hub (public):
  * tools/build_hub_figures.py: DejaVu advance widths, text_w, wrap, plural_ru, LayoutError and Canvas (the size
    floor, fit and in-canvas guards abort the build instead of clipping), header() / footer();
  * tools/build_visuals.py: the hero banner card (rx 18, bg gradient), legend chips (30-unit pills) and the
    navigation icons (_icon / icons, 64x64, no text);
  * the theme tools/theme/asrp-dark.json (a byte copy of the hub's; see tools/theme/README.md).
The figure bodies follow the press prototypes (outlets-languages, what-is-kept) with the data-honesty changes of the
design review: every count over outlets or years encodes attribution (third-party = cyan circle, ASRP publication =
amber diamond, the hub's "ASRP's own imprint" glyph), and the as-of date is the archive's own (latest link check).

Nothing here counts: every number comes from the `f` dict of tools/showcase/showcase_facts.py and the piece list of
tools/press_data.py, the same data the pages print. tools/showcase/build_pages.py calls build(f, pieces) and writes

    guide/figures/NAME.<lang>.svg                 desktop, 1000 units wide (13 units = 11 px in GitHub's 846 px column)
    guide/figures/phone/NAME-mobile.<lang>.svg    phone twin, 380 units wide (12 units = 11.3 px in a 358 px column)
    guide/icons/NAME.svg                          navigation icons of the README "Start here" table (alt="")

Stdlib only.
"""
from __future__ import annotations

import hashlib
import json
import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
THEME = json.loads((ROOT / "tools" / "theme" / "asrp-dark.json").read_text(encoding="utf-8"))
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


def text_w(s: str, size: float, bold: bool = False, mono: bool = False) -> float:
    if mono:
        return len(s) * 0.602 * size * 1.02
    tab = _W_BOLD if bold else _W_REG
    return sum(tab.get(ch, 1000) for ch in s) * size / 1000 * 1.03  # 3 % safety margin


def wrap(s: str, size: float, maxw: float, bold: bool = False, mono: bool = False) -> list[str]:
    words, lines, cur = [], [], ""
    for w in s.split(" "):  # a word too long for the line may break only after its own hyphen
        if "-" in w[1:-1] and text_w(w, size, bold, mono) > maxw and not mono:
            parts = w.split("-")
            words += [p + "-" for p in parts[:-1]] + [parts[-1]]
            words.append(None)  # marker: glue the hyphen pieces without a space
        else:
            words.append(w)
    words = _glue(words)
    for w in words:
        cand = (cur + w if cur.endswith("-") else f"{cur} {w}") if cur else w
        if text_w(cand, size, bold, mono) <= maxw:
            cur = cand
            continue
        if cur:
            lines.append(cur)
        cur = w
        if not mono and text_w(cur, size, bold) > maxw:
            raise LayoutError(f"word too long to wrap without breaking it ({maxw:.0f}px): {cur!r}")
        while text_w(cur, size, bold, mono) > maxw:  # very long mono token (repo name): break by char
            k = len(cur)
            while k > 1 and text_w(cur[:k], size, bold, mono) > maxw:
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
        fam = self.F["mono"] if mono else self.F["sans"]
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
T = {
    "en": {
        "kicker": "ASRP PRESS ARCHIVE",
        "asof": lambda f: f"As of {f['as_of']}: {f['pieces']} entries in the archive",
        "tp": "third-party", "ap": "ASRP publication", "tp_n": lambda n: f"{n} third-party pieces",
        "ap_n": lambda n: f"{n} ASRP publications",
        "status": {"live": "filled: the original opens", "unverified": "hollow: not checked yet",
                   "not-found": "crossed: original not found"},
        "src": "Data: press-mentions/*/meta.yaml", "src_k": "Data: knowledge/findings, sources.yaml, claims.yaml",
        "fp": "data fingerprint",
        "opens_note": "\u201cOriginal opens\u201d means the outlet's page loaded when checked; it does not mean the piece's statements were checked.",
        "same_name": "same-name check, not counted as an ASRP mention",
    },
    "ru": {
        "kicker": "АРХИВ ПРЕССЫ ASRP",
        "asof": lambda f: f"На {f['as_of']}: в архиве {f['pieces']} {plural_ru(f['pieces'], 'запись', 'записи', 'записей')}",
        "tp": "третьи лица", "ap": "публикация ASRP", "tp_n": lambda n: f"материалов третьих лиц: {n}",
        "ap_n": lambda n: f"публикаций ASRP: {n}",
        "status": {"live": "залито: оригинал открывается", "unverified": "контур: ещё не проверено",
                   "not-found": "крест: оригинал не найден"},
        "src": "Данные: press-mentions/*/meta.yaml", "src_k": "Данные: knowledge/findings, sources.yaml, claims.yaml",
        "fp": "отпечаток данных",
        "opens_note": "«Оригинал открывается» значит, что страница издания загрузилась при проверке; это не проверка утверждений материала.",
        "same_name": "проверка совпадения названия, не считается упоминанием ASRP",
    },
}
ATTR = ("third-party", "asrp-publication")


def fingerprint(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:10]


def header(cv: Canvas, lang: str, f: dict, title: str, sub: str) -> float:
    """Hub header(): kicker, title, then the gold as-of line and the muted subtitle."""
    pad, maxw = cv.pad, cv.w - 2 * cv.pad
    cv.text(pad, 40, T[lang]["kicker"], 13, weight=700, fill=cv.C["accent"], spacing=1.2, maxw=maxw)
    tsize = 26 if cv.w == DESKTOP_W else 21
    y = cv.para(pad, 40 + tsize + 10, title, tsize, maxw, tsize + 6, weight=700)
    a = 15 if cv.w == DESKTOP_W else 13
    y = cv.para(pad, y + 2, T[lang]["asof"](f), a, maxw, a + 6, weight=700, fill=cv.C["implemented"])
    return cv.para(pad, y, sub, 14 if cv.w == DESKTOP_W else 13, maxw, 20, fill=cv.C["muted"]) + 4


def footer(cv: Canvas, lang: str, y: float, fp: str, src: str) -> float:
    pad = cv.pad
    s = f'{src} · {T[lang]["fp"]} {fp} · {GEN}'
    cv.add(f'<line x1="{pad}" y1="{y:.1f}" x2="{cv.w - pad}" y2="{y:.1f}" stroke="{cv.C["border"]}"/>')
    return cv.para(pad, y + 22, s, 13 if cv.w == DESKTOP_W else 12, cv.w - 2 * pad, 18, mono=True,
                   fill=cv.C["muted"]) + 4


def note(cv: Canvas, y: float, s: str, size=None) -> float:
    size = size or (13 if cv.w == DESKTOP_W else 12)
    return cv.para(cv.pad, y, s, size, cv.w - 2 * cv.pad, size + 6, fill=cv.C["muted"])


def mark(C: dict, attribution: str, x: float, y: float, r: float = 5.0, status: str = "live", bg: str | None = None) -> str:
    """One piece centred at (x, y). Shape and colour = attribution (third-party: cyan circle; ASRP publication: amber
    diamond); fill = link status (filled: the original opens; hollow: not checked yet; crossed: not found)."""
    col = C["accent"] if attribution == "third-party" else C["implemented"]
    if attribution == "third-party":
        shape = lambda fill, extra="": f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"{extra}/>'  # noqa: E731
    else:
        k = r * 1.25
        shape = lambda fill, extra="": (f'<path d="M{x:.1f} {y - k:.1f}L{x + k:.1f} {y:.1f}L{x:.1f} {y + k:.1f}'  # noqa: E731
                                        f'L{x - k:.1f} {y:.1f}Z" fill="{fill}"{extra}/>')
    if status == "live":
        return shape(col)
    out = shape(bg or C["bg"], f' stroke="{col}" stroke-width="1.6"')
    if status == "not-found":
        d = r * 0.62
        out += (f'<path d="M{x - d:.1f} {y - d:.1f}L{x + d:.1f} {y + d:.1f}M{x + d:.1f} {y - d:.1f}L{x - d:.1f} {y + d:.1f}" '
                f'stroke="{C["blocked"]}" stroke-width="1.8"/>')
    return out


def chip(cv: Canvas, x: float, y: float, label: str, col: str, glyph: str | None = None, size: int = 14) -> float:
    """build_visuals.legend_chips(): a 30-unit pill, rx 15, stroke at .65 opacity, glyph inside. Returns its width."""
    wc = text_w(label, size, True) + (44 if glyph else 28)
    cv.add(f'<rect x="{x:.0f}" y="{y:.0f}" width="{wc:.0f}" height="30" rx="15" fill="{cv.C["bg"]}" '
           f'stroke="{col}" stroke-opacity=".65" stroke-width="1.4"/>')
    if glyph:
        cv.add(mark(cv.C, glyph, x + 17, y + 15, 5))
    cv.text(x + (30 if glyph else 14), y + 20, label, size, weight=700, fill=col, maxw=wc - 20)
    return wc


def legend(cv: Canvas, lang: str, y: float) -> float:
    """Attribution shapes and status fills, with words; flows onto as many lines as needed. Returns the next baseline."""
    t, size, x0 = T[lang], 13, cv.pad
    maxw, cx = cv.w - 2 * cv.pad, x0
    items = [("third-party", "live", t["tp"]), ("asrp-publication", "live", t["ap"])] + \
            [("third-party", s, t["status"][s]) for s in ("live", "unverified", "not-found")]
    for i, (a, s, lab) in enumerate(items):
        w = 18 + text_w(lab, size) + 22
        if cx + w > x0 + maxw and cx > x0:
            cx, y = x0, y + 22
        cv.add(mark(cv.C, a, cx + 6, y - 4.5, 5.5, s))
        cv.text(cx + 18, y, lab, size, fill=cv.C["text"] if i < 2 else cv.C["muted"], weight=700 if i < 2 else 400)
        cx += w
    return y + 26


# ------------------------------------------------------------------ hero banner (build_visuals.hero / hero_mobile)
HERO = {
    "en": {"kicker": "ADVANCED SCIENTIFIC RESEARCH PROJECTS · ASRP", "title": "Press Archive", "mark": "ASRP",
           "sub": "Press coverage of ASRP and pieces by ASRP authors, kept for the record",
           "tot": lambda f: f"{f['pieces']} entries · {f['outlets_confirmed']} outlets", "asof": lambda f: f"As of {f['as_of']}",
           "nodate": "no date", "undated": lambda n: f"{n} {'entry' if n == 1 else 'entries'} without a date",
           "lane_tp": "third-party ↑", "lane_ap": "ASRP publication ↓",
           "desc": lambda f, rows, und: (
               f"ASRP Press Archive. As of {f['as_of']} (latest link check recorded in the entries): {f['pieces']} entries from "
               f"{f['outlets_confirmed']} outlets, {f['date_first']} to {f['date_last']}: {f['attribution']['third-party']} third-party pieces "
               f"(cyan circles above the line) and {f['attribution']['asrp-publication']} ASRP publications (amber diamonds below it). "
               "By year, third-party · ASRP publication: " + "; ".join(f"{y}: {a} · {b}" for y, a, b in rows)
               + (f"; no date: {und[0]} · {und[1]}" if sum(und) else "") + ".")},
    "ru": {"kicker": "ПЕРСПЕКТИВНЫЕ НАУЧНО-ИССЛЕДОВАТЕЛЬСКИЕ РАЗРАБОТКИ", "title": "Архив прессы", "mark": "ПНИР",
           "sub": "Материалы прессы об ASRP и публикации авторов ASRP, сохранённые для архива",
           "tot": lambda f: f"записей: {f['pieces']} · изданий: {f['outlets_confirmed']}", "asof": lambda f: f"На {f['as_of']}",
           "nodate": "без даты", "undated": lambda n: f"{n} {plural_ru(n, 'запись', 'записи', 'записей')} без даты",
           "lane_tp": "третьи лица ↑", "lane_ap": "публикации ASRP ↓",
           "desc": lambda f, rows, und: (
               f"Архив прессы ASRP. На {f['as_of']} (последняя проверка ссылок, записанная в записях): записей — {f['pieces']}, "
               f"изданий — {f['outlets_confirmed']}, с {f['date_first']} по {f['date_last']}: материалов третьих лиц — "
               f"{f['attribution']['third-party']} (голубые круги над линией), публикаций ASRP — {f['attribution']['asrp-publication']} "
               "(янтарные ромбы под ней). По годам, третьи лица · публикации ASRP: " + "; ".join(f"{y}: {a} · {b}" for y, a, b in rows)
               + (f"; без даты: {und[0]} · {und[1]}" if sum(und) else "") + ".")},
}


def _years(f):
    ab = f["attribution_by_year"]
    rows = [(y, ab[y]["third-party"], ab[y]["asrp-publication"]) for y in ab if y != "none"]
    und = (ab["none"]["third-party"], ab["none"]["asrp-publication"]) if "none" in ab else (0, 0)
    return rows, und


def _beam(cv, x0, x1, axis_y, slots, pitch, cols, r):
    """One mark per entry: third-party above the axis, ASRP publications below, `cols` per row. Returns (top, bottom, cw)."""
    C = cv.C
    cw = (x1 - x0) / len(slots)
    cv.add(f'<line x1="{x0}" y1="{axis_y:.1f}" x2="{x1}" y2="{axis_y:.1f}" stroke="{C["border"]}" stroke-width="2"/>')
    top = bot = axis_y
    for i, (_, n_tp, n_ap, dashed) in enumerate(slots):
        cx = x0 + cw * (i + .5)
        for a, n, sgn in (("third-party", n_tp, -1), ("asrp-publication", n_ap, 1)):
            for k in range(n):
                rr, cc = divmod(k, cols)
                mx, my = cx + (cc - (cols - 1) / 2) * pitch, axis_y + sgn * (r + 9 + rr * pitch)
                if dashed:
                    cv.add(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{r - .4:.1f}" fill="none" stroke="{C["accent"]}" '
                           f'stroke-width="1.6" stroke-dasharray="2.5 2"/>')
                else:
                    cv.add(mark(C, a, mx, my, r))
                top, bot = min(top, my - r * 1.25), max(bot, my + r * 1.25)
        cv.add(f'<line x1="{cx:.1f}" y1="{axis_y - 4:.1f}" x2="{cx:.1f}" y2="{axis_y + 4:.1f}" stroke="{C["border"]}" stroke-width="2"/>')
    return top, bot, cw


def banner(f: dict, lang: str, w: int) -> str:
    t, rows, und = HERO[lang], *_years(f)
    cv = Canvas(w)
    C = cv.C
    desktop = w == DESKTOP_W
    rows_tp = max([a for _, a, _ in rows] + [und[0]])
    rows_ap = max([b for _, _, b in rows] + [und[1]])
    if desktop:
        slots = [(y, a, b, False) for y, a, b in rows] + ([(None, und[0], und[1], True)] if sum(und) else [])
        x0, x1, pitch, r, lab = 36, 540, 13, 4.6, 13
        lane_y = 44
        axis = lane_y + 12 + math.ceil(rows_tp / 3) * pitch + 4
    else:
        slots = [(y, a, b, False) for y, a, b in rows]
        x0, x1, pitch, r, lab = cv.pad, w - cv.pad, 11, 3.9, 12
        # head first on the phone: mark, kicker, title, subtitle
        cv.text(w - cv.pad, 34, t["mark"], 15, anchor="end", weight=700, fill=C["accent"])
        y = 34
        for ln in wrap(t["kicker"], 13, w - 2 * cv.pad - 60, True):
            cv.text(cv.pad, y, ln, 13, weight=700, fill=C["accent2"], spacing=1.2, maxw=w - 2 * cv.pad - 50)
            y += 19
        cv.text(cv.pad, y + 30, t["title"], 34, weight=700)
        y = cv.para(cv.pad, y + 58, t["sub"], 14, w - 2 * cv.pad, 19, fill=C["muted"])
        lane_y = y + 12
        axis = lane_y + 12 + math.ceil(rows_tp / 3) * pitch + 4
    top, bot, cw = _beam(cv, x0, x1, axis, slots, pitch, 3, r)
    # lane labels sit just above the tallest stack and just below the deepest one
    cv.text(x0, top - 6, t["lane_tp"], lab, weight=700, fill=C["accent"])
    for i, (y_, a, b, _) in enumerate(slots):
        cx = x0 + cw * (i + .5)
        cv.text(cx, bot + 18, str(y_) if y_ else t["nodate"], lab, anchor="middle", weight=700 if y_ else 400, fill=C["text"] if y_ else C["muted"])
        cv.text(cx, bot + 18 + lab + 5, f"{a} · {b}", lab, anchor="middle", fill=C["muted"])
    yb = bot + 18 + 2 * (lab + 5)
    cv.text(x0, yb + 4, t["lane_ap"], lab, weight=700, fill=C["implemented"])
    yb += 4
    if desktop:
        xr = 588
        y = 64
        for ln in wrap(t["kicker"], 14, w - xr - 24 - 70, True):
            cv.text(xr, y, ln, 14, weight=700, fill=C["accent2"], spacing=1.5)
            y += 20
        cv.text(xr, y + 34, t["title"], 44, weight=700)
        y += 64
        y = cv.para(xr, y, t["sub"], 16, w - xr - 28, 21, fill=C["muted"])
        y += 6
        x = xr
        items = [(T[lang]["tp_n"](f["attribution"]["third-party"]), C["accent"], "third-party"),
                 (T[lang]["ap_n"](f["attribution"]["asrp-publication"]), C["implemented"], "asrp-publication"),
                 (t["tot"](f), C["text"], None), (t["asof"](f), C["muted"], None)]
        for label, col, g in items:
            wc = text_w(label, 14, True) + (44 if g else 28)
            if x > xr and x + wc > w - 24:
                x, y = xr, y + 40
            x += chip(cv, x, y, label, col, g) + 10
        cv.text(w - 28, 40, t["mark"], 15, anchor="end", weight=700, fill=C["accent"])
        h = max(340, yb + 26, y + 30 + 26)
    else:
        y = yb + 14
        if sum(und):
            y = cv.para(cv.pad, y + 6, t["undated"](sum(und)), 12, w - 2 * cv.pad, 18, fill=C["muted"]) - 4
        y += 4
        for label, col, g in ((T[lang]["tp_n"](f["attribution"]["third-party"]), C["accent"], "third-party"),
                              (T[lang]["ap_n"](f["attribution"]["asrp-publication"]), C["implemented"], "asrp-publication")):
            chip(cv, cv.pad, y, label, col, g)
            y += 38
        y = cv.para(cv.pad, y + 14, f"{t['tot'](f)} · {t['asof'](f)}", 13, w - 2 * cv.pad, 19, weight=700, fill=C["muted"])
        h = y + 4
    return cv.svg(h, f"ASRP {t['title']}" if lang == "en" else f"{t['title']} ASRP", t["desc"](f, rows, und), lang)


# ------------------------------------------------------------------ outlets x languages (prototype, M5.1)
OL = {
    "en": {"title": "Which outlets the pieces come from, and in which language",
           "sub": "One row per outlet (the site of the original). One mark per piece.",
           "col_outlet": "Outlet", "lang": {"ru": "In Russian", "en": "In English"}, "col_n": "Pieces",
           "col_ap": "ASRP publication", "notfound": "outlet of the original not found",
           "one_each": lambda k: f"One piece each ({k} outlets)", "total": lambda f: (
               f"Third-party {f['attribution']['third-party']} · ASRP publication {f['attribution']['asrp-publication']}"),
           "platform_note": lambda lst: f"Platforms where many authors publish, one row each: {lst}.",
           "mirror_note": "qje.su: the original is read at its mirror phasetoday.com.",
           "short": {"ru": "RU", "en": "EN"}},
    "ru": {"title": "Из каких изданий материалы и на каком языке",
           "sub": "Одна строка — одно издание (сайт оригинала). Одна отметка — один материал.",
           "col_outlet": "Издание", "lang": {"ru": "На русском", "en": "На английском"}, "col_n": "Всего",
           "col_ap": "Публикация ASRP", "notfound": "издание оригинала не найдено",
           "one_each": lambda k: f"По одному материалу ({k} {plural_ru(k, 'издание', 'издания', 'изданий')})", "total": lambda f: (
               f"Третьи лица {f['attribution']['third-party']} · публикация ASRP {f['attribution']['asrp-publication']}"),
           "platform_note": lambda lst: f"Площадки, где публикуется много авторов, — одной строкой каждая: {lst}.",
           "mirror_note": "qje.su: оригинал читается на зеркале phasetoday.com.",
           "short": {"ru": "RU", "en": "EN"}},
}
PLATFORMS = {"habr.com", "youtube.com", "dzen.ru", "linkedin.com", "astanahub.com"}
SAME_NAME = "same-name-check"


def _order(ps):
    return sorted(ps, key=lambda p: (ATTR.index(p["attribution"]), ("live", "unverified", "not-found").index(p["status"]),
                                     p["date"] or "", p["slug"]))


def outlet_groups(f, pieces):
    """[(row, pieces)] in the order of f['by_outlet'] (most pieces first; the not-found row last)."""
    g = {}
    for p in pieces:
        g.setdefault(p["row"] or "not-found", []).append(p)
    order = [r for r in f["by_outlet"] if r != "not-found"] + (["not-found"] if "not-found" in g else [])
    return [(r, _order(g[r])) for r in order]


def outlets(f: dict, pieces: list, lang: str, w: int) -> str:
    t, cv = OL[lang], Canvas(w)
    C = cv.C
    langs = [l for l in ("ru", "en") if any(p["language"] == l for p in pieces)]
    if any(p["language"] not in ("ru", "en") for p in pieces):
        raise LayoutError("a piece language has no column: " + ", ".join(sorted({p["language"] for p in pieces} - {"ru", "en"})))
    groups = outlet_groups(f, pieces)
    sn = {r for r, g in groups if any(SAME_NAME in (p.get("tags") or []) for p in g)}
    name = lambda r: (t["notfound"] if r == "not-found" else r + (" *" if r in sn else ""))  # noqa: E731
    y = header(cv, lang, f, t["title"], t["sub"])
    y = legend(cv, lang, y + 8)
    desc, rowdesc = [T[lang]["asof"](f) + ".", t["sub"]], []
    for r, g in groups:
        bl = {l: sum(p["language"] == l for p in g) for l in langs}
        ap = sum(p["attribution"] == "asrp-publication" for p in g)
        rowdesc.append(f"{name(r)}: {len(g)} (" + ", ".join(f"{t['short'][l]} {bl[l]}" for l in langs if bl[l]) + f"; {t['col_ap']} {ap})")
    desc.append("; ".join(rowdesc) + ".")
    s = 5.2 if w == DESKTOP_W else 4.8
    pitch = 2 * s + 5
    if w == DESKTOP_W:
        xs = {"name": cv.pad + 10, "ru": 330, "en": 600, "n": 830, "ap": cv.w - cv.pad - 10}
        y += 6
        cv.text(xs["name"], y, t["col_outlet"], 13, weight=700, fill=C["muted"])
        for l in langs:
            cv.text(xs[l], y, t["lang"][l], 13, weight=700, fill=C["muted"])
        cv.text(xs["n"], y, t["col_n"], 13, weight=700, fill=C["muted"], anchor="end")
        cv.text(xs["ap"], y, t["col_ap"], 13, weight=700, fill=C["muted"], anchor="end")
        y += 10
        rh = 26
        for i, (r, g) in enumerate(groups):
            bg = C["panel"] if i % 2 == 0 else None
            if bg:
                cv.rect(cv.pad, y, cv.w - 2 * cv.pad, rh, bg, rx=4)
            cv.text(xs["name"], y + 18, name(r), 14, maxw=xs["ru"] - xs["name"] - 12, fill=C["muted"] if r == "not-found" else None)
            for l in langs:
                for j, p in enumerate(q for q in g if q["language"] == l):
                    cv.add(mark(C, p["attribution"], xs[l] + s + j * pitch, y + rh / 2, s, p["status"], bg or C["bg"]))
            ap = sum(p["attribution"] == "asrp-publication" for p in g)
            cv.text(xs["n"], y + 18, str(len(g)), 14, weight=700, anchor="end")
            cv.text(xs["ap"], y + 18, str(ap), 14, anchor="end", weight=700 if ap else 400,
                    fill=C["implemented"] if ap else C["muted"])
            y += rh
        cv.add(f'<line x1="{cv.pad}" y1="{y + 4:.1f}" x2="{cv.w - cv.pad}" y2="{y + 4:.1f}" stroke="{C["border"]}"/>')
        cv.text(xs["n"], y + 24, str(f["pieces"]), 14, weight=700, anchor="end")
        cv.text(xs["ap"], y + 24, str(f["attribution"]["asrp-publication"]), 14, weight=700, anchor="end", fill=C["implemented"])
        cv.text(xs["name"], y + 24, t["total"](f), 14, weight=700)
        y += 52
    else:
        multi = [(r, g) for r, g in groups if len(g) > 1 or r == "not-found"]
        single = [(r, g) for r, g in groups if len(g) == 1 and r != "not-found"]
        rh = 46
        for i, (r, g) in enumerate(multi):
            bg = C["panel"] if i % 2 == 0 else None
            if bg:
                cv.rect(cv.pad - 6, y, cv.w - 2 * cv.pad + 12, rh, bg, rx=4)
            ap = sum(p["attribution"] == "asrp-publication" for p in g)
            right = f"{len(g)}" + (f" · ASRP {ap}" if ap else "")
            cv.text(cv.w - cv.pad, y + 18, right, 12, fill=C["muted"], anchor="end")
            cv.text(cv.pad, y + 18, name(r), 13, weight=700, fill=C["muted"] if r == "not-found" else None,
                    maxw=cv.w - 2 * cv.pad - text_w(right, 12) - 10)
            x = cv.pad
            for l in langs:
                items = [p for p in g if p["language"] == l]
                if not items:
                    continue
                cv.text(x, y + 37, t["short"][l], 12, weight=700, fill=C["muted"])
                x += 24
                for j, p in enumerate(items):
                    cv.add(mark(C, p["attribution"], x + s + j * pitch, y + 33, s, p["status"], bg or C["bg"]))
                x += len(items) * pitch + 14
            y += rh
        y += 24
        cv.text(cv.pad, y, t["one_each"](len(single)), 14, weight=700)
        y += 8
        colw = (cv.w - 2 * cv.pad) / 2
        for i, (r, g) in enumerate(single):
            p = g[0]
            cx, yy = cv.pad + (i % 2) * colw, y + (i // 2) * 24
            cv.add(mark(C, p["attribution"], cx + s, yy + 14, s, p["status"]))
            cv.text(cx + 2 * s + 6, yy + 19, f"{name(r)} · {t['short'][p['language']]}", 12, maxw=colw - 2 * s - 10)
        y += ((len(single) + 1) // 2) * 24 + 24
        y = cv.para(cv.pad, y, t["total"](f), 13, cv.w - 2 * cv.pad, 19, weight=700) + 6
    desc.append(t["total"](f) + ".")
    if sn:
        line = "* " + ", ".join(sorted(sn)) + ": " + T[lang]["same_name"] + "."
        y = note(cv, y, line) + 2
        desc.append(line)
    if any(r == "qje.su" for r, _ in groups):
        y = note(cv, y, t["mirror_note"]) + 2
        desc.append(t["mirror_note"])
    pl = sorted(r for r, _ in groups if r in PLATFORMS)
    if pl:
        line = t["platform_note"](", ".join(pl))
        y = note(cv, y, line) + 2
        desc.append(line)
    y = note(cv, y, T[lang]["opens_note"]) + 2
    desc.append(T[lang]["opens_note"])
    fp = fingerprint([(p["slug"], p["row"], p["language"], p["attribution"], p["status"]) for p in pieces])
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
                                  f"Russian text kept (article.ru.md): {f['full_text']}",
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
                                  f"русский текст сохранён (article.ru.md): {f['full_text']}",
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
    desc = [T[lang]["asof"](f) + "."] + [f"{b[0]}: " + "; ".join(b[1]) + "." for b in boxes]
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
    # the label band: two measured lines (green ✓ only when both are complete)
    at, lab = f["attribution"], f["labels_on_pages"]
    complete = all(lab[a] == at[a] for a in ATTR)
    inner = cv.w - 2 * cv.pad - 32
    lines = [(t["label_h"], 15 if w == DESKTOP_W else 14, 700, C["implemented"]),
             ("✓ " + t["label_tp"](lab["third-party"], at["third-party"]), sz, 700, C["verified"] if complete else C["text"]),
             ("✓ " + t["label_ap"](lab["asrp-publication"], at["asrp-publication"]), sz, 700, C["verified"] if complete else C["text"]),
             (t["label_err"], sz, 400, C["muted"])]
    hh = 20 + sum(len(wrap(s, z, inner, wt >= 600)) * lh + 4 for s, z, wt, _ in lines) + 10
    cv.rect(cv.pad, y, cv.w - 2 * cv.pad, hh, C["panel_hi"], rx=12, stroke=C["implemented"], dash="7 5", sw=1.5)
    yy = y + 30
    for s, z, wt, col in lines:
        yy = cv.para(cv.pad + 16, yy, s, z, inner, lh, weight=wt, fill=col) + 4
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
           "cl": lambda k: [("hold as worded", k["claims_hold"]), ("open: the verifier found only a narrower wording", k["claims_open"])]},
    "ru": {"title": "На чём стоят утверждения прессы",
           "sub": lambda k: f"Выводов: {k['findings']}, записаны по материалам ({k['documents']}) в уголке знаний (knowledge/findings/). Вывод записывает, что говорит материал; это не результат ASRP.",
           "heading": "На что опирается каждый вывод",
           "labels": {"self": "только собственные слова материала", "implicit": "безымянные источники: «учёные говорят»",
                      "named": "названный человек, организация или работа без ссылки", "explicit": "напечатанная ссылка: название, адрес или DOI",
                      "mixed": "смесь перечисленного"},
           "ev_h": "Сила доказательства тех же выводов",
           "ev": lambda ev, hi: [("E0 только заявлено", ev["E0"]), ("E1 есть документ, данных нет", ev["E1"]), ("E2, E3, E4", hi)],
           "cl_h": "Утверждения хаба: о корпусе в целом (knowledge/claims.yaml)",
           "cl": lambda k: [("держатся в этой формулировке", k["claims_hold"]), ("открыты: проверка нашла только более узкую", k["claims_open"])]},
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
    stacked(t["cl_h"], clp, [C["accent"], C["border"]])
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
            out[fmt.format(n="hero-banner", l=lang)] = banner(f, lang, w)
            out[fmt.format(n="outlets-languages", l=lang)] = outlets(f, pieces, lang, w)
            out[fmt.format(n="what-is-kept", l=lang)] = kept(f, lang, w)
            out[fmt.format(n="what-it-rests-on", l=lang)] = rests(f, lang, w)
    for name, svg in icons().items():
        out[f"icons/{name}.svg"] = svg
    return out
