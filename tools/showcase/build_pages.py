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
from verify_no_loss import ARCHIVE, split_text, has_cy  # noqa: E402

ROOT = F.ROOT
GEN = "tools/showcase/build_pages.py"
ARCH = ARCHIVE["README.md"]


def old():
    return old_bytes("README.md").decode("utf-8")


def old_bytes(name):
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{F.base_ref()}:{name}"], capture_output=True, check=True).stdout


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
def _frac(date):
    d = dt.date.fromisoformat(date)
    a, b = dt.date(2021, 1, 1), dt.date(2026, 1, 1)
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
    order = [r for r in f["by_outlet"] if r != "not-found"] + ["not-found"]
    out = {}
    for lang in ("en", "ru"):
        en = lang == "en"
        rows = [((r if r != "not-found" else ("outlet not confirmed" if en else "издание не подтверждено")), f["by_outlet"][r]) for r in order]
        marks, pmarks = [], []
        gap = 0.021  # one mark width on the desktop time axis; pieces closer than this sit side by side around their mean date
        pgap = 0.036  # the same on the phone strip (412 units wide, marks of radius 6)
        for ri, row in enumerate(order):
            xs = sorted((_frac(p["date"]), p["status"]) for p in pieces if (p["row"] or "not-found") == row)
            marks += [(ri, x, s) for x, s in _cluster(xs, gap)]
            pmarks += [(ri, x, s) for x, s in _cluster(xs, pgap)]
        years = [(str(y), _frac(f"{y}-01-01")) for y in range(2021, 2027)]
        yc = [((f"{n} in {y}" if en else f"{n} в {y}"), _frac(f"{y}-07-02")) for y, n in f["by_year"].items()]
        legend = [("live", (f"live: original found and loads ({st['live']})" if en else f"жива: оригинал найден и открывается ({st['live']})")),
                  ("not-found", (f"original not found ({st['not-found']})" if en else f"оригинал не найден ({st['not-found']})")),
                  ("unverified", (f"not checked yet ({st['unverified']})" if en else f"ещё не проверена ({st['unverified']})"))]
        title = "Who wrote about ASRP, and is the link still alive" if en else "Кто писал об ASRP и жива ли ссылка"
        sub = (f"{f['pieces']} pieces, {f['date_first']} to {f['date_last']}. One mark is one piece; one row is one outlet." if en else
               f"Материалов: {f['pieces']}, с {f['date_first']} по {f['date_last']}. Одна отметка — один материал, одна строка — одно издание.")
        foot = (["Row: the outlet's domain, from the outlet name or the original link. Marks a few days apart sit side by side.",
                 "Source: press-mentions/*/meta.yaml (date, outlet, original_source_url, status). Built by " + GEN + "."] if en else
                ["Строка — домен издания по его названию или ссылке на оригинал. Отметки с разницей в несколько дней стоят рядом.",
                 "Источник: press-mentions/*/meta.yaml (date, outlet, original_source_url, status). Собрано " + GEN + "."])
        per_outlet = ", ".join(f"{label} {n}" for label, n in rows)
        per_year = ", ".join(f"{y} {n}" for y, n in f["by_year"].items())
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
             (f"{f['full_text']} Russian text kept · {f['metadata_only']} metadata and link only (copyright)" if en else
              f"{f['full_text']} русский текст сохранён · {f['metadata_only']} только метаданные и ссылка (авторское право)")),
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
        sub = (f"Each bar is all {n} pieces. Numbers are pieces unless marked." if en else
               f"Каждая полоса — все материалы ({n}). Числа — материалы, если не сказано иное.")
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
NAV = {
    "en": [("What it is", "what-it-is"), ("Find a piece", "find-a-piece"), ("Status", "status"), ("Check a claim", "check-a-claim"),
           ("Structure", "structure"), ("Security", "security"), ("ASRP Ecosystem", "asrp-ecosystem"), ("Contact", "contact"),
           ("How this page is built", "how-this-page-is-built"), ("Navigation index", "navigation-index")],
    "ru": [("Что это", "что-это"), ("Найти материал", "найти-материал"), ("Состояние", "состояние"), ("Проверить утверждение", "проверить-утверждение"),
           ("Структура", "структура"), ("Безопасность", "безопасность"), ("Экосистема ASRP", "экосистема-asrp"), ("Контакты", "контакты"),
           ("Как собрана эта страница", "как-собрана-эта-страница"), ("Навигационный индекс", "навигационный-индекс")],
}


def anchor(a):
    return f'<a id="{a}"></a>'


def status_table(f, lang):
    st = f["status"]
    nr = ", ".join(f"`{s}`" for s in f["not_registered"])
    if lang == "en":
        rows = [
            ("Pieces (folders in `press-mentions/` with a `meta.yaml`)", f["pieces"], "`press-mentions/*/meta.yaml`"),
            ("Original link: live / not found / not checked yet", f"{st['live']} / {st['not-found']} / {st['unverified']}", "`status:` in each piece's `meta.yaml`"),
            ("Russian text kept (`article.ru.md`)", f["full_text"], "files present in each piece folder"),
            ("Metadata and link only (copyright)", f["metadata_only"], "pieces without `article.ru.md`"),
            ("Machine translations EN, ES, DE (`article.en/es/de.md`)", f["translated_en_es_de"], "files present"),
            ("Pieces with images", f"{f['pieces_with_images']} ({f['images']} images)", "`images/image-*` folders"),
            ("Dates", f"{f['date_first']} – {f['date_last']}", "`date:`"),
            ("Listed in the registry `press-mentions/meta.yaml`", f["registered"], "`entities` of the registry"),
        ]
        head = "| What · computed from | Value |"
        after = f"Not listed in the registry yet: {nr}."
    else:
        rows = [
            ("Материалы (папки в `press-mentions/` с `meta.yaml`)", f["pieces"], "`press-mentions/*/meta.yaml`"),
            ("Ссылка на оригинал: жива / не найдена / ещё не проверена", f"{st['live']} / {st['not-found']} / {st['unverified']}", "поле `status:` в `meta.yaml` каждого материала"),
            ("Русский текст сохранён (`article.ru.md`)", f["full_text"], "файлы в папке материала"),
            ("Только метаданные и ссылка (авторское право)", f["metadata_only"], "материалы без `article.ru.md`"),
            ("Машинные переводы EN, ES, DE (`article.en/es/de.md`)", f["translated_en_es_de"], "файлы в папке материала"),
            ("Материалы с изображениями", f"{f['pieces_with_images']} ({f['images']} — всего изображений)", "папки `images/image-*`"),
            ("Даты", f"{f['date_first']} – {f['date_last']}", "`date:`"),
            ("Перечислены в реестре `press-mentions/meta.yaml`", f["registered"], "`entities` реестра"),
        ]
        head = "| Что · откуда вычислено | Значение |"
        after = f"Ещё не внесены в реестр: {nr}."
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


def build_readme(lang, f):
    en = lang == "en"
    st, k = f["status"], f["k"]
    sfx = "" if en else ".ru"
    p = []
    p.append(heading(1 if en else 5, lang, 1))
    p.append("")
    p += lines(3, 4)
    p.append("")
    p.append("English · [Русский](README.ru.md)" if en else "[English](README.md) · Русский")
    p.append("")
    p.append(carry(7, 8, lang))
    p.append("")
    p.append("---")
    p.append("")
    p.append(carry(12, 27, lang))
    p.append("")
    p.append("---")
    p.append("")
    nav = " · ".join(f"[{t}](#{a})" for t, a in NAV[lang])
    p.append(("**Navigate:** " if en else "**Навигация:** ") + nav)
    p.append("")
    if en:
        p.append(f"**Guide:** [Catalog of all {f['pieces']} pieces](guide/CATALOG.md) · [Figures](guide/FIGURES.md) · [Knowledge views](guide/knowledge/README.md) · [Previous README (archive)]({ARCH})")
    else:
        p.append(f"**Путеводитель:** [Каталог всех материалов ({f['pieces']})](guide/CATALOG.ru.md) · [Рисунки](guide/FIGURES.ru.md) · [Виды уголка знаний](guide/knowledge/README.ru.md) · [Прежний README (архив)]({ARCH})")
    p.append("")
    T = [t for t, _ in NAV[lang]]

    # -- what it is
    p += [f"## {T[0]}", "", anchor("overview--обзор"), ""]
    if en:
        p.append(f"This archive keeps **{f['pieces']}** pieces of outside journalism that name ASRP, its people or its research, dated {f['date_first']} to {f['date_last']}, from {f['outlets_confirmed']} confirmed outlets; for {st['not-found']} pieces the original outlet was not found. It holds other people's words, not ASRP's results. Every number on this page is computed from the files by `{GEN}`; the previous README's own numbers (29 entries, 2021–2024, July 2026) are kept below as it wrote them.")
    else:
        p.append(f"Материалов в архиве: **{f['pieces']}**. Это сторонняя пресса, где названы ASRP, её люди или её исследования, с {f['date_first']} по {f['date_last']}, из подтверждённых изданий ({f['outlets_confirmed']}); для {st['not-found']} материалов оригинальное издание не найдено. Здесь чужие слова, а не результаты ASRP. Каждое число на этой странице вычислено по файлам скриптом `{GEN}`; собственные числа прежнего README (29 записей, 2021–2024, июль 2026) сохранены ниже так, как он их написал.")
    p.append("")
    p.append(f"![{'Every piece on its date and outlet' if en else 'Каждый материал на своей дате и в своём издании'}](guide/figures/clippings-wall.{lang}.svg)")
    p.append("")
    p += [("### From the previous README" if en else "### Из прежнего README"), ""]
    p.append(carry(48, 53, "en") if en else carry(56, 61, "ru"))
    p.append("")

    # -- find a piece
    p += [f"## {T[1]}", "", anchor("press-mentions-registry--реестр-упоминаний-прессы"), ""]
    if en:
        p.append(f"- [guide/CATALOG.md](guide/CATALOG.md): all {f['pieces']} pieces by date, with outlet, link status and what the archive keeps; built from each piece's `meta.yaml`.")
        p.append(f"- [`press-mentions/README.md`](press-mentions/README.md): the registry as kept by hand; it lists {f['registered']} pieces (the {len(f['not_registered'])} newer folders are in the catalog). Its `meta.yaml` sets every entry to `unverified`; the per-piece `meta.yaml` carries the checked status.")
        p.append("- [`press-mentions/index.json`](press-mentions/index.json): machine index written by `scripts/build-index.mjs`; [`metadata.yaml`](metadata.yaml): the repository passport.")
    else:
        p.append(f"- [guide/CATALOG.ru.md](guide/CATALOG.ru.md): все материалы ({f['pieces']}) по датам, с изданием, состоянием ссылки и тем, что хранит архив; собрано из `meta.yaml` каждого материала.")
        p.append(f"- [`press-mentions/README.md`](press-mentions/README.md): реестр, который ведётся вручную; материалов в нём: {f['registered']}; новые папки вне реестра ({len(f['not_registered'])}) есть в каталоге. Его `meta.yaml` ставит всем записям `unverified`; проверенный статус — в `meta.yaml` каждого материала.")
        p.append("- [`press-mentions/index.json`](press-mentions/index.json): машинный индекс, его пишет `scripts/build-index.mjs`; [`metadata.yaml`](metadata.yaml): паспорт репозитория.")
    p.append("")
    p.append(carry(67, 67, "en") if en else carry(69, 69, "ru"))
    p.append("")

    # -- status
    p += [f"## {T[2]}", "", anchor("status-breakdown--разбивка-по-статусам"), ""]
    p.append(status_table(f, lang))
    p.append("")
    p.append(f"![{'What the archive keeps of each piece' if en else 'Что архив хранит о каждом материале'}](guide/figures/what-is-kept.{lang}.svg)")
    p.append("")
    p += [("### Status breakdown in the previous README" if en else "### Разбивка по статусам в прежнем README"), ""]
    p.append(carry(74, 83, lang))
    p.append("")
    p.append(carry(196, 197, lang))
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
    p += [f"## {T[4]}", "", anchor("structure--структура"), ""]
    p.append(carry(89, 110, lang))
    p.append("")
    if en:
        p.append(f"Counted now: {f['pieces']} piece folders, {f['full_text']} with `article.ru.md`, {f['translated_en_es_de']} with EN/ES/DE translations, {f['pieces_with_images']} with images. Added next to the tree above: `knowledge/` (the knowledge corner), and the showcase layer `guide/`, `tools/`, `tests/`, `archive/`.")
    else:
        p.append(f"Сейчас: папок материалов {f['pieces']}, с `article.ru.md` — {f['full_text']}, с переводами EN/ES/DE — {f['translated_en_es_de']}, с изображениями — {f['pieces_with_images']}. К дереву выше добавлены `knowledge/` (уголок знаний) и слой витрины `guide/`, `tools/`, `tests/`, `archive/`.")
    p.append("")

    # -- security
    p += [f"## {T[5]}", "", anchor("security--безопасность"), ""]
    p.append(heading(116, lang, 3))
    p.append("")
    p.append(carry(118, 126, lang))
    p.append("")
    p.append(f"Removal requests and reports: [SECURITY{sfx}.md](SECURITY{sfx}.md)." if en else f"Запросы на удаление и сообщения: [SECURITY{sfx}.md](SECURITY{sfx}.md).")
    p.append("")

    # -- ecosystem
    p += [f"## {T[6]}", "", anchor("asrp-ecosystem--экосистема-asrp"), ""]
    p += [carry(132, 133, lang), "", heading(134, lang, 3), "", carry(135, 149, lang), "", heading(150, lang, 3), "", carry(151, 167, lang)]
    p.append("")
    p.append("An application is not a granted patent: the Application column lists application numbers, and the applicants are individuals." if en else
             "Заявка — не выданный патент: в столбце «Заявка» — номера заявок, заявители — физические лица.")
    p.append("")

    # -- contact
    p += [f"## {T[7]}", "", anchor("contact--контакты"), ""]
    p += [carry(173, 174, lang), "", heading(175, lang, 3), "", carry(176, 192, lang)]
    p.append("")

    # -- how built
    p += [f"## {T[8]}", ""]
    if en:
        p.append(f"This presentation layer only adds files; it changes no piece, record or script. `python3 -I tools/showcase/verify_no_loss.py` proves that every other file is byte-identical to tag `{F.TAG}` (git blob ids) and that the previous README is archived byte-for-byte in [`archive/`](archive/); every link and every English or Russian half of each old line is present on this page or its Russian twin. Build: `python3 tools/showcase/build_pages.py` (pages, figures, `guide/counts.json`) and `python3 tools/build_knowledge_views.py`. Tests: `python3 -m unittest discover -s tests/showcase`. On a phone each figure shows its portrait twin and a folded text description (`tools/showcase/mobile_pictures.py`); what to check by hand: [guide/qa/PHONE_CHECK.md](guide/qa/PHONE_CHECK.md).")
    else:
        p.append(f"Этот слой только добавляет файлы; материалы, записи и скрипты он не меняет. `python3 -I tools/showcase/verify_no_loss.py` доказывает, что все прочие файлы побайтно совпадают с тегом `{F.TAG}` (идентификаторы blob в git) и что прежний README лежит в [`archive/`](archive/) без изменений; каждая ссылка и каждая английская или русская половина каждой старой строки есть на этой странице или на её английском двойнике. Сборка: `python3 tools/showcase/build_pages.py` (страницы, рисунки, `guide/counts.json`) и `python3 tools/build_knowledge_views.py`. Тесты: `python3 -m unittest discover -s tests/showcase`. На телефоне каждый рисунок показывает свой портретный двойник и свёрнутое текстовое описание (`tools/showcase/mobile_pictures.py`); что проверить вручную: [guide/qa/PHONE_CHECK.ru.md](guide/qa/PHONE_CHECK.ru.md).")
    p.append("")

    # -- navigation index
    p += [f"## {T[9]}", "", anchor("quick-navigation--быстрая-навигация"), anchor("navigation-index--навигационный-индекс"), ""]
    p.append(("Section table and index of the previous README (its anchors still lead to the matching sections above):" if en else
              "Таблица разделов и индекс прежнего README (их якоря ведут в соответствующие разделы выше):"))
    p.append("")
    p.append(carry(33, 41, lang))
    p.append("")
    p.append(carry(203, 203, lang))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(p)).rstrip("\n") + "\n"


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
              f"All {f['pieces']} folders of `press-mentions/` with a `meta.yaml`, oldest first. Built by `{GEN}` from each piece's `meta.yaml` and the files in its folder; nothing here is typed by hand. Status is the piece's own `status:` (live: the original was found and loads; not found: the original could not be resolved; not checked yet: no original link has been matched). “registry: —” means the folder is not yet listed in `press-mentions/meta.yaml`.", ""]
    else:
        L += ["# Каталог материалов", "", "[English version](CATALOG.md) · [README](../README.ru.md) · [Рисунки](FIGURES.ru.md) · [Виды уголка знаний](knowledge/README.ru.md)", "",
              f"Все папки `press-mentions/` с `meta.yaml` ({f['pieces']}), от старых к новым. Собрано `{GEN}` из `meta.yaml` каждого материала и файлов в его папке; ничего не набрано вручную. Состояние — собственное поле `status:` материала (живая: оригинал найден и открывается; не найдена: оригинал не удалось найти; ещё не проверена: ссылка на оригинал не сопоставлена). «реестр: —» значит, что папка ещё не внесена в `press-mentions/meta.yaml`.", ""]
    for year in sorted(f["by_year"]):
        L += [f"## {year}", ""]
        # two columns so the table fits a phone (390 px): the piece's facts stack in one cell, one per line
        L += (["| Date | Piece · outlet · original · status · kept · registry |", "|---|---|"] if en else
              ["| Дата | Материал · издание · оригинал · состояние · что хранится · реестр |", "|---|---|"])
        for p in F.pieces():
            if not p["date"].startswith(year):
                continue
            title = (p["title_en"] if en else p["title_ru"]).replace("|", "\\|")
            outlet = p["outlet"].replace("|", "\\|") or "—"
            orig = f"[{'link' if en else 'ссылка'}]({p['url']})" if p["url"] else "—"
            in_reg = ('yes' if en else 'да') if p['slug'] in reg else '—'
            facts = (f"Outlet: {outlet}<br>Original: {orig} · status: {fmt_status(p['status'], lang)}<br>Kept: {kept(p, lang)} · registry: {in_reg}" if en else
                     f"Издание: {outlet}<br>Оригинал: {orig} · состояние: {fmt_status(p['status'], lang)}<br>Хранится: {kept(p, lang)} · реестр: {in_reg}")
            L.append(f"| {p['date']} | **[{title}](../press-mentions/{p['slug']}/)**<br>{facts} |")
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
              f"Every image of the repository at tag `{F.TAG}` is reachable from here. Counts are computed (`git ls-tree` at the tag): {len(f['svg_files'])} SVG and {len(ras)} raster images. The previous README showed no image except four shields.io badges, which the new README keeps.", "",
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
              f"Каждое изображение репозитория на теге `{F.TAG}` доступно отсюда. Числа вычислены (`git ls-tree` на теге): SVG — {len(f['svg_files'])}, растровых изображений — {len(ras)}. В прежнем README не было изображений, кроме четырёх значков shields.io; новый README их сохраняет.", "",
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
             "- The sections carried over from the previous README keep its tables and its folder tree as they were (the old README text stays intact): on a phone the folder tree and some of these tables, mostly in Russian, scroll sideways. The audit lists them.",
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
             "- Разделы, перенесённые из прежнего README, сохраняют его таблицы и дерево папок как были (текст прежнего README не меняется): на телефоне дерево папок и часть этих таблиц, в основном в русской версии, прокручиваются вбок. Отчёт их перечисляет.",
             "- Поиск по странице не находит текст внутри свёрнутого блока, пока блок не раскрыт.", "",
             "## Как сообщить о проблеме", "",
             "Снимок экрана и три факта: страница, способ просмотра (браузер или приложение), тема. Этого достаточно, чтобы воспроизвести.", "",
             "Автоматический отчёт: [mobile_audit.md](mobile_audit.md)."]
    return "\n".join(L) + "\n"


def counts_json(f):
    keep = {k: v for k, v in f.items() if k not in ("raster_files", "svg_files")}
    keep["generator"] = GEN
    return json.dumps(keep, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def outputs():
    f = F.facts()
    out = {ARCH: old_bytes("README.md")}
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
    for rel in [r for r in out if r.endswith(".md") and r != ARCH]:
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
