#!/usr/bin/env python3
"""Build the showcase pages of asrp.press: README.md, README.ru.md, guide/*.md, guide/figures/*.svg, guide/counts.json,
archive/*. Port of ASRP_Agents_Hierarchy tools/showcase/build_pages.py.

Old README text is carried over from the base (git blob), never retyped. The base README is bilingual, so each old
line is cut into its English and Russian halves by verify_no_loss.split_text (the same function the gate checks with).
Numbers come from tools/showcase/showcase_facts.py (repository files). Needs PyYAML (through tools/press_data.py).

    python3 tools/showcase/build_pages.py            # write the files
    python3 tools/showcase/build_pages.py --check    # exit 1 if a written file differs from what would be built
"""
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import showcase_facts as F  # noqa: E402
import showcase_svg as S  # noqa: E402
import mobile_pictures as M  # noqa: E402
from verify_no_loss import ARCHIVE, redact, split_text, has_cy  # noqa: E402

ROOT = F.ROOT
GEN = "tools/showcase/build_pages.py"
ARCH = ARCHIVE["README.md"]


def old():
    return old_bytes("README.md").decode("utf-8")


def old_bytes(name):
    """A file as it was at the base commit, with the private-repository links of tools/showcase/redactions.json
    turned into plain text; from its archived copy when the clone lacks the base (shallow clone)."""
    if F.has_base():
        raw = subprocess.run(["git", "-C", str(ROOT), "show", f"{F.base_ref()}:{name}"], capture_output=True, check=True).stdout
        return redact(name, raw)[0]
    return (ROOT / ARCHIVE[name]).read_bytes()


def lines(a, b):
    """Lines a..b (1-based, inclusive) of the base README."""
    return old().split("\n")[a - 1:b]


def half(s, lang):
    en, ru = split_text(s)
    return en if lang == "en" else ru


def carry(a, b, lang):
    """The language half of base README lines a..b, line by line (tables cell by cell)."""
    out, code = [], False
    for line in lines(a, b):
        st = line.strip()
        if st.startswith("```"):
            code = not code
            out.append(line)
            continue
        if code or not st or st == "---" or st.startswith("<") or re.match(r"^\|[-: |]+\|$", st) or st.startswith("[!["):
            out.append(line)
            continue
        if st.startswith("|"):
            cells = []
            for c in st.strip("|").split("|"):
                c = c.strip()
                if c.startswith("ТОО "):  # the organisation's two legal names stay together (contact line as it was)
                    cells.append(c)
                    continue
                en, ru = split_text(c)
                mine, other = (en, ru) if lang == "en" else (ru, en)
                cells.append(mine or (other if not has_cy(other) else other))
            out.append("| " + " | ".join(cells) + " |")
            continue
        h = half(line, lang)
        if h:
            out.append(h)
    # drop blank runs left by lines that belong to the other language
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip("\n")


def heading(line_no, lang, level):
    """An old heading line as a heading of the new page (its language half)."""
    t = re.sub(r"^#+\s+", "", lines(line_no, line_no)[0])
    return "#" * level + " " + half(t, lang)


def fmt_status(s, lang):
    return {"live": ("live", "живая"), "not-found": ("not found", "не найдена"),
            "unverified": ("not checked yet", "ещё не проверена")}[s][0 if lang == "en" else 1]


# ---------------------------------------------------------------------------------------------- figures
def axis(f):
    """First and last year of the time axis, from the data: the axis runs from 1 January of the first year to
    1 January of the year after the last one, so a new piece in a new year widens it."""
    years = [int(y) for y in f["by_year"]]
    return min(years), max(years)


def _frac(date, ax):
    """Position of a date on the axis, 0..1. A year-only date ("2024") sits in the middle of its year."""
    if len(date) == 4:
        date = f"{date}-07-02"
    d = dt.date.fromisoformat(date)
    a, b = dt.date(ax[0], 1, 1), dt.date(ax[1] + 1, 1, 1)
    return (d - a).days / (b - a).days


PHONE_DIR = "phone"  # guide/figures/phone/NAME-mobile.<lang>.svg: portrait twins (tools/showcase/mobile_pictures.py)


def _cluster(xs, gap):
    """[(x_fraction, status)] sorted -> marks placed side by side around their mean date when closer than gap."""
    clusters, out = [], []
    for x, s in xs:
        if clusters and x - clusters[-1][-1][0] < gap:
            clusters[-1].append((x, s))
        else:
            clusters.append([(x, s)])
    for c in clusters:
        mid = sum(x for x, _ in c) / len(c)
        for i, (_, s) in enumerate(c):
            out.append((mid + (i - (len(c) - 1) / 2) * gap, s))
    return out


def figure_svgs(f):
    """Desktop figures NAME.<lang>.svg and their phone twins phone/NAME-mobile.<lang>.svg, from the same data.
    Each SVG's <desc> is the figure's text equivalent; pages fold it under the figure."""
    pieces = F.pieces()
    st = f["status"]
    ax = axis(f)
    order = [r for r in f["by_outlet"] if r != "not-found"] + ["not-found"]
    out = {}
    for lang in ("en", "ru"):
        en = lang == "en"
        rows = [((r if r != "not-found" else ("outlet not confirmed" if en else "издание не подтверждено")), f["by_outlet"][r]) for r in order]
        marks, pmarks = [], []
        gap = 0.021  # one mark width on the desktop time axis; pieces closer than this sit side by side around their mean date
        pgap = 0.036  # the same on the phone strip (412 units wide, marks of radius 6)
        for ri, row in enumerate(order):
            xs = sorted((_frac(p["date"], ax), p["status"]) for p in pieces if (p["row"] or "not-found") == row and p["date"])
            marks += [(ri, x, s) for x, s in _cluster(xs, gap)]
            pmarks += [(ri, x, s) for x, s in _cluster(xs, pgap)]
        years = [(str(y), _frac(f"{y}-01-01", ax)) for y in range(ax[0], ax[1] + 2)]
        yc = [((f"{n} in {y}" if en else f"{n} в {y}"), _frac(f"{y}-07-02", ax)) for y, n in f["by_year"].items()]
        legend = [("live", (f"live: page opened at check ({st['live']})" if en else f"жива: открылась при проверке ({st['live']})")),
                  ("not-found", (f"original not found ({st['not-found']})" if en else f"оригинал не найден ({st['not-found']})")),
                  ("unverified", (f"not checked yet ({st['unverified']})" if en else f"ещё не проверена ({st['unverified']})"))]
        title = "Who wrote about ASRP, and is the link still alive" if en else "Кто писал об ASRP и жива ли ссылка"
        sub = (f"As of {f['as_of']}: {f['pieces']} entries, {f['date_first']} to {f['date_last']}. One mark is one piece; one row is one outlet." if en else
               f"На {f['as_of']}: записей {f['pieces']}, с {f['date_first']} по {f['date_last']}. Одна отметка — один материал, одна строка — одно издание.")
        foot = (["Row: the outlet's domain, from the outlet name or the original link. Marks a few days apart sit side by side."] if en else
                ["Строка — домен издания по его названию или ссылке на оригинал. Отметки с разницей в несколько дней стоят рядом."])
        if f["year_only"]:
            foot.append(f"The source gives only the year for {len(f['year_only'])} pieces; their marks sit in the middle of the year." if en else
                        f"Для материалов ({len(f['year_only'])}) источник даёт только год; их отметки стоят в середине года.")
        if f["undated"]:
            foot.append(f"No date recorded, so not on the time axis but counted in its row: {', '.join(f['undated'])}." if en else
                        f"Дата не записана, поэтому нет на оси времени, но учтено в строке: {', '.join(f['undated'])}.")
        foot.append("Source: press-mentions/*/meta.yaml (date, outlet, original_source_url, status). Built by " + GEN + "." if en else
                    "Источник: press-mentions/*/meta.yaml (date, outlet, original_source_url, status). Собрано " + GEN + ".")
        per_outlet = ", ".join(f"{label} {n}" for label, n in rows)
        per_year = ", ".join(f"{y} {n}" for y, n in f["by_year"].items()) + (
            (f", no date {len(f['undated'])}" if en else f", без даты {len(f['undated'])}") if f["undated"] else "")
        desc = (f"{sub} Each mark sits on the piece's date; its shape gives the link status. Pieces per outlet: {per_outlet}. "
                f"Pieces per year: {per_year}. Link to the original: {'; '.join(w for _, w in legend)}." if en else
                f"{sub} Отметка стоит на дате материала, её форма — состояние ссылки. Материалов по изданиям: {per_outlet}. "
                f"Материалов по годам: {per_year}. Ссылка на оригинал: {'; '.join(w for _, w in legend)}.")
        out[f"clippings-wall.{lang}.svg"] = S.wall(title, sub, rows, marks, years, yc, legend, foot, desc)
        out[f"{PHONE_DIR}/clippings-wall-mobile.{lang}.svg"] = S.wall_phone(
            title, sub, rows, pmarks, years, list(f["by_year"].items()), legend, foot, desc,
            "Pieces per year" if en else "Материалов по годам")
        n = f["pieces"]
        k = f["k"]
        no_img = n - f["pieces_with_images"]
        bars = [
            (("Link to the original" if en else "Ссылка на оригинал"),
             [(st["live"], "green", str(st["live"])), (st["not-found"], "rose", str(st["not-found"])), (st["unverified"], "amber", str(st["unverified"]))],
             (f"{st['live']} live · {st['not-found']} not found · {st['unverified']} not checked yet" if en else
              f"{st['live']} жива · {st['not-found']} не найдена · {st['unverified']} ещё не проверена")),
            (("Text in the archive" if en else "Текст в архиве"),
             [(f["full_text"], "green", str(f["full_text"])), (f["metadata_only"], "grey", str(f["metadata_only"]))],
             (f"{f['full_text']} Russian text kept · {f['metadata_only']} metadata and link only" if en else
              f"{f['full_text']} русский текст сохранён · {f['metadata_only']} только метаданные и ссылка")),
            (("Machine translations to EN, ES, DE" if en else "Машинные переводы на EN, ES, DE"),
             [(f["translated_en_es_de"], "teal", str(f["translated_en_es_de"])), (f["russian_only"], "amber", str(f["russian_only"])), (f["metadata_only"], "grey", str(f["metadata_only"]))],
             (f"{f['translated_en_es_de']} translated · {f['russian_only']} Russian only · {f['metadata_only']} no text" if en else
              f"{f['translated_en_es_de']} переведено · {f['russian_only']} только русский · {f['metadata_only']} нет текста")),
            (("Images from the original page" if en else "Изображения со страницы оригинала"),
             [(f["pieces_with_images"], "violet", str(f["pieces_with_images"])), (no_img, "grey", str(no_img))],
             (f"{f['pieces_with_images']} with images · {no_img} without · {f['images']} images in all" if en else
              f"{f['pieces_with_images']} с изображениями · {no_img} без изображений · всего изображений: {f['images']}")),
            (("Record in the knowledge corner" if en else "Запись в уголке знаний"),
             [(k["documents"], "navy", str(k["documents"])), (k["pieces_without_record"], "grey", str(k["pieces_without_record"]))],
             (f"{k['documents']} record · {k['pieces_without_record']} no text to read" if en else
              f"{k['documents']} есть запись · {k['pieces_without_record']} нет текста для разбора")),
        ]
        title = "What the archive keeps of each piece" if en else "Что архив хранит о каждом материале"
        sub = (f"As of {f['as_of']}: each bar is all {n} entries. Numbers are pieces unless marked." if en else
               f"На {f['as_of']}: каждая полоса — все записи ({n}). Числа — материалы, если не сказано иное.")
        foot = (["Source: the files present in each press-mentions/<piece>/ folder and knowledge/documents/. Built by " + GEN + "."] if en else
                ["Источник: файлы в каждой папке press-mentions/<материал>/ и knowledge/documents/. Собрано " + GEN + "."])
        desc = sub + " " + " ".join(f"{h}: {c.replace(' · ', ', ')}." for h, _, c in bars)
        out[f"what-is-kept.{lang}.svg"] = S.stacked(title, sub, bars, foot, desc)
        out[f"{PHONE_DIR}/what-is-kept-mobile.{lang}.svg"] = S.stacked_phone(title, sub, bars, foot, desc)
        ro = k["rests_on"]
        labels = {"self": ("the piece's own words only", "только собственные слова материала"),
                  "implicit": ("unnamed sources: “scientists say”", "безымянные источники: «учёные говорят»"),
                  "named": ("a named person, body or work, no reference", "названный человек, организация или работа без ссылки"),
                  "explicit": ("a printed reference: title, link or DOI", "напечатанная ссылка: название, адрес или DOI"),
                  "mixed": ("a mix of the above", "смесь перечисленного")}
        rows2 = [(labels.get(key, (key, key))[0 if en else 1], v) for key, v in ro.items()]
        ev = k["evidence_level"]
        hi = ev["E2"] + ev["E3"] + ev["E4"]
        blocks = [
            (("Strength of evidence of the same findings" if en else "Сила доказательства тех же выводов"),
             [(ev["E0"], "rose", str(ev["E0"])), (ev["E1"], "amber", str(ev["E1"]))] + ([(hi, "green", str(hi))] if hi else []),
             (f"E0 only claimed: {ev['E0']} · E1 a document, no data shown: {ev['E1']} · E2, E3, E4: {hi}" if en else
              f"E0 только заявлено: {ev['E0']} · E1 есть документ, данных нет: {ev['E1']} · E2, E3, E4: {hi}")),
            (("Hub claims: statements about the whole corpus (knowledge/claims.yaml)" if en else
              "Утверждения хаба: о корпусе в целом (knowledge/claims.yaml)"),
             [(k["claims_hold"], "green", str(k["claims_hold"])), (k["claims_open"], "amber", str(k["claims_open"]))],
             (f"{k['claims_hold']} hold as worded · {k['claims_open']} open: the verifier found only a narrower wording" if en else
              f"{k['claims_hold']} держатся в этой формулировке · {k['claims_open']} открыты: проверка нашла только более узкую")),
        ]
        title = "What the press statements rest on" if en else "На чём стоят утверждения прессы"
        sub = (f"{k['findings']} findings recorded from {k['documents']} pieces in the knowledge corner (knowledge/findings/)." if en else
               f"Выводов: {k['findings']}, записаны по материалам ({k['documents']}) в уголке знаний (knowledge/findings/).")
        heading = "What each finding rests on" if en else "На что опирается каждый вывод"
        foot = (["A finding records what a piece says; it is not an ASRP result. Built by " + GEN + "."] if en else
                ["Вывод записывает, что говорит материал; это не результат ASRP. Собрано " + GEN + "."])
        desc = (f"{sub} {heading}: " + "; ".join(f"{label} {v}" for label, v in rows2) + ". "
                + " ".join(f"{h}: {c.replace(' · ', ', ')}." for h, _, c in blocks))
        out[f"what-it-rests-on.{lang}.svg"] = S.ranked(title, sub, heading, rows2, "navy", blocks, foot, desc)
        out[f"{PHONE_DIR}/what-it-rests-on-mobile.{lang}.svg"] = S.ranked_phone(title, sub, heading, rows2, "navy", blocks, foot, desc)
    return out


# ---------------------------------------------------------------------------------------------- README
REPO = "ASRP_ASRP.press_Documents"
ORG_URL = "https://github.com/AdvancedScientificResearchProjects"
NAV = {
    "en": [("What it is", "what-it-is"), ("Find a piece", "find-a-piece"), ("Status", "status"), ("Check a claim", "check-a-claim"),
           ("Structure", "structure"), ("Security", "security"), ("ASRP ecosystem", "asrp-ecosystem"), ("Licence", "licence"), ("Contact", "contact"),
           ("How this page is built", "how-this-page-is-built"), ("Navigation index", "navigation-index")],
    "ru": [("Что это", "что-это"), ("Найти материал", "найти-материал"), ("Состояние", "состояние"), ("Проверить утверждение", "проверить-утверждение"),
           ("Структура", "структура"), ("Безопасность", "безопасность"), ("Экосистема ASRP", "экосистема-asrp"), ("Лицензия", "лицензия"), ("Контакты", "контакты"),
           ("Как собрана эта страница", "как-собрана-эта-страница"), ("Навигационный индекс", "навигационный-индекс")],
}
# Anchors of the previous README (GitHub heading ids), kept on both pages so old links still land in the right section.
LEGACY = {
    "top": ["asrp-press-archive", "архив-прессы-asrp"],
    "what": ["overview--обзор", "english", "русский"],
    "find": ["press-mentions-registry--реестр-упоминаний-прессы"],
    "status": ["status-breakdown--разбивка-по-статусам"],
    "structure": ["structure--структура"],
    "security": ["security--безопасность", "data-classification--классификация-данных"],
    "ecosystem": ["asrp-ecosystem--экосистема-asrp", "related-repositories--связанные-репозитории"],
    "patents": ["patent-portfolio--патентный-портфель"],
    "contact": ["contact--контакты", "corporate-contact--корпоративные-контакты"],
    "nav": ["quick-navigation--быстрая-навигация", "navigation-index--навигационный-индекс"],
}
# Patent applications related to ASRP research. Wording and numbers follow the company's fact records (kazpatent,
# drift-patent, axionetic-patent, body-food-system); product names are proper names and are never translated.
KAZ = "https://github.com/denisbanchenko/Kazpatent_"
PATENTS = [
    ("Fractal Biomedical System", "KZ 2025/1095.1", "KZ 2025/1095.1", KAZ + "Fractal_Biomedical_System_Patent"),
    ("ASRP.art", "KZ 2025/0592.1", "KZ 2025/0592.1", KAZ + "Axionetic_Sensing_Reactions_Platform_in_Art_Patent"),
    ("ASRP.drift", "KZ 2026/0347.1 (413554 was its incoming number)", "KZ 2026/0347.1 (413554 — её входящий номер)",
     KAZ + "Advanced_Synchro_Resonance_Platform_For_Deep_Resonant_Patent"),
    ("GFS", "KZ 2025/1096.1", "KZ 2025/1096.1", KAZ + "Global_Forecasting_System_Patent"),
    ("Biophotonic Neurodiagnostic", "KZ 2025/1097.1", "KZ 2025/1097.1", KAZ + "Biophotonic_Neurodiagnostic_System_Patent"),
    ("Inspira-X", "KZ 2025/0914.1", "KZ 2025/0914.1", KAZ + "Inspira-X_Respiratory_Analysis_Patent"),
    ("Body Food System", "no patent application documented; US Copyright registration TXu002116250, a copyright record, not a patent",
     "заявка на патент документами не подтверждена; регистрация US Copyright TXu002116250 — запись об авторском праве, не патент", None),
]


def anchor(a):
    return f'<a id="{a}"></a>'


def anchors(key):
    return "".join(anchor(a) for a in LEGACY[key])


def build_readme(lang, f):
    en = lang == "en"
    st, k = f["status"], f["k"]
    sfx = "" if en else ".ru"
    T = [t for t, _ in NAV[lang]]
    p = []
    p += ["# ASRP press archive" if en else "# Архив прессы ASRP", "", anchors("top"), ""]
    p += ["English · [Русский](README.ru.md)" if en else "[English](README.md) · Русский", ""]
    p.append(f"> **Passport:** `{REPO}` · status `active` · classification `PUBLIC` · machine-readable: [`metadata.yaml`](./metadata.yaml)" if en else
             f"> **Паспорт:** `{REPO}` · статус `active` · классификация `PUBLIC` · машиночитаемо: [`metadata.yaml`](./metadata.yaml)")
    p.append("")
    p.append("**Archive of press coverage of ASRP (Advanced Scientific Research Projects) and of publications by ASRP authors, kept for the record.**" if en else
             "**Архив прессы об ASRP (Advanced Scientific Research Projects) и публикаций авторов ASRP, хранимых для архива.**")
    p.append("")
    p.append("> **Third-party material, kept for the record.** Pieces by other outlets are kept as the outlet wrote them: where a piece states a fact about ASRP wrongly, its text is not corrected. Rights in each third-party piece stay with its outlet and author." if en else
             "> **Материал третьего лица, приводится для архива.** Материалы других изданий хранятся так, как их написало издание: если материал неверно излагает факт об ASRP, его текст не исправляется. Права на каждый сторонний материал остаются у издания и автора.")
    p.append("")
    p += ['<div align="center">', "",
          f"[![ASRP](https://img.shields.io/badge/ASRP-Research-blue)]({ORG_URL})",
          "![Language](https://img.shields.io/badge/Language-EN%2F%2FRU-brightgreen)",
          "![Mode](https://img.shields.io/badge/Mode-Hub-informational)",
          "![Status](https://img.shields.io/badge/Status-Active-success)", "", "</div>", "", "---", ""]
    nav = " · ".join(f"[{t}](#{a})" for t, a in NAV[lang])
    p.append(("**Navigate:** " if en else "**Навигация:** ") + nav)
    p.append("")
    if en:
        p.append(f"**Guide:** [Catalog of all {f['pieces']} entries](guide/CATALOG.md) · [Figures](guide/FIGURES.md) · [Knowledge views](guide/knowledge/README.md) · [Previous README (archive)]({ARCH})")
    else:
        p.append(f"**Путеводитель:** [Каталог всех записей ({f['pieces']})](guide/CATALOG.ru.md) · [Рисунки](guide/FIGURES.ru.md) · [Виды уголка знаний](guide/knowledge/README.ru.md) · [Прежний README (архив)]({ARCH})")
    p.append("")

    # -- what it is
    p += [f"## {T[0]}", "", anchors("what"), ""]
    yo, ud = len(f["year_only"]), len(f["undated"])
    if en:
        p.append(f"As of {f['as_of']} (the latest link check recorded in the entries) the archive holds **{f['pieces']}** entries dated {f['date_first']} to {f['date_last']}"
                 + (f" ({yo} give only the year, {ud} has no date)" if (yo or ud) else "")
                 + f": press pieces that name ASRP, its people or its research (lucid dreaming, sleep science, neurotechnology), from {f['outlets_confirmed']} outlets; for {st['not-found']} pieces the original outlet was not found. "
                 f"{f['initiated_by_asrp']} entries are ASRP's own columns, interviews and posts (`attribution: asrp-publication`). The archive holds other people's words, not ASRP results. Every number on this page is computed from the files by `{GEN}`.")
        p.append("")
        p.append("**Why it exists.** Press links rot: outlets restructure, articles are taken down, sites disappear. Each entry keeps the piece's metadata, a link to the original and, where the archive has it, the text, whether or not the original still loads. "
                 "The Russian texts of the first entries come from the database of ASRP's own site asrp.media (2026-07-09); the original links were checked by a web search on 2026-07-10 and by later passes, dated in each entry's `meta.yaml`. "
                 "The English, Spanish and German texts are machine translations. The archive is plain Markdown and YAML, for people and for AI agents. It is not an experimental study: it has no protocols and no results.")
    else:
        p.append(f"На {f['as_of']} (последняя проверка ссылок, записанная в записях) в архиве **{f['pieces']}** записей с датами с {f['date_first']} по {f['date_last']}"
                 + (f" (у {yo} указан только год, у {ud} даты нет)" if (yo or ud) else "")
                 + f": материалы прессы, где названы ASRP, её люди или её исследования (осознанные сновидения, сомнология, нейротехнологии), из изданий ({f['outlets_confirmed']}); для {st['not-found']} материалов оригинальное издание не найдено. "
                 f"Записей, которые являются собственными колонками, интервью и постами ASRP (`attribution: asrp-publication`): {f['initiated_by_asrp']}. Здесь чужие слова, а не результаты ASRP. Каждое число на этой странице вычислено по файлам скриптом `{GEN}`.")
        p.append("")
        p.append("**Зачем этот архив.** Ссылки в прессе гниют: издания перестраиваются, статьи снимают, сайты исчезают. Каждая запись хранит метаданные материала, ссылку на оригинал и, если он есть в архиве, текст — независимо от того, открывается ли оригинал. "
                 "Русские тексты первых записей взяты из базы данных собственного сайта ASRP asrp.media (2026-07-09); ссылки на оригиналы проверены веб-поиском 2026-07-10 и последующими проходами, их даты — в `meta.yaml` каждой записи. "
                 "Тексты на английском, испанском и немецком — машинные переводы. Архив — это обычные Markdown и YAML, для людей и для ИИ-агентов. Это не экспериментальное исследование: протоколов и результатов здесь нет.")
    p.append("")
    p.append(f"![{'Every piece on its date and outlet' if en else 'Каждый материал на своей дате и в своём издании'}](guide/figures/clippings-wall.{lang}.svg)")
    p.append("")

    # -- find a piece
    p += [f"## {T[1]}", "", anchors("find"), ""]
    if en:
        p.append(f"- [guide/CATALOG.md](guide/CATALOG.md): all {f['pieces']} entries by date, with outlet, link status and what the archive keeps; built from each entry's `meta.yaml`.")
        p.append(f"- [`press-mentions/README.md`](press-mentions/README.md): the registry, kept by hand; {f['registered']} entries are listed in its machine-readable twin [`press-mentions/meta.yaml`](press-mentions/meta.yaml). The checked status of each piece is in the piece's own `meta.yaml`.")
        p.append("- [`press-mentions/`](press-mentions/): one folder per entry. [`press-mentions/index.json`](press-mentions/index.json): machine index written by `scripts/build-index.mjs`; [`metadata.yaml`](metadata.yaml): the repository passport.")
        p.append(f"- [`data/press.jsonld`](data/press.jsonld): schema.org JSON-LD (Dataset and ItemList of all {f['pieces']} entries), written by `tools/build_jsonld.py`.")
    else:
        p.append(f"- [guide/CATALOG.ru.md](guide/CATALOG.ru.md): все записи ({f['pieces']}) по датам, с изданием, состоянием ссылки и тем, что хранит архив; собрано из `meta.yaml` каждой записи.")
        p.append(f"- [`press-mentions/README.md`](press-mentions/README.md): реестр, который ведётся вручную; в его машиночитаемом двойнике [`press-mentions/meta.yaml`](press-mentions/meta.yaml) записей: {f['registered']}. Проверенное состояние каждого материала — в его собственном `meta.yaml`.")
        p.append("- [`press-mentions/`](press-mentions/): по папке на запись. [`press-mentions/index.json`](press-mentions/index.json): машинный индекс, его пишет `scripts/build-index.mjs`; [`metadata.yaml`](metadata.yaml): паспорт репозитория.")
        p.append(f"- [`data/press.jsonld`](data/press.jsonld): JSON-LD schema.org (Dataset и ItemList всех записей, {f['pieces']}), его пишет `tools/build_jsonld.py`.")
    p.append("")

    # -- status
    p += [f"## {T[2]}", "", anchors("status"), ""]
    p.append(status_table(f, lang))
    p.append("")
    p.append(f"![{'What the archive keeps of each piece' if en else 'Что архив хранит о каждом материале'}](guide/figures/what-is-kept.{lang}.svg)")
    p.append("")

    # -- check a claim
    p += [f"## {T[3]}", ""]
    if en:
        p.append("The knowledge corner (`knowledge/`) reads the pieces as a body: what each one states, what the statement rests on, and which statements about the whole corpus hold. A finding records what a piece says; it is not an ASRP result and not a verified fact.")
    else:
        p.append("Уголок знаний (`knowledge/`) читает материалы как целое: что утверждает каждый, на что опирается утверждение и какие утверждения о корпусе в целом держатся. Вывод записывает, что говорит материал; это не результат ASRP и не проверенный факт.")
    p.append("")
    p.append(knowledge_table(f, lang))
    p.append("")
    p.append(f"![{'What the press statements rest on' if en else 'На чём стоят утверждения прессы'}](guide/figures/what-it-rests-on.{lang}.svg)")
    p.append("")
    if en:
        p.append("Views per piece and per claim: [guide/knowledge/README.md](guide/knowledge/README.md) (built by `tools/build_knowledge_views.py`). Records: [`knowledge/README.md`](knowledge/README.md), [`knowledge/hub.md`](knowledge/hub.md), [`knowledge/claims.yaml`](knowledge/claims.yaml).")
    else:
        p.append("Виды по материалам и утверждениям: [guide/knowledge/README.ru.md](guide/knowledge/README.ru.md) (собирает `tools/build_knowledge_views.py`). Записи: [`knowledge/README.md`](knowledge/README.md), [`knowledge/hub.md`](knowledge/hub.md), [`knowledge/claims.yaml`](knowledge/claims.yaml).")
    p.append("")

    # -- structure
    p += [f"## {T[4]}", "", anchors("structure"), ""]
    c = (f["pieces"], f["full_text"], f["translated_en_es_de"], f["pieces_with_images"], f["images"])
    if en:
        tree = [f"{REPO}/",
                "├── README.md, README.ru.md      # this page and its Russian twin (generated)",
                "├── metadata.yaml                # repository passport (generated)",
                "├── data/press.jsonld            # schema.org JSON-LD (generated)",
                "├── press-mentions/",
                "│   ├── README.md, meta.yaml     # the registry, kept by hand",
                "│   ├── index.json               # machine index (scripts/build-index.mjs)",
                f"│   └── <slug>/                  # one folder per entry: {c[0]}",
                "│       ├── README.md, meta.yaml # summary and structured metadata",
                f"│       ├── article.ru.md        # Russian text: {c[1]} entries",
                f"│       ├── article.en|es|de.md  # machine translations: {c[2]} entries",
                f"│       └── images/image-NN/     # photo + meta.yaml (AI-written description): {c[4]} images, {c[3]} entries",
                "├── knowledge/                   # knowledge corner: what the pieces claim and what it rests on",
                "├── guide/                       # catalog, figures, knowledge views (generated)",
                "├── tools/, tests/               # generators and checks",
                "└── archive/                     # previous README and passport (private links redacted)"]
        after = "Images were downloaded from the source articles; each has a `meta.yaml` with an AI-written description."
    else:
        tree = [f"{REPO}/",
                "├── README.md, README.ru.md      # эта страница и её английский двойник (генерируются)",
                "├── metadata.yaml                # паспорт репозитория (генерируется)",
                "├── data/press.jsonld            # JSON-LD schema.org (генерируется)",
                "├── press-mentions/",
                "│   ├── README.md, meta.yaml     # реестр, ведётся вручную",
                "│   ├── index.json               # машинный индекс (scripts/build-index.mjs)",
                f"│   └── <slug>/                  # по папке на запись: {c[0]}",
                "│       ├── README.md, meta.yaml # краткое описание и структурированные метаданные",
                f"│       ├── article.ru.md        # русский текст: записей {c[1]}",
                f"│       ├── article.en|es|de.md  # машинные переводы: записей {c[2]}",
                f"│       └── images/image-NN/     # фото + meta.yaml (описание написано ИИ): изображений {c[4]}, записей {c[3]}",
                "├── knowledge/                   # уголок знаний: что утверждают материалы и на что это опирается",
                "├── guide/                       # каталог, рисунки, виды уголка знаний (генерируются)",
                "├── tools/, tests/               # генераторы и проверки",
                "└── archive/                     # прежние README и паспорт (ссылки на закрытые репозитории убраны)"]
        after = "Изображения скачаны со страниц статей-источников; у каждого есть `meta.yaml` с описанием, написанным ИИ."
    p += ["```"] + tree + ["```", "", after, ""]

    # -- security
    p += [f"## {T[5]}", "", anchors("security"), ""]
    p.append(heading(118, lang, 3))
    p.append("")
    p.append(carry(120, 125, lang))
    p.append("")
    p.append("> **Note:** All content in this archive is **PUBLIC**: it reproduces press that was already published, and pieces ASRP published itself. No private personal contact information of journalists or sources is stored beyond public bylines." if en else
             "> **Примечание:** всё содержимое этого архива относится к уровню **ПУБЛИЧНЫЙ**: он воспроизводит уже опубликованную прессу и материалы, которые опубликовала сама ASRP. Частная контактная информация журналистов или источников не хранится сверх публичных подписей авторов.")
    p.append("")
    p.append(f"Removal requests and reports: [SECURITY{sfx}.md](SECURITY{sfx}.md)." if en else f"Запросы на удаление и сообщения: [SECURITY{sfx}.md](SECURITY{sfx}.md).")
    p.append("")

    # -- ecosystem
    p += [f"## {T[6]}", "", anchors("ecosystem"), ""]
    p += [heading(136, lang, 3), ""]
    rel = [(REPO, "Press archive (this repository)", "Архив прессы (этот репозиторий)"),
           ("ASRP_UAP_Reverse_Engineering_Study", "UAP research hub", "Хаб исследований НАЯ"),
           ("ASRP_Hyperbolic_Field_Agricultural_Study", "Hyperbolic-field plant and seed study", "Исследование влияния гиперболических полей на растения и семена")]
    p += [f"- [{r}]({ORG_URL}/{r}): {a if en else b}" for r, a, b in rel]  # a list: the long names do not fit a phone table
    p.append("")
    p.append(f"Related: [ASRP Research Hub]({ORG_URL}/ASRP_Research_Hub), the registry of ASRP studies. Its JSON-LD and [`data/press.jsonld`](data/press.jsonld) name ASRP by the same ROR id, so the two graphs join." if en else
             f"Связанный репозиторий: [ASRP Research Hub]({ORG_URL}/ASRP_Research_Hub), реестр исследований ASRP. Его JSON-LD и [`data/press.jsonld`](data/press.jsonld) называют ASRP одним и тем же ROR-идентификатором, поэтому графы связываются.")
    p.append("")
    p.append("Other ASRP repositories (research studies, hubs, knowledge bases) exist within the organization; those that are private are not listed here. No private repository is implied to be open." if en else
             "Внутри организации есть и другие репозитории ASRP (исследования, хабы, базы знаний); приватные здесь не перечислены. Ни один приватный репозиторий не выдаётся за открытый.")
    p.append("")
    p += ["### Patent applications" if en else "### Патентные заявки", "", anchors("patents"), ""]
    p.append("This press archive is not the subject of any patent application: it is a record of media coverage. The table lists patent applications related to ASRP research, for cross-reference only. The applicants are individuals (the inventors); no assignment to an ASRP company is documented." if en else
             "Этот архив прессы не является предметом патентной заявки: это запись освещения в СМИ. В таблице — патентные заявки, связанные с исследованиями ASRP, только для перекрёстной ссылки. Заявители — физические лица (изобретатели); передача прав компании ASRP документами не оформлена.")
    p.append("")
    p += ["| Subject | Application · repository of the applicant |" if en else "| Предмет | Заявка · репозиторий заявителя |", "|---|---|"]
    for name, a_en, a_ru, url in PATENTS:
        a = a_en if en else a_ru
        link = f"<br>[{'View' if en else 'Просмотр'}]({url})" if url else ""
        p.append(f"| **{name}** | {a}{link} |")
    p.append("")
    p.append("Status (Kazpatent cabinet snapshot of 2026-07-14): applications at examination stages; no grant is documented. The international application PCT/KZ2026/000010 (ASRP.art) has been deemed withdrawn since 2026-05-12. The reply deadline on the ASRP.drift application passed on 2026-08-18; its current status is not confirmed." if en else
             "Состояние (снимок кабинета Казпатента на 2026-07-14): заявки на стадиях экспертизы; выдача патента ни по одной не подтверждена. Международная заявка PCT/KZ2026/000010 (ASRP.art) считается изъятой с 2026-05-12. Срок ответа по заявке ASRP.drift истёк 2026-08-18; её текущее состояние не подтверждено.")
    p.append("")

    # -- licence (files: LICENSE, LICENSE-code; NOTICE.md and the per-entry labels are written by tools/attribution.py)
    at = f["attribution"]
    p += [f"## {T[7]}", ""]
    if en:
        p.append("ASRP's own texts, metadata, indexes and README files are licensed under [CC BY 4.0](LICENSE); the code (`scripts/`, `tools/`, `tests/`) under [MIT](LICENSE-code). "
                 f"Third-party press material is not licensed by ASRP: rights stay with each author and outlet. [NOTICE.md](NOTICE.md) lists the {at['third-party']} third-party entries and the {at['asrp-publication']} ASRP publications. "
                 "Each entry page and each article file opens with its label, “Third-party material, kept for the record” or “ASRP publication”, with outlet, author where recorded, date, original link and archived copy where recorded; every machine translation is labelled as such. "
                 "Copyright (c) 2021-2026 Advanced Scientific Research Projects LLC. Rights holders: write to info@asrp.tech (see NOTICE.md).")
    else:
        p.append("Собственные тексты ASRP, метаданные, индексы и README распространяются по лицензии [CC BY 4.0](LICENSE); код (`scripts/`, `tools/`, `tests/`) — по лицензии [MIT](LICENSE-code). "
                 f"Материалы третьих лиц ASRP не лицензирует: права остаются у авторов и изданий. В [NOTICE.md](NOTICE.md) перечислены записи третьих лиц ({at['third-party']}) и публикации ASRP ({at['asrp-publication']}). "
                 "Страница каждой записи и каждый файл статьи начинаются с метки «Материал третьего лица, приводится для архива» или «Публикация ASRP», с изданием, автором (если записан), датой, ссылкой на оригинал и архивной копией (если записана); каждый машинный перевод помечен. "
                 "Авторские права (c) 2021-2026 принадлежат Advanced Scientific Research Projects LLC. Правообладателям: пишите на info@asrp.tech (см. NOTICE.md).")
    p.append("")

    # -- contact
    p += [f"## {T[8]}", "", anchors("contact"), ""]
    p += ["### Corporate contact" if en else "### Корпоративные контакты", ""]
    p += ["| Field | Value |" if en else "| Поле | Значение |", "|---|---|"]
    if en:
        p += ["| **Organization** | Advanced Scientific Research Projects LLC (Florida, USA) |",
              "| **Address for patent correspondence** | ТОО «Перспективные научно-исследовательские разработки» (a limited liability partnership in the Republic of Kazakhstan) |"]
    else:
        p += ["| **Организация** | Advanced Scientific Research Projects LLC (штат Флорида, США) |",
              "| **Адрес для патентной корреспонденции** | ТОО «Перспективные научно-исследовательские разработки» (Республика Казахстан) |"]
    p.append(carry(185, 186, lang))
    p.append("")
    p.append(carry(188, 194, lang))
    p.append("")
    p.append(f"**{'Last updated' if en else 'Последнее обновление'}:** {f['as_of']}")
    p.append("")

    # -- how built
    p += [f"## {T[9]}", ""]
    if en:
        p.append(f"This page, its Russian twin, `metadata.yaml`, `guide/` and the figures are generated by `{GEN}` from the repository files; do not edit them by hand. "
                 f"`python3 -I tools/showcase/verify_no_loss.py` checks this layer against its base commit `{F.BASE_SHORT}` (main before the layer): every other file outside the content folders `press-mentions/` and `knowledge/` is byte-identical; "
                 "the previous README and passport are archived byte for byte in [`archive/`](archive/), except that links to private repositories are plain text (listed in `tools/showcase/redactions.json`); every link, every anchor and every English or Russian half of each old line is present on this page or its Russian twin, or is waived with a reason in `tools/showcase/waivers.json`. "
                 "New entries in the content folders do not trip the check. Build: `python3 tools/showcase/build_pages.py` and `python3 tools/build_knowledge_views.py`. Tests: `python3 -m unittest discover -s tests/showcase`. "
                 "On a phone each figure shows its portrait twin and a folded text description (`tools/showcase/mobile_pictures.py`); what to check by hand: [guide/qa/PHONE_CHECK.md](guide/qa/PHONE_CHECK.md).")
    else:
        p.append(f"Эту страницу, её английский двойник, `metadata.yaml`, `guide/` и рисунки собирает `{GEN}` из файлов репозитория; вручную их не правят. "
                 f"`python3 -I tools/showcase/verify_no_loss.py` проверяет этот слой относительно базового коммита `{F.BASE_SHORT}` (main до слоя): все прочие файлы вне папок содержимого `press-mentions/` и `knowledge/` совпадают побайтно; "
                 "прежние README и паспорт лежат в [`archive/`](archive/) без изменений, кроме ссылок на закрытые репозитории: они заменены простым текстом (список в `tools/showcase/redactions.json`); каждая ссылка, каждый якорь и каждая английская или русская половина каждой старой строки есть на этой странице или на её английском двойнике, либо снята с проверки с причиной в `tools/showcase/waivers.json`. "
                 "Новые записи в папках содержимого проверку не ломают. Сборка: `python3 tools/showcase/build_pages.py` и `python3 tools/build_knowledge_views.py`. Тесты: `python3 -m unittest discover -s tests/showcase`. "
                 "На телефоне каждый рисунок показывает свой портретный двойник и свёрнутое текстовое описание (`tools/showcase/mobile_pictures.py`); что проверить вручную: [guide/qa/PHONE_CHECK.ru.md](guide/qa/PHONE_CHECK.ru.md).")
    p.append("")

    # -- navigation index: the previous README's section links, now leading to the matching sections above
    p += [f"## {T[10]}", "", anchors("nav"), ""]
    legacy_nav = [(T[0], "overview--обзор"), (T[1], "press-mentions-registry--реестр-упоминаний-прессы"),
                  (T[2], "status-breakdown--разбивка-по-статусам"), (T[4], "structure--структура"), (T[5], "security--безопасность"),
                  (T[6], "asrp-ecosystem--экосистема-asrp"), (T[8], "contact--контакты")]
    p.append(" · ".join(f"[{t}](#{a})" for t, a in legacy_nav))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(p)).rstrip("\n") + "\n"


def status_table(f, lang):
    st = f["status"]
    nr = ", ".join(f"`{s}`" for s in f["not_registered"])
    if lang == "en":
        rows = [
            ("Pieces (folders in `press-mentions/` with a `meta.yaml`)", f["pieces"], "`press-mentions/*/meta.yaml`"),
            ("Original link: page opened at check / not found / not checked yet", f"{st['live']} / {st['not-found']} / {st['unverified']}", "`status:` in each piece's `meta.yaml`"),
            ("Of the opened pages, same piece: confirmed / probable / not verified", f"{f['live_match']['confirmed']} / {f['live_match']['probable']} / {f['live_match']['not_verified']}", "`source_confidence:` of the `live` pieces"),
            ("Dates that differ from the live page", len(f["date_differs"]), "publication date in `status_note:` vs `date:`: " + ", ".join(f"`{s}`" for s in f["date_differs"])),
            ("Russian text kept (`article.ru.md`)", f["full_text"], "files present in each piece folder"),
            ("Metadata and link only", f["metadata_only"], "pieces without `article.ru.md`"),
            ("Machine translations EN, ES, DE (`article.en/es/de.md`)", f["translated_en_es_de"], "files present"),
            ("Pieces with images", f"{f['pieces_with_images']} ({f['images']} images)", "`images/image-*` folders"),
            ("Dates", f"{f['date_first']} – {f['date_last']}", f"`date:`; year only: {len(f['year_only'])}, no date: {len(f['undated'])}"),
            ("Pieces published by ASRP itself", f["initiated_by_asrp"], "`attribution: asrp-publication`"),
            ("Listed in the registry `press-mentions/meta.yaml`", f["registered"], "`entities` of the registry"),
        ]
        head = "| What · computed from | Value |"
        after = f"Not listed in the registry yet: {nr}." if nr else "Every piece is listed in the registry."
    else:
        rows = [
            ("Материалы (папки в `press-mentions/` с `meta.yaml`)", f["pieces"], "`press-mentions/*/meta.yaml`"),
            ("Ссылка на оригинал: страница открылась при проверке / не найдена / ещё не проверена", f"{st['live']} / {st['not-found']} / {st['unverified']}", "поле `status:` в `meta.yaml` каждого материала"),
            ("Из открывшихся страниц тот же материал: подтверждено / вероятно / не проверено", f"{f['live_match']['confirmed']} / {f['live_match']['probable']} / {f['live_match']['not_verified']}", "`source_confidence:` у материалов `live`"),
            ("Даты, отличающиеся от живой страницы", len(f["date_differs"]), "дата публикации в `status_note:` и `date:`: " + ", ".join(f"`{s}`" for s in f["date_differs"])),
            ("Русский текст сохранён (`article.ru.md`)", f["full_text"], "файлы в папке материала"),
            ("Только метаданные и ссылка", f["metadata_only"], "материалы без `article.ru.md`"),
            ("Машинные переводы EN, ES, DE (`article.en/es/de.md`)", f["translated_en_es_de"], "файлы в папке материала"),
            ("Материалы с изображениями", f"{f['pieces_with_images']} ({f['images']} — всего изображений)", "папки `images/image-*`"),
            ("Даты", f"{f['date_first']} – {f['date_last']}", f"`date:`; только год: {len(f['year_only'])}, без даты: {len(f['undated'])}"),
            ("Материалы, опубликованные самой ASRP", f["initiated_by_asrp"], "`attribution: asrp-publication`"),
            ("Перечислены в реестре `press-mentions/meta.yaml`", f["registered"], "`entities` реестра"),
        ]
        head = "| Что · откуда вычислено | Значение |"
        after = f"Ещё не внесены в реестр: {nr}." if nr else "Все материалы внесены в реестр."
    return two_col(head, rows) + "\n\n" + after


def two_col(head, rows):
    """A What / Value table that fits a phone: the source goes under the label (`<br>`), the value keeps its own
    cell (`| 34 |`), so the gate's number check (verify_no_loss H8) reads it as before."""
    return "\n".join([head, "|---|---:|"] + [f"| {a}<br><sub>{c}</sub> | {b} |" for a, b, c in rows])


def knowledge_table(f, lang):
    k = f["k"]
    rs, ev, res = k["record_status"], k["evidence_level"], k["source_resolution"]
    hi = ev["E2"] + ev["E3"] + ev["E4"]
    if lang == "en":
        rows = [
            ("Pieces with a document record", k["documents"], "`knowledge/documents/*.yaml`"),
            ("Findings: what a piece says, one statement each", k["findings"], "`knowledge/findings/*.yaml`"),
            ("Record status proven / stated / open", f"{rs.get('proven', 0)} / {rs.get('stated', 0)} / {rs.get('open', 0)}", "`record_status`; `proven` means a second agent confirmed the piece says it, not that it is true"),
            ("Evidence level E0 / E1 / E2–E4", f"{ev['E0']} / {ev['E1']} / {hi}", "`evidence_level`"),
            ("Sources the pieces cite", f"{k['sources']} ({res.get('resolved', 0)} resolved, {res.get('probable', 0)} probable, {res.get('unresolved', 0)} unresolved)", "`knowledge/sources.yaml`"),
            ("Hub claims about the whole corpus", f"{k['claims']} ({k['claims_hold']} hold as worded, {k['claims_open']} open)", "`knowledge/claims.yaml`, `verification.semantic`"),
        ]
        head = "| What · computed from | Value |"
    else:
        rows = [
            ("Материалы с записью документа", k["documents"], "`knowledge/documents/*.yaml`"),
            ("Выводы: что говорит материал, по одному утверждению", k["findings"], "`knowledge/findings/*.yaml`"),
            ("Статус записи proven / stated / open", f"{rs.get('proven', 0)} / {rs.get('stated', 0)} / {rs.get('open', 0)}", "`record_status`; `proven` значит, что второй агент подтвердил: материал это говорит, а не что это верно"),
            ("Уровень доказательства E0 / E1 / E2–E4", f"{ev['E0']} / {ev['E1']} / {hi}", "`evidence_level`"),
            ("Источники, на которые ссылаются материалы", f"{k['sources']} ({res.get('resolved', 0)} найдено, {res.get('probable', 0)} вероятно, {res.get('unresolved', 0)} не найдено)", "`knowledge/sources.yaml`"),
            ("Утверждения хаба о корпусе в целом", f"{k['claims']} ({k['claims_hold']} держатся в этой формулировке, {k['claims_open']} открыты)", "`knowledge/claims.yaml`, `verification.semantic`"),
        ]
        head = "| Что · откуда вычислено | Значение |"
    return two_col(head, rows)


# ---------------------------------------------------------------------------------------------- guide pages
def kept(p, lang):
    en = lang == "en"
    if not p["full_text"]:
        return "metadata and link" if en else "метаданные и ссылка"
    parts = ["Russian text" if en else "русский текст"]
    if p["translated"]:
        parts.append("EN/ES/DE")
    if p["images"]:
        parts.append((f"{p['images']} image" + ("s" if p["images"] > 1 else "")) if en else f"изображений: {p['images']}")
    if p["record"]:
        parts.append("knowledge record" if en else "запись знаний")
    return ", ".join(parts)


def build_catalog(lang, f):
    en = lang == "en"
    reg = F.registered()
    L = []
    if en:
        L += ["# Catalog of pieces", "", "[Русская версия](CATALOG.ru.md) · [README](../README.md) · [Figures](FIGURES.md) · [Knowledge views](knowledge/README.md)", "",
              f"All {f['pieces']} folders of `press-mentions/` with a `meta.yaml`, oldest first. Built by `{GEN}` from each piece's `meta.yaml` and the files in its folder; nothing here is typed by hand. Status is the piece's own `status:` (live: the original page opened at the last check; whether it is the same piece is the entry's `source_confidence`; not found: the original could not be resolved; not checked yet: no original link has been matched). “registry: —” means the folder is not yet listed in `press-mentions/meta.yaml`.", ""]
    else:
        L += ["# Каталог материалов", "", "[English version](CATALOG.md) · [README](../README.ru.md) · [Рисунки](FIGURES.ru.md) · [Виды уголка знаний](knowledge/README.ru.md)", "",
              f"Все папки `press-mentions/` с `meta.yaml` ({f['pieces']}), от старых к новым. Собрано `{GEN}` из `meta.yaml` каждого материала и файлов в его папке; ничего не набрано вручную. Состояние — собственное поле `status:` материала (живая: страница оригинала открылась при последней проверке; тот ли это материал — поле `source_confidence` записи; не найдена: оригинал не удалось найти; ещё не проверена: ссылка на оригинал не сопоставлена). «реестр: —» значит, что папка ещё не внесена в `press-mentions/meta.yaml`.", ""]
    groups = [(y, y) for y in sorted(f["by_year"])] + ([(None, "No date" if en else "Без даты")] if f["undated"] else [])
    for year, head in groups:
        L += [f"## {head}", ""]
        # two columns so the table fits a phone (390 px): the piece's facts stack in one cell, one per line
        L += (["| Date | Piece · outlet · original · status · kept · registry |", "|---|---|"] if en else
              ["| Дата | Материал · издание · оригинал · состояние · что хранится · реестр |", "|---|---|"])
        for p in F.pieces():
            if (p["date"] or "")[:4] != (year or ""):
                continue
            title = (p["title_en"] if en else p["title_ru"]).replace("|", "\\|")
            outlet = p["outlet"].replace("|", "\\|") or "—"
            orig = f"[{'link' if en else 'ссылка'}]({p['url']})" if p["url"] else "—"
            in_reg = ('yes' if en else 'да') if p['slug'] in reg else '—'
            facts = (f"Outlet: {outlet}<br>Original: {orig} · status: {fmt_status(p['status'], lang)}<br>Kept: {kept(p, lang)} · registry: {in_reg}" if en else
                     f"Издание: {outlet}<br>Оригинал: {orig} · состояние: {fmt_status(p['status'], lang)}<br>Хранится: {kept(p, lang)} · реестр: {in_reg}")
            L.append(f"| {p['date'] or '—'} | **[{title}](../press-mentions/{p['slug']}/)**<br>{facts} |")
        L.append("")
    if f["shared_urls"]:
        L += (["## Open points", "", "Two pieces carry the same original link; which page it belongs to is not settled:", ""] if en else
              ["## Открытые вопросы", "", "У двух материалов одна и та же ссылка на оригинал; какой странице она принадлежит, не решено:", ""])
        for u in f["shared_urls"]:
            L.append(f"- <{u}>: " + ", ".join(f"`{p['slug']}`" for p in F.pieces() if p["url"] == u))
        L.append("")
    return "\n".join(L)


FIGS = ["clippings-wall", "what-is-kept", "what-it-rests-on"]


def build_figures(lang, f):
    """Lists, not tables, so the page fits a phone; every path stays in backticks (verify_no_loss H13 reads them)."""
    en = lang == "en"
    ras = f["raster_files"]
    img_pieces = len({p.split("/")[1] for p in ras})
    desc = {
        "clippings-wall": ("Every piece on its date and outlet; mark shape = link status (live, not found, not checked yet)",
                           "Каждый материал на своей дате и в своём издании; форма отметки — состояние ссылки"),
        "what-is-kept": ("For all pieces: link status, text kept or metadata only, translations, images, knowledge record",
                         "Для всех материалов: ссылка, текст или только метаданные, переводы, изображения, запись знаний"),
        "what-it-rests-on": ("The findings by what each rests on; evidence levels; hub claims that hold vs open",
                             "Выводы по тому, на что опирается каждый; уровни доказательства; утверждения хаба"),
    }
    src = {"clippings-wall": "`press-mentions/*/meta.yaml`", "what-is-kept": "piece folders, `knowledge/documents/`",
           "what-it-rests-on": "`knowledge/findings/`, `knowledge/sources.yaml`, `knowledge/claims.yaml`"}
    L = []
    if en:
        L += ["# Figures", "", "[Русская версия](FIGURES.ru.md) · [README](../README.md) · [Catalog](CATALOG.md)", "",
              f"Every image of the repository is reachable from here: the figures drawn for the README and {len(ras)} raster images archived with the pieces (counted on disk). The previous README showed no image except four shields.io badges, which the new README keeps.", "",
              "## Drawn for the README", "",
              f"Generated by `{GEN}` from the repository files with the ASRP showcase palette (`tools/showcase/showcase_svg.py`); each passes the ASRP Agents Hierarchy SVG audit (`audit_svg`, 830 px column, text at least 9 px).", ""]
        for n in FIGS:
            L += [f"- `guide/figures/{n}.en.svg · guide/figures/{n}.ru.svg`: {desc[n][0]}.",
                  f"  Data: {src[n]}. Shown in: README. Phone twin: `guide/figures/{PHONE_DIR}/{n}-mobile.en.svg · guide/figures/{PHONE_DIR}/{n}-mobile.ru.svg`."]
        L += ["", "## On a phone", "",
              f"Each figure above has a portrait twin in `guide/figures/{PHONE_DIR}/`, drawn by the same generator from the same data for a narrow screen (480 units wide, text at least 12 px when shown 390 px wide). Pages show it through `<picture>` on screens up to 600 px wide; under each figure a folded block gives its description as text (`tools/showcase/mobile_pictures.py`). What to check on a real phone: [qa/PHONE_CHECK.md](qa/PHONE_CHECK.md); the automated phone-width audit: [qa/mobile_audit.md](qa/mobile_audit.md).", "",
              "## Images archived with the pieces (not redrawn, not embedded)", "",
              "Photos downloaded from the original articles, one folder per image with a `meta.yaml` (AI-written description). They belong to their outlets.", "",
              f"- `press-mentions/*/images/image-*/`: {len(ras)} files, photos from {img_pieces} pieces.", ""]
        for n in FIGS:
            L += [f"![{desc[n][0]}](figures/{n}.en.svg)", ""]
    else:
        L += ["# Рисунки", "", "[English version](FIGURES.md) · [README](../README.ru.md) · [Каталог](CATALOG.ru.md)", "",
              f"Отсюда доступно каждое изображение репозитория: рисунки, нарисованные для README, и растровые изображения, сохранённые вместе с материалами (посчитаны на диске): {len(ras)}. В прежнем README не было изображений, кроме четырёх значков shields.io; новый README их сохраняет.", "",
              "## Нарисовано для README", "",
              f"Собирает `{GEN}` из файлов репозитория в палитре витрины ASRP (`tools/showcase/showcase_svg.py`); каждый рисунок проходит SVG-аудит ASRP Agents Hierarchy (`audit_svg`, колонка 830 px, текст не меньше 9 px).", ""]
        for n in FIGS:
            L += [f"- `guide/figures/{n}.en.svg · guide/figures/{n}.ru.svg`: {desc[n][1]}.",
                  f"  Данные: {src[n]}. Где: README. Вариант для телефона: `guide/figures/{PHONE_DIR}/{n}-mobile.en.svg · guide/figures/{PHONE_DIR}/{n}-mobile.ru.svg`."]
        L += ["", "## На телефоне", "",
              f"У каждого рисунка выше есть портретный двойник в `guide/figures/{PHONE_DIR}/`: его рисует тот же генератор по тем же данным для узкого экрана (ширина 480 единиц, текст не меньше 12 px при показе шириной 390 px). Страницы показывают его через `<picture>` на экранах до 600 px; под каждым рисунком свёрнутый блок даёт его описание текстом (`tools/showcase/mobile_pictures.py`). Что проверить на настоящем телефоне: [qa/PHONE_CHECK.ru.md](qa/PHONE_CHECK.ru.md); автоматический отчёт по ширине телефона: [qa/mobile_audit.md](qa/mobile_audit.md).", "",
              "## Изображения, сохранённые вместе с материалами (не перерисованы, не встроены)", "",
              "Фотографии со страниц оригинальных статей, по папке на изображение с `meta.yaml` (описание написано ИИ). Они принадлежат своим изданиям.", "",
              f"- `press-mentions/*/images/image-*/`: файлов — {len(ras)}, фотографии из материалов ({img_pieces}).", ""]
        for n in FIGS:
            L += [f"![{desc[n][1]}](figures/{n}.ru.svg)", ""]
    return "\n".join(L)


def build_phone_check(lang, f):
    """A short list for a person with a phone in hand (after the ecosystem hub's docs/qa/PHONE_CHECK.md)."""
    if lang == "en":
        L = ["# Checking on a phone: what to open and what to look at", "", "[Русский](PHONE_CHECK.ru.md) · [Figures](../FIGURES.md) · [README](../../README.md)", "",
             f"Generated by `{GEN}`. The automated check (`tools/showcase/mobile_audit.py`) draws the pages in a browser at 390 px width with a stylesheet that imitates GitHub; it does not replace a real phone or the GitHub app. This page is a short list for a person with a phone in hand. It takes about 10 minutes.", "",
             "## Where to look", "", "Check both ways; they show pages differently:", "",
             "1. The phone's browser, github.com.", "2. The GitHub app.", "", "In each, the light and the dark theme.", "",
             "## What to open", "",
             "1. The root `README.md`: the three figures and the two number tables.",
             f"2. `guide/CATALOG.md`: all {f['pieces']} pieces, one two-column table per year.",
             "3. `guide/knowledge/README.md`: the longest page; the public brief and the hub claims are lists, the evidence map is two columns.",
             "4. `guide/FIGURES.md`: the figure list and the three figures again.",
             "5. Any of them in Russian, for comparison.", "",
             "## What to look at", "",
             "- **Figures.** The portrait variant opens, not a shrunken desktop one: on the clippings wall each outlet's name sits above its own time strip. Text reads without zooming. Nothing is cut off at the edges.",
             "- **Tables.** None of the generated tables runs off the right edge of the screen.",
             "- **Folded blocks.** The \"Figure description\" line opens on a tap and the text inside gives the figure's numbers.",
             "- **Links.** The navigation line at the top of the README and the contents line of the knowledge views lead where they should.",
             "- **Themes.** The figures have a light background of their own; on the dark theme they read as light cards and do not merge with the page.", "",
             "## Known in advance", "",
             "- The data classification table, carried over from the previous README as it was, and the folder tree of the README scroll sideways on a phone. The audit lists them.",
             "- Find-in-page does not find text inside a folded block until the block is opened.", "",
             "## How to report a problem", "",
             "A screenshot and three facts: the page, the way of viewing (browser or app), the theme. That is enough to reproduce it.", "",
             "Automated report: [mobile_audit.md](mobile_audit.md)."]
    else:
        L = ["# Проверка на телефоне: что открыть и на что смотреть", "", "[English](PHONE_CHECK.md) · [Рисунки](../FIGURES.ru.md) · [README](../../README.ru.md)", "",
             f"Собрано `{GEN}`. Автоматическая проверка (`tools/showcase/mobile_audit.py`) рисует страницы в браузере шириной 390 px со стилями, похожими на GitHub; она не заменяет настоящий телефон и приложение GitHub. Эта страница — короткий список для человека с телефоном в руках. Около 10 минут.", "",
             "## Где смотреть", "", "Проверьте обоими способами, они показывают страницы по-разному:", "",
             "1. Браузер телефона, github.com.", "2. Приложение GitHub.", "", "В каждом — светлая и тёмная тема.", "",
             "## Что открыть", "",
             "1. Корневой `README.ru.md`: три рисунка и две таблицы с числами.",
             f"2. `guide/CATALOG.ru.md`: все материалы ({f['pieces']}), по таблице в два столбца на год.",
             "3. `guide/knowledge/README.ru.md`: самая длинная страница; публичный бриф и утверждения хаба — списки, карта доказательств — два столбца.",
             "4. `guide/FIGURES.ru.md`: список рисунков и те же три рисунка.",
             "5. Любую из них по-английски, для сравнения.", "",
             "## На что смотреть", "",
             "- **Рисунки.** Открывается портретный вариант, а не уменьшенный настольный: на стене публикаций название издания стоит над его полосой времени. Текст читается без увеличения. Ничего не обрезано по краям.",
             "- **Таблицы.** Ни одна сгенерированная таблица не уходит за правый край экрана.",
             "- **Свёрнутые блоки.** Строка «Описание рисунка» раскрывается касанием, текст внутри даёт числа рисунка.",
             "- **Ссылки.** Строка навигации вверху README и строка содержания видов знаний ведут куда нужно.",
             "- **Темы.** У рисунков свой светлый фон; на тёмной теме они выглядят светлыми карточками и не сливаются со страницей.", "",
             "## Известно заранее", "",
             "- Таблица классификации данных, перенесённая из прежнего README без изменений, и дерево папок в README на телефоне прокручиваются вбок. Отчёт их перечисляет.",
             "- Поиск по странице не находит текст внутри свёрнутого блока, пока блок не раскрыт.", "",
             "## Как сообщить о проблеме", "",
             "Снимок экрана и три факта: страница, способ просмотра (браузер или приложение), тема. Этого достаточно, чтобы воспроизвести.", "",
             "Автоматический отчёт: [mobile_audit.md](mobile_audit.md)."]
    return "\n".join(L) + "\n"


def build_metadata(f):
    """The repository passport metadata.yaml: fixed fields plus the counts and dates computed from the files."""
    st = f["status"]
    q = lambda s: json.dumps(s, ensure_ascii=False)  # noqa: E731  (a JSON string is a valid YAML scalar)
    by_year = "\n".join(f"    {q(y)}: {n}" for y, n in f["by_year"].items())
    return f"""# Machine-readable passport of ASRP_ASRP.press_Documents.
# Generated by {GEN} from the repository files; do not edit by hand (fix the generator and rerun it).
# The previous hand-written passport is kept byte for byte in {ARCHIVE['metadata.yaml']}.

id: asrp.press
repository: {REPO}
title: "ASRP Press Archive"
title_ru: "Архив прессы ASRP"
organization: AdvancedScientificResearchProjects
type: press-archive
mode: hub
status: active
data_classification: PUBLIC

description: >-
  Archive of press coverage of ASRP (Advanced Scientific Research Projects) and
  of publications by ASRP authors, kept for the record: media pieces that name
  the organization, its people or its research (lucid dreaming, sleep science,
  neurotechnology), {f['date_first'][:4]}–{f['date_last'][:4]}.
description_ru: >-
  Архив прессы об ASRP (Advanced Scientific Research Projects) и публикаций
  авторов ASRP, хранимых для архива: материалы СМИ, где названы организация,
  её люди или её исследования (осознанные сновидения, сомнология,
  нейротехнологии), {f['date_first'][:4]}–{f['date_last'][:4]}.
third_party_label: "Third-party material, kept for the record"
third_party_label_ru: "Материал третьего лица, приводится для архива"

language: [en, ru]            # hub-level prose; per-article bodies carry ru/en/es/de
languages_per_article: [ru, en, es, de]

as_of: {q(f['as_of'])}             # latest link check recorded in the entries' status_note
date_range:
  start: {q(f['date_first'])}
  end: {q(f['date_last'])}
  year_only_entries: {len(f['year_only'])}
  undated_entries: {len(f['undated'])}

counts:                       # computed from press-mentions/*/meta.yaml and the files present
  total_entries: {f['pieces']}
  live: {st['live']}
  not_found: {st['not-found']}
  unverified: {st['unverified']}
  full_text_entries: {f['full_text']}           # carry article.ru.md
  metadata_only_entries: {f['metadata_only']}       # meta.yaml + README.md only
  translated_en_es_de: {f['translated_en_es_de']}
  entries_with_images: {f['pieces_with_images']}
  images: {f['images']}
  published_by_asrp: {f['initiated_by_asrp']}           # attribution: asrp-publication
  by_year:
{by_year}

provenance:
  original_text_source: "database of ASRP's own site asrp.media (2026-07-09)"
  web_search_verification_pass: "2026-07-10"
  translations: "machine translations from the Russian original"
  honesty_note: >-
    Outlet names, dates and link status are taken from each entry's meta.yaml;
    unknown values stay unknown (not-found, unverified, null).

patents:
  filing_for_this_repo: none   # a press archive is not intellectual property
  note: >-
    README.md lists patent applications related to ASRP research for
    cross-reference only. The applicants are individuals (the inventors); no
    assignment to an ASRP company is documented and no grant is documented.

license:
  own_content: CC-BY-4.0       # LICENSE
  code: MIT                    # LICENSE-code: scripts/, tools/, tests/
  third_party: "not licensed by ASRP; see NOTICE.md"
  holder: "Advanced Scientific Research Projects LLC (Florida, USA)"
  entries_third_party: {f['attribution']['third-party']}       # attribution: third-party
  entries_asrp_publication: {f['attribution']['asrp-publication']}  # attribution: asrp-publication

contact:
  organization: "Advanced Scientific Research Projects LLC (Florida, USA)"
  patent_correspondence_address: "ТОО «Перспективные научно-исследовательские разработки» (Republic of Kazakhstan)"
  website: "https://asrp.tech"
  email: "info@asrp.tech"

registry:
  readme: "press-mentions/README.md"
  machine_index: "press-mentions/meta.yaml"
  entries_glob: "press-mentions/*/meta.yaml"

last_updated: {q(f['as_of'])}

# uniform passport keys shared by ASRP repositories
memory_path: sources/press
"""


def counts_json(f):
    keep = {k: v for k, v in f.items() if k not in ("raster_files", "svg_files_at_base")}
    keep["generator"] = GEN
    return json.dumps(keep, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def outputs():
    f = F.facts()
    out = {arch: old_bytes(name) for name, arch in ARCHIVE.items()}
    out["metadata.yaml"] = build_metadata(f)
    for name, svg in figure_svgs(f).items():
        out[f"guide/figures/{name}"] = svg
    out["README.md"] = build_readme("en", f)
    out["README.ru.md"] = build_readme("ru", f)
    for lang, sfx in (("en", ""), ("ru", ".ru")):
        out[f"guide/CATALOG{sfx}.md"] = build_catalog(lang, f)
        out[f"guide/FIGURES{sfx}.md"] = build_figures(lang, f)
        out[f"guide/qa/PHONE_CHECK{sfx}.md"] = build_phone_check(lang, f)
    out["guide/counts.json"] = counts_json(f)
    # phone layout: figures offer their portrait twin through <picture>, with a folded text equivalent (mobile_pictures)
    M.PENDING.clear()
    M.PENDING.update({(ROOT / rel).resolve(): c for rel, c in out.items() if rel.endswith(".svg")})
    for rel in [r for r in out if r.endswith(".md") and r not in ARCHIVE.values()]:
        out[rel] = M.apply(out[rel], ROOT / rel)
    M.PENDING.clear()
    return out


def main():
    outs = outputs()
    stale = []
    for rel, content in outs.items():
        data = content if isinstance(content, bytes) else content.encode("utf-8")
        p = ROOT / rel
        if not p.exists() or p.read_bytes() != data:
            stale.append(rel)
            if "--check" not in sys.argv[1:]:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
    if "--check" in sys.argv[1:]:
        print("stale: " + ", ".join(stale) if stale else "showcase pages up to date")
        return 1 if stale else 0
    print("built" + (": " + ", ".join(stale) if stale else " (no change)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
