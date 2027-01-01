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
import figures as G  # noqa: E402
import nav as N  # noqa: E402
P = F.P  # tools/press_data.py
import mobile_pictures as M  # noqa: E402
from verify_no_loss import ARCHIVE, archived, redact, split_text, has_cy  # noqa: E402

ROOT = F.ROOT
GEN = "tools/showcase/build_pages.py"
ARCH = ARCHIVE["README.md"]


def old():
    return old_bytes("README.md").decode("utf-8")


def _base_blob(name):
    if not F.has_base():
        sys.exit(f"base commit {F.base_ref()} missing from this clone: run `git fetch --unshallow` (the archived copy "
                 "is superseded and cannot stand in for the base)")
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{F.base_ref()}:{name}"], capture_output=True, check=True).stdout


def old_bytes(name):
    """A file as it was at the base commit, with the private-repository links of tools/showcase/redactions.json
    turned into plain text."""
    return redact(name, _base_blob(name))[0]


def archived_bytes(name):
    """The archived copy of `name`: old_bytes plus the superseded notice and blocks of tools/showcase/redactions.json."""
    return archived(name, _base_blob(name))[0]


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
    """First and last year of the time axis, from the data (used by the date tests and the catalog year jump)."""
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


def figure_svgs(f):
    """{path under guide/: svg}: the figures (desktop + phone twin, EN + RU) and the navigation icons, all drawn by
    tools/showcase/figures.py from this same `f` dict and piece list."""
    return G.build(f, F.pieces())


def alt(name, f, lang):
    """Alt text of a figure: subject, as-of date and the key counts (the full data is in the folded description)."""
    en, at, st = lang == "en", f["attribution"], f["status"]
    k = f["k"]
    return {
        "hero-banner": (f"ASRP Press Archive, {f['years']}, as of {f['as_of']}: {f['pieces']} entries drawn as a front page — above the fold {at['third-party']} pieces by other outlets; below it {at['asrp-publication']} ASRP publications, {f['venue']['asrp-channel']} on ASRP's own channels and {f['venue']['asrp-author-platform']} by ASRP authors on third-party platforms" if en else
                        f"Архив прессы ASRP, {f['years']}, на {f['as_of']}: записей {f['pieces']}, нарисованы как первая полоса — над сгибом материалы других изданий ({at['third-party']}); под ним публикации ASRP ({at['asrp-publication']}): на собственных каналах ASRP {f['venue']['asrp-channel']}, авторов ASRP на сторонних платформах {f['venue']['asrp-author-platform']}"),
        "outlets-languages": (f"Outlets and languages of the {f['pieces']} entries (as of {f['as_of']}) in three sections: third-party entries {f['venue']['third-party']}, ASRP's own channels {f['venue']['asrp-channel']}, ASRP authors on third-party platforms {f['venue']['asrp-author-platform']}; {st['not-found']} originals not found" if en else
                              f"Издания и языки записей ({f['pieces']}) на {f['as_of']} в трёх разделах: сторонние записи {f['venue']['third-party']}, собственные каналы ASRP {f['venue']['asrp-channel']}, авторы ASRP на сторонних платформах {f['venue']['asrp-author-platform']}; оригинал не найден у {st['not-found']}"),
        "what-is-kept": (f"What the archive keeps of each of the {f['pieces']} entries (as of {f['as_of']}): original opens {st['live']}, Russian text {f['full_text']}, machine translations {f['translated_en_es_de']}, labels {f['labels_on_pages']['third-party']} + {f['labels_on_pages']['asrp-publication']}" if en else
                         f"Что архив хранит о записях ({f['pieces']}) на {f['as_of']}: оригинал открывается у {st['live']}, русский текст у {f['full_text']}, машинные переводы у {f['translated_en_es_de']}, метки {f['labels_on_pages']['third-party']} + {f['labels_on_pages']['asrp-publication']}"),
        "what-it-rests-on": (f"What the {k['findings']} press findings rest on (as of {f['as_of']}): own words only {k['rests_on'].get('self', 0)}, evidence E0 {k['evidence_level']['E0']}, hub claims {k['claims_hold']} hold of {k['claims']}" if en else
                             f"На чём стоят выводы прессы ({k['findings']}) на {f['as_of']}: только собственные слова {k['rests_on'].get('self', 0)}, уровень E0 {k['evidence_level']['E0']}, утверждения хаба: держатся {k['claims_hold']} из {k['claims']}"),
    }[name]


def fig(name, f, lang, folder="guide/figures/"):
    return f"![{alt(name, f, lang)}]({folder}{name}.{lang}.svg)"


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
# (subject, short name for the link, EN application, RU application, applicant's repository)
KAZ = "https://github.com/denisbanchenko/Kazpatent_"
PATENTS = [
    ("Fractal Biomedical Hyperbolic Field System (FBHFS)", "FBHFS", "KZ 2025/1095.1", "KZ 2025/1095.1", KAZ + "Fractal_Biomedical_System_Patent"),
    ("ASRP.art", "ASRP.art", "KZ 2025/0592.1", "KZ 2025/0592.1", KAZ + "Axionetic_Sensing_Reactions_Platform_in_Art_Patent"),
    ("ASRP.drift", "ASRP.drift", "<!-- claim:s-press-app-drift -->KZ 2026/0347.1 (413554 was its incoming number)<!-- /claim:s-press-app-drift -->", "<!-- claim:s-press-app-drift -->KZ 2026/0347.1 (413554 — её входящий номер)<!-- /claim:s-press-app-drift -->",
     KAZ + "Advanced_Synchro_Resonance_Platform_For_Deep_Resonant_Patent"),
    ("GFS", "GFS", "<!-- claim:s-press-app-gfs -->KZ 2025/1096.1<!-- /claim:s-press-app-gfs -->", "<!-- claim:s-press-app-gfs -->KZ 2025/1096.1<!-- /claim:s-press-app-gfs -->", KAZ + "Global_Forecasting_System_Patent"),
    ("Biophotonic Neurodiagnostic", "Biophotonic Neurodiagnostic", "<!-- claim:s-press-app-biophotonic -->KZ 2025/1097.1<!-- /claim:s-press-app-biophotonic -->", "<!-- claim:s-press-app-biophotonic -->KZ 2025/1097.1<!-- /claim:s-press-app-biophotonic -->", KAZ + "Biophotonic_Neurodiagnostic_System_Patent"),
    ("Inspira-X", "Inspira-X", "<!-- claim:s-press-app-inspira -->KZ 2025/0914.1<!-- /claim:s-press-app-inspira -->", "<!-- claim:s-press-app-inspira -->KZ 2025/0914.1<!-- /claim:s-press-app-inspira -->", KAZ + "Inspira-X_Respiratory_Analysis_Patent"),
    ("Body Food System", None, "<!-- claim:s-press-bfs-copyright-not-patent -->no patent application documented; US Copyright registration TXu002116250, a copyright record, not a patent<!-- /claim:s-press-bfs-copyright-not-patent -->",
     "<!-- claim:s-press-bfs-copyright-not-patent -->заявка на патент документами не подтверждена; регистрация US Copyright TXu002116250 — запись об авторском праве, не патент<!-- /claim:s-press-bfs-copyright-not-patent -->", None),
]
# Public ASRP repositories this archive links (checked with `gh repo view --json visibility`: PUBLIC, 2026-12-19).
# Private ones are not listed; their names are never linked from a public page.
ECOSYSTEM = [  # descriptions as on the Research Hub's README; the two study repositories were linked by the old README
    ("ASRP_Research_Hub", "<!-- claim:s-press-hub-registry-definition -->the registry of ASRP studies, publications and patent applications<!-- /claim:s-press-hub-registry-definition -->; its JSON-LD names ASRP by the same ROR id as `data/press.jsonld`, so the two graphs join",
     "<!-- claim:s-press-hub-registry-definition -->реестр исследований, публикаций и патентных заявок ASRP<!-- /claim:s-press-hub-registry-definition -->; его JSON-LD называет ASRP тем же ROR-идентификатором, что и `data/press.jsonld`, поэтому графы связываются"),
    ("ASRP_Ecosystem_Marketing", "the ASRP ecosystem hub, covering what the group has built, what backs it, and how to partner or support",
     "хаб экосистемы ASRP: что построила группа, на чём это основано, как стать партнёром или поддержать"),
    ("ASRP_ASRP.media_Documents", "media catalogue, interviews, articles and research pieces about ASRP; asrp.media is also the source of the first entries' Russian texts",
     "медиакаталог, интервью, статьи и исследовательские материалы об ASRP; asrp.media — и источник русских текстов первых записей"),
    ("ASRP_Arcanum12th_Documents", "Arcanum 12th documents", "документы Arcanum 12th"),
    ("ASRP_UAP_Reverse_Engineering_Study", "UAP research hub", "Хаб исследований НАЯ"),
    ("ASRP_Hyperbolic_Field_Agricultural_Study", "hyperbolic-field plant and seed study", "Исследование влияния гиперболических полей на растения и семена"),
]
# Kazpatent status line of the patent table (in the fold at the foot of the README)
PATENT_STATUS = ("Status (Kazpatent cabinet snapshot of 2026-07-14): <!-- claim:s-press-applications-no-grant-snapshot -->applications at examination stages; no grant is documented.<!-- /claim:s-press-applications-no-grant-snapshot --> <!-- claim:s-press-pct-withdrawn -->The international application PCT/KZ2026/000010 (ASRP.art) has been deemed withdrawn since 2026-05-12.<!-- /claim:s-press-pct-withdrawn --> The reply deadline on the ASRP.drift application passed on 2026-08-18; its current status is not confirmed.",
                 "Состояние (снимок кабинета Казпатента на 2026-07-14): <!-- claim:s-press-applications-no-grant-snapshot -->заявки на стадиях экспертизы; выдача патента ни по одной не подтверждена.<!-- /claim:s-press-applications-no-grant-snapshot --> <!-- claim:s-press-pct-withdrawn -->Международная заявка PCT/KZ2026/000010 (ASRP.art) считается изъятой с 2026-05-12.<!-- /claim:s-press-pct-withdrawn --> Срок ответа по заявке ASRP.drift истёк 2026-08-18; её текущее состояние не подтверждено.")
HUB_PATENTS = f"{ORG_URL}/ASRP_Research_Hub/blob/main/docs/patents/README.md"
# The "Start here" table: (icon, EN label, EN line, RU label, RU line, EN target, RU target)
START = [
    ("publications", "Catalog of all {n} entries", "By date: outlet, link status, what the archive keeps",
     "Каталог всех записей ({n})", "По датам: издание, состояние ссылки, что хранит архив", "guide/CATALOG.md", "guide/CATALOG.ru.md"),
    ("registry", "Press mentions registry", "One folder per entry with its <code>meta.yaml</code>; by status, numbered",
     "Реестр упоминаний", "По папке на запись с её <code>meta.yaml</code>; по состоянию, с номерами", "press-mentions/README.md", "press-mentions/README.ru.md"),
    ("knowledge", "Knowledge views", "What each piece claims, what that rests on, which corpus claims hold",
     "Виды уголка знаний", "Что утверждает каждый материал, на что это опирается, какие утверждения о корпусе держатся",
     "guide/knowledge/README.md", "guide/knowledge/README.ru.md"),
    ("figures", "Figures", "Every drawn figure and every archived image", "Рисунки", "Каждый нарисованный рисунок и каждое сохранённое изображение",
     "guide/FIGURES.md", "guide/FIGURES.ru.md"),
    ("disclaimer", "Rights and NOTICE", "What ASRP licenses and what stays with each outlet; removal requests: <code>SECURITY.md</code>",
     "Права и NOTICE", "Что лицензирует ASRP и что остаётся у изданий; запросы на удаление: <code>SECURITY.ru.md</code>", "NOTICE.md", "NOTICE.md"),
    ("sitemap", "Site map and how this page is built", "Every page of the archive; how the pages are generated and checked",
     "Карта сайта и как собрана эта страница", "Каждая страница архива; как страницы собираются и проверяются", "guide/README.md", "guide/README.ru.md"),
    ("overview", "For AI agents", "<code>llms.txt</code>, <code>metadata.yaml</code>, <code>data/press.jsonld</code>, <code>press-mentions/index.json</code>; rules in <code>AGENTS.md</code>",
     "Для ИИ-агентов", "<code>llms.txt</code>, <code>metadata.yaml</code>, <code>data/press.jsonld</code>, <code>press-mentions/index.json</code>; правила в <code>AGENTS.md</code>",
     "llms.txt", "llms.txt"),
    ("ecosystem", "ASRP Research Hub", "The registry of ASRP studies, publications and patent applications",
     "ASRP Research Hub", "Реестр исследований, публикаций и патентных заявок ASRP", f"{ORG_URL}/ASRP_Research_Hub", f"{ORG_URL}/ASRP_Research_Hub"),
]


def anchor(a):
    return f'<a id="{a}"></a>'


# Ids of the H3 headings these sections had until 2026-12 (tests/showcase/anchors.json): the sections are flat now,
# the ids stay so inbound links still land. One list per language: GitHub derives the id from the heading text.
FLAT = {"en": {"security": ["data-classification"], "ecosystem": ["related-repositories"], "patents": ["patent-applications"],
               "contact": ["corporate-contact"]},
        "ru": {"security": ["классификация-данных"], "ecosystem": ["связанные-репозитории"], "patents": ["патентные-заявки"],
               "contact": ["корпоративные-контакты"]}}


def anchors(key, lang=None):
    return "".join(anchor(a) for a in LEGACY[key] + (FLAT[lang].get(key, []) if lang else []))


def start_here(lang, f, up=""):
    """The hub's icon "Start here" table as HTML: a fixed 56-unit icon cell keeps the 44 px icons at phone width."""
    en = lang == "en"
    rows = []
    for icon, l_en, d_en, l_ru, d_ru, t_en, t_ru in START:
        lab, d, tgt = (l_en, d_en, t_en) if en else (l_ru, d_ru, t_ru)
        tgt = tgt if tgt.startswith("http") else up + tgt
        rows.append(f'<tr><td width="56" align="center"><img src="{up}guide/icons/{icon}.svg" width="44" height="44" alt=""></td>'
                    f'<td><b><a href="{tgt}">{lab.format(n=f["pieces"])}</a></b><br>{d}</td></tr>')
    return "\n".join(["<table>"] + rows + ["</table>"])


def lead_counts(f, lang):
    st, at = f["status"], f["attribution"]
    if lang == "en":
        return (f"The [catalogue of {f['pieces']} entries](guide/CATALOG.md) covers {f['date_first']} to {f['date_last']}. "
                f"Other outlets contributed {at['third-party']} pieces and ASRP authors {at['asrp-publication']}. "
                f"Link check on {f['as_of']} — {st['live']} live, {st['not-found']} originals not found, {st['unverified']} links unchecked.")
    return (f"В [каталоге](guide/CATALOG.ru.md) {f['pieces']} {G.plural_ru(f['pieces'], 'запись', 'записи', 'записей')} "
            f"за период с {f['date_first']} по {f['date_last']}. На долю других редакций приходится {at['third-party']} материалов, "
            f"на долю авторов ASRP — {at['asrp-publication']}. При проверке {f['as_of']} открылось {st['live']} ссылок. "
            f"Не удалось найти оригиналы {st['not-found']} материалов. Ещё предстоит проверить {st['unverified']} ссылки.")


GEN_NOTE = f"<!-- generated by {GEN} from the repository files; do not edit by hand -->"


def classification(lang):
    """The previous README's data classification table, collapsed from four columns to two so it fits a phone. Only the
    PUBLIC row is kept: the other levels (lines 123-125) do not apply to this archive (waived in waivers.json)."""
    out = []
    for line in carry(120, 122, lang).split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if re.match(r"^-+$", cells[0]):
            out.append("|---|---|")
        else:
            out.append(f"| {cells[0]} | {' · '.join(cells[1:])} |")
    return "\n".join(out)


def build_readme(lang, f):
    en = lang == "en"
    st, at = f["status"], f["attribution"]
    sfx = "" if en else ".ru"
    T = [t for t, _ in NAV[lang]]
    p = ["**English | [Русский](README.ru.md)**" if en else "**[English](README.md) | Русский**", ""]
    p += ["# ASRP press archive" if en else "# Архив прессы ASRP", "", anchors("top"), "", GEN_NOTE, ""]
    p.append("**The archive includes articles that mention ASRP or quote its team, as well as work by ASRP authors.**" if en else
             "**В архиве собраны упоминания ASRP, комментарии участников команды в прессе и публикации наших авторов.**")
    p += ["", ("> **Third-party material, kept for the record.** Original wording, including inaccuracies, is preserved. Rights remain with the authors and outlets. Entries identify uncertain origins and label “ASRP publication” separately. Publications by ASRP authors are not independent coverage. A quotation from an ASRP representative is not independent confirmation." if en else
             "> **Материал третьего лица, приводится для архива.** Мы сохраняем исходный текст, включая возможные неточности. Права остаются у авторов и изданий. В карточках отмечены материалы с неустановленным происхождением и публикации ASRP. Публикации авторов ASRP не относятся к независимым материалам прессы. Цитата представителя ASRP в чужой статье сама по себе не подтверждает результат исследования.")]
    p += ["", '<div align="center">', "", ('<a href="guide/CATALOG.md"><picture><source media="(max-width: 600px)" srcset="guide/covers/cover-mobile.en.svg"><img src="guide/covers/cover.en.svg" width="100%" alt="A newspaper spread separates external coverage from writing by ASRP contributors."></picture></a>' if lang == "en" else
         '<a href="guide/CATALOG.ru.md"><picture><source media="(max-width: 600px)" srcset="guide/covers/cover-mobile.ru.svg"><img src="guide/covers/cover.ru.svg" width="100%" alt="Две полосы газетного разворота обозначают внешние публикации и тексты авторов ASRP."></picture></a>'), "", "</div>", ""]
    p += [lead_counts(f, lang), ""]
    from urllib.parse import urlsplit
    pieces = F.pieces()
    hosts = {urlsplit(x["url"]).hostname for x in pieces if x["url"]}
    named = {x["outlet"].lower() for x in pieces if not x["url"] and not x["no_publisher_page"]}
    unknown = sum(x["no_publisher_page"] for x in pieces)
    extra = ", ".join(sorted(named))
    missing = (f" ({extra})" if extra else "")
    p.append(f"Known outlets: {len(hosts | named)}. Links identify {len(hosts)} sites. "
             + (f"Other outlets are identified by name only{missing}. " if named else "")
             + f"Entries without an identified outlet: {unknown}." if en else
             f"Известных площадок — {len(hosts | named)}. Ссылки на оригиналы ведут на {len(hosts)} сайтов. "
             + (f"Для остальных сохранились названия без ссылок{missing}. " if named else "")
             + f"Записей без указания издания — {unknown}.")
    p.append("")
    example = "press-mentions/will-brainwave-synchronization-allow-for-shared-dreaming/"
    p += [f"[Phase Today on shared dreaming]({example})" if en else
          f"[Обзор Phase Today о совместных сновидениях]({example})", ""]
    p.append("[Browse by year](guide/CATALOG.md) · [AI assessment of independence](guide/ORIGINS.md) · [Source records](press-mentions/README.md)" if en else
             "[По годам](guide/CATALOG.ru.md) · [Оценка независимости с помощью ИИ](guide/ORIGINS.ru.md) · [Реестр источников](press-mentions/README.ru.md)")
    p.append("")
    p += ["<!-- asrp.memory:passport -->",
          f"> **Passport:** `{REPO}` · status `active` · classification `PUBLIC` · machine-readable: [`metadata.yaml`](./metadata.yaml) · [`data/press.jsonld`](data/press.jsonld)" if en else
          f"> **Паспорт:** `{REPO}` · статус `active` · классификация `PUBLIC` · машиночитаемо: [`metadata.yaml`](./metadata.yaml) · [`data/press.jsonld`](data/press.jsonld)", ""]
    p += ["## Start here" if en else "## С чего начать", "", anchor("navigation"), "", start_here(lang, f), ""]
    p.append(("**On this page:** " if en else "**На этой странице:** ") + " · ".join(f"[{t}](#{a})" for t, a in NAV[lang][:9]))
    p.append("")

    # -- what it is
    p += [f"## {T[0]}", "", anchors("what"), ""]
    yo, ud = len(f["year_only"]), len(f["undated"])
    vn = f["venue"]
    if en:
        p.append(f"Pieces that name ASRP, its people or its research (lucid dreaming, sleep science, neurotechnology): {at['third-party']} by other outlets and "
                 f"{at['asrp-publication']} by ASRP people or on ASRP's own channels (`attribution` in each `meta.yaml`): {vn['asrp-channel']} on ASRP's own channels and "
                 f"{vn['asrp-author-platform']} by ASRP authors on third-party platforms, which are not independent editorial coverage. Neither kind is an ASRP research result. "
                 f"They come from {f['outlets_confirmed']} sites, ASRP's own channels among them; for {st['not-found']} pieces the original outlet was not found ({'each' if f['no_publisher_page'] == st['not-found'] else f"{f['no_publisher_page']}"} marked “{P.NO_PUBLISHER_LABEL[0]}”). "
                 + (f"{yo} entries give only the year and {ud} has no date. " if (yo or ud) else "")
                 + f"Every number on this page is computed from the files by `{GEN}`.")
        p.append("")
        p.append("**Why it exists.** Press links rot. Each entry keeps the piece's metadata, a link to the original and, where the archive has it, the text, "
                 "whether or not the original still loads. The Russian texts of the first entries come from the database of ASRP's own site asrp.media (2026-07-09); "
                 "links were checked by web search on 2026-07-10 and by later passes, dated in each `meta.yaml`. English, Spanish and German texts are machine translations. "
                 "This is an archive, not an experimental study: it has no protocols and no results.")
    else:
        p.append(f"Материалы, где названы ASRP, её люди или её исследования (осознанные сновидения, сомнология, нейротехнологии): {at['third-party']} — других изданий, "
                 f"{at['asrp-publication']} — людей ASRP или собственных каналов ASRP (поле `attribution` в каждом `meta.yaml`): на собственных каналах ASRP — {vn['asrp-channel']}, "
                 f"авторов ASRP на сторонних платформах — {vn['asrp-author-platform']}; последние не являются независимыми редакционными публикациями. Ни те, ни другие не являются результатами исследований ASRP. "
                 f"Они взяты с {f['outlets_confirmed']} сайтов, среди них и собственные каналы ASRP; для {st['not-found']} материалов оригинальное издание не найдено ({'все помечены' if f['no_publisher_page'] == st['not-found'] else f"помечены: {f['no_publisher_page']}"} «{P.NO_PUBLISHER_LABEL[1]}»). "
                 + (f"У {yo} записей указан только год, у {ud} даты нет. " if (yo or ud) else "")
                 + f"Каждое число на этой странице вычислено по файлам скриптом `{GEN}`.")
        p.append("")
        p.append("**Зачем этот архив.** Ссылки на публикации со временем перестают открываться. Каждая запись хранит метаданные материала, ссылку на оригинал и, если он есть в архиве, текст — "
                 "независимо от того, открывается ли оригинал. Русские тексты первых записей взяты из базы данных собственного сайта ASRP asrp.media (2026-07-09); "
                 "ссылки проверены веб-поиском 2026-07-10 и последующими проходами, их даты — в каждом `meta.yaml`. Тексты на английском, испанском и немецком — машинные переводы. "
                 "Это архив, а не экспериментальное исследование: протоколов и результатов здесь нет.")
    p.append("")

    # -- find a piece
    p += [f"## {T[1]}", "", anchors("find"), ""]
    if en:
        p.append(f"- [guide/CATALOG.md](guide/CATALOG.md): all {f['pieces']} entries by date, with outlet, link status and what the archive keeps.")
        p.append(f"- [`press-mentions/README.md`](press-mentions/README.md): the registry by status and by number; {f['registered']} entries are listed in its machine-readable twin [`press-mentions/meta.yaml`](press-mentions/meta.yaml).")
        p.append("- [`press-mentions/`](press-mentions/): one folder per entry; [`press-mentions/index.json`](press-mentions/index.json): machine index (`scripts/build-index.mjs`); [`metadata.yaml`](metadata.yaml): the passport.")
        p.append(f"- [`data/press.jsonld`](data/press.jsonld): schema.org JSON-LD (Dataset and ItemList of all {f['pieces']} entries), written by `tools/build_jsonld.py`.")
    else:
        p.append(f"- [guide/CATALOG.ru.md](guide/CATALOG.ru.md): все записи ({f['pieces']}) по датам, с изданием, состоянием ссылки и тем, что хранит архив.")
        p.append(f"- [`press-mentions/README.ru.md`](press-mentions/README.ru.md) ([English](press-mentions/README.md)): реестр по состоянию и по номерам; в его машиночитаемом двойнике [`press-mentions/meta.yaml`](press-mentions/meta.yaml) записей: {f['registered']}.")
        p.append("- [`press-mentions/`](press-mentions/): по папке на запись; [`press-mentions/index.json`](press-mentions/index.json): машинный индекс (`scripts/build-index.mjs`); [`metadata.yaml`](metadata.yaml): паспорт.")
        p.append(f"- [`data/press.jsonld`](data/press.jsonld): JSON-LD schema.org (Dataset и ItemList всех записей, {f['pieces']}), его пишет `tools/build_jsonld.py`.")
    p += ["", fig("outlets-languages", f, lang), ""]

    p += [f"[Yearly comparison](guide/CATALOG.md#coverage-by-year-and-origin) · [SVG](guide/figures/hero-banner.{lang}.svg)" if en else
          f"[Сравнение по годам](guide/CATALOG.ru.md#публикации-по-годам-и-происхождению) · [SVG](guide/figures/hero-banner.{lang}.svg)", ""]
    # -- status
    p += [f"## {T[2]}", "", anchors("status"), ""]
    p.append(status_table(f, lang))
    p += ["", fig("what-is-kept", f, lang), ""]

    # -- check a claim
    p += [f"## {T[3]}", ""]
    p += ['<a href="guide/ORIGINS.md"><picture><source media="(max-width: 600px)" srcset="guide/reading/feature-mobile.svg"><img src="guide/reading/feature.svg" width="100%" alt="Where did the story originate? AI models classified each item by origin. The labels have not had human review. Explore the classification."></picture></a>' if en else
          '<a href="guide/ORIGINS.ru.md"><picture><source media="(max-width: 600px)" srcset="guide/reading/feature-mobile.ru.svg"><img src="guide/reading/feature.ru.svg" width="100%" alt="Чей это материал? Происхождение публикаций определяли ИИ-модели без проверки редактором. Посмотреть классификацию."></picture></a>', ""]
    if en:
        p.append("The knowledge corner (`knowledge/`) reads the pieces as a body: what each one states, what the statement rests on, and which statements about the whole corpus hold. A finding records what a piece says; it is not an ASRP result and not a verified fact.")
    else:
        p.append("Уголок знаний (`knowledge/`) читает материалы как целое: что утверждает каждый, на что опирается утверждение и какие утверждения о корпусе в целом держатся. Вывод записывает, что говорит материал; это не результат ASRP и не проверенный факт.")
    p += ["", knowledge_table(f, lang), "", fig("what-it-rests-on", f, lang), ""]
    if en:
        p.append("Views per piece and per claim: [guide/knowledge/README.md](guide/knowledge/README.md) (built by `tools/build_knowledge_views.py`). Records: [`knowledge/README.md`](knowledge/README.md), [`knowledge/hub.md`](knowledge/hub.md), [`knowledge/claims.yaml`](knowledge/claims.yaml).")
    else:
        p.append("Виды по материалам и утверждениям: [guide/knowledge/README.ru.md](guide/knowledge/README.ru.md) (собирает `tools/build_knowledge_views.py`). Записи: [`knowledge/README.md`](knowledge/README.md), [`knowledge/hub.md`](knowledge/hub.md), [`knowledge/claims.yaml`](knowledge/claims.yaml).")
    p.append("")

    # -- structure (the folder tree is on the site map, guide/README.md)
    p += [f"## {T[4]}", "", anchors("structure"), ""]
    c = (f["pieces"], f["full_text"], f["translated_en_es_de"], f["pieces_with_images"], f["images"])
    if en:
        p.append(f"One folder per entry in `press-mentions/<slug>/` ({c[0]}): `README.md` and `meta.yaml`, the Russian text `article.ru.md` ({c[1]} entries), "
                 f"machine translations `article.en|es|de.md` ({c[2]}) and images with an AI-written `meta.yaml` ({c[4]} images, {c[3]} entries). "
                 "`knowledge/` records what the pieces claim; `guide/` holds the catalog, figures, icons and views; `tools/` and `tests/` the generators and checks; "
                 "`archive/` the previous README, passport and registry. Everything outside `press-mentions/<slug>/` and `knowledge/` is generated. "
                 "Folder tree and every page: [guide/README.md](guide/README.md).")
    else:
        p.append(f"По папке на запись в `press-mentions/<slug>/` ({c[0]}): `README.md` и `meta.yaml`, русский текст `article.ru.md` (записей {c[1]}), "
                 f"машинные переводы `article.en|es|de.md` ({c[2]}) и изображения с `meta.yaml`, написанным ИИ (изображений {c[4]}, записей {c[3]}). "
                 "`knowledge/` записывает, что утверждают материалы; `guide/` — каталог, рисунки, значки и виды; `tools/` и `tests/` — генераторы и проверки; "
                 "`archive/` — прежние README, паспорт и реестр. Всё вне `press-mentions/<slug>/` и `knowledge/` генерируется. "
                 "Дерево папок и все страницы: [guide/README.ru.md](guide/README.ru.md).")
    p.append("")

    # -- security (the hub's form: one pointer; the old classification table is in the fold at the foot)
    p += [f"## {T[5]}", "", anchors("security", lang), ""]
    if en:
        p.append(f"How to report a problem or ask for a removal, and what never enters this repository: [SECURITY.md](SECURITY.md). "
                 "All content in this archive is **PUBLIC**: it reproduces press that was already published, and pieces ASRP published itself. "
                 "No private personal contact information of journalists or sources is stored beyond public bylines.")
    else:
        p.append(f"Как сообщить о проблеме или попросить удалить материал и что никогда не попадает в этот репозиторий: [SECURITY.ru.md](SECURITY.ru.md). "
                 "Всё содержимое этого архива относится к уровню **ПУБЛИЧНЫЙ**: он воспроизводит уже опубликованную прессу и материалы, которые опубликовала сама ASRP. "
                 "Частная контактная информация журналистов или источников не хранится сверх публичных подписей авторов.")
    p.append("")

    # -- ecosystem (the hub's list of public ASRP repositories, plus the study repositories the old README linked)
    p += [f"## {T[6]}", "", anchors("ecosystem", lang), ""]
    p.append("Machine-readable links to the ASRP ecosystem: [`.asrp/project.yaml`](.asrp/project.yaml). Public ASRP repositories:" if en else
             "Машиночитаемые ссылки на экосистему ASRP: [`.asrp/project.yaml`](.asrp/project.yaml). Публичные репозитории ASRP:")
    p.append("")
    p += [f"- [{r}]({ORG_URL}/{r}): {a if en else b}" for r, a, b in ECOSYSTEM]  # a list: the long names do not fit a phone table
    p.append(f"- [{REPO}]({ORG_URL}/{REPO}): {'Press archive (this repository)' if en else 'Архив прессы (этот репозиторий)'}")
    p.append("")
    p.append(f"All of them belong to the [AdvancedScientificResearchProjects]({ORG_URL}) organization on GitHub. Other ASRP repositories (research studies, hubs, knowledge bases) exist there; those that are private are not listed here. No private repository is implied to be open." if en else
             f"Все они принадлежат организации [AdvancedScientificResearchProjects]({ORG_URL}) на GitHub. Там есть и другие репозитории ASRP (исследования, хабы, базы знаний); приватные здесь не перечислены. Ни один приватный репозиторий не выдаётся за открытый.")
    p.append("")
    p.append(anchors("patents", lang))
    p.append(f"**Patent applications.** This press archive is not the subject of any patent application. The patent applications related to ASRP research, and the studies they rest on, are listed in the Research Hub: [Patent applications]({HUB_PATENTS}); <!-- claim:s-press-patents-are-applications -->they are applications, not granted patents<!-- /claim:s-press-patents-are-applications -->. The table that stood here is in the fold at the foot of this page." if en else
             f"**Патентные заявки.** Этот архив прессы не является предметом патентной заявки. Патентные заявки, связанные с исследованиями ASRP, и исследования, на которые они опираются, перечислены в научном хабе: [Патентные заявки]({HUB_PATENTS}); <!-- claim:s-press-patents-are-applications -->это заявки, а не выданные патенты<!-- /claim:s-press-patents-are-applications -->. Таблица, что стояла здесь, — в свёрнутом блоке внизу страницы.")
    p.append("")

    # -- licence (files: LICENSE, LICENSE-code; NOTICE.md and the per-entry labels are written by tools/attribution.py)
    p += [f"## {T[7]}", ""]
    if en:
        p.append("**Licence:** ASRP's own texts, metadata, indexes and README files: [CC BY 4.0](LICENSE) · code (`scripts/`, `tools/`, `tests/`): [MIT](LICENSE-code) · "
                 f"third-party material: not licensed by ASRP, rights stay with each author and outlet ([NOTICE.md](NOTICE.md) lists the {at['third-party']} third-party entries and the {at['asrp-publication']} ASRP publications) · "
                 "how to cite: [`CITATION.cff`](CITATION.cff).")
        p.append("")
        p.append("Copyright (c) 2021-2026 Advanced Scientific Research Projects LLC. Rights holders: write to info@asrp.tech (see NOTICE.md).")
    else:
        p.append("**Лицензия:** собственные тексты ASRP, метаданные, индексы и README — [CC BY 4.0](LICENSE) · код (`scripts/`, `tools/`, `tests/`) — [MIT](LICENSE-code) · "
                 f"материалы третьих лиц ASRP не лицензирует, права остаются у авторов и изданий (в [NOTICE.md](NOTICE.md) — записи третьих лиц ({at['third-party']}) и публикации ASRP ({at['asrp-publication']})) · "
                 "как цитировать: [`CITATION.cff`](CITATION.cff).")
        p.append("")
        p.append("Авторские права (c) 2021-2026 принадлежат Advanced Scientific Research Projects LLC. Правообладателям: пишите на info@asrp.tech (см. NOTICE.md).")
    p.append("")

    # -- contact (the hub's four-row table)
    p += [f"## {T[8]}", "", anchors("contact", lang), ""]
    p += ["| Field | Value |" if en else "| Поле | Значение |", "|---|---|"]
    if en:
        p += ["| **Organization** | Advanced Scientific Research Projects LLC (ASRP LLC), Florida, USA |",
              "| **In Kazakhstan** | ТОО «Перспективные научно-исследовательские разработки» (ТОО ПНИР), Republic of Kazakhstan: the address for patent correspondence |",
              "| **Website** | [asrp.tech](https://asrp.tech) |",
              f"| **E-mail** | info@asrp.tech — security issues and removal requests: see [SECURITY.md](SECURITY.md) |"]
    else:
        p += ["| **Организация** | Advanced Scientific Research Projects LLC (ASRP LLC), штат Флорида, США |",
              "| **В Казахстане** | ТОО «Перспективные научно-исследовательские разработки» (ТОО ПНИР), Республика Казахстан: адрес для патентной корреспонденции |",
              "| **Сайт** | [asrp.tech](https://asrp.tech) |",
              f"| **Эл. почта** | info@asrp.tech — уязвимости и просьбы об удалении: см. [SECURITY.ru.md](SECURITY.ru.md) |"]
    p.append("")

    # -- fold: what the previous README said in these sections, word for word (verify_no_loss H7 keeps every old
    #    segment on the page); the full previous page: archive/
    p += ["<details><summary>" + ("From the previous README: data classification, contact purposes, patent applications" if en else
                                  "Из прежнего README: классификация данных, назначение контактов, патентные заявки") + "</summary>", ""]
    p += [f"**{half(lines(118, 118)[0].lstrip('# '), lang)}**", "", classification(lang), ""]
    p += [f"**{half(lines(136, 136)[0].lstrip('# '), lang)}**: " + ("the list is in [ASRP ecosystem](#asrp-ecosystem)." if en else "список — в разделе [Экосистема ASRP](#экосистема-asrp)."), ""]
    p += [f"**{'Corporate contact: purposes' if en else 'Корпоративные контакты: назначение'}**", "", carry(188, 194, lang), ""]
    p += [f"**{'Patent applications' if en else 'Патентные заявки'}**", ""]
    p.append("This press archive is not the subject of any patent application: it is a record of media coverage. The table lists patent applications related to ASRP research, for cross-reference only. <!-- claim:s-press-applicants-individuals -->The applicants are individuals (the inventors); no assignment to an ASRP company is documented.<!-- /claim:s-press-applicants-individuals -->" if en else
             "Этот архив прессы не является предметом патентной заявки: это запись освещения в СМИ. В таблице — патентные заявки, связанные с исследованиями ASRP, только для перекрёстной ссылки. <!-- claim:s-press-applicants-individuals -->Заявители — физические лица (изобретатели); передача прав компании ASRP документами не оформлена.<!-- /claim:s-press-applicants-individuals -->")
    p.append("")
    p += ["| Subject | Application · repository of the applicant |" if en else "| Предмет | Заявка · репозиторий заявителя |", "|---|---|"]
    for name, short, a_en, a_ru, url in PATENTS:
        a = a_en if en else a_ru
        link = f"<br>[{'Applicant’s repository: ' if en else 'Репозиторий заявителя: '}{short}]({url})" if url else ""
        p.append(f"| **{name}** | {a}{link} |")
    p.append("")
    p.append(PATENT_STATUS[0] if en else PATENT_STATUS[1])
    p += ["", ("The whole previous page: [archive/](archive/)." if en else "Прежняя страница целиком: [archive/](archive/)."), "", "</details>", ""]

    # -- foot (the hub's: a rule, then one line; the old "How this page is built" / "Navigation index" anchors stay)
    p += ["---", ""]
    foot_ids = "".join(anchor(a) for _, a in NAV[lang][9:]) + anchors("nav")
    if en:
        p.append(foot_ids + f"**Last updated:** {f['as_of']} · [↑ Back to top](#asrp-press-archive) · [Catalog](guide/CATALOG.md) · "
                 "[Site map and how this page is built](guide/README.md) · [Русский](README.ru.md)")
        p += ["", "**Support:** if this work is valuable to you — [asrp.tech/en/patrons](https://asrp.tech/en/patrons)"]
    else:
        p.append(foot_ids + f"**Последнее обновление:** {f['as_of']} · [↑ Наверх](#архив-прессы-asrp) · [Каталог](guide/CATALOG.ru.md) · "
                 "[Карта сайта и как собрана эта страница](guide/README.ru.md) · [English](README.md)")
        p += ["", "**Поддержка:** если эта работа ценна для вас — [asrp.tech/en/patrons](https://asrp.tech/en/patrons)"]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(p)).rstrip("\n") + "\n"


def status_table(f, lang):
    st = f["status"]
    nr = ", ".join(f"`{s}`" for s in f["not_registered"])
    if lang == "en":
        rows = [
            ("Pieces (folders in `press-mentions/` with a `meta.yaml`)", f["pieces"], "`press-mentions/*/meta.yaml`"),
            ("Original link: page opened at check / not found / not checked yet", f"{st['live']} / {st['not-found']} / {st['unverified']}", "`status:` in each piece's `meta.yaml`"),
            ("Of the opened pages, same piece: confirmed / probable / not verified", f"{f['live_match']['confirmed']} / {f['live_match']['probable']} / {f['live_match']['not_verified']}", "`source_confidence:` of the `live` pieces"),
            ("Dates that differ from the live page", len(f["date_differs"]), "publication date in `status_note:` vs `date:` (the pieces: [catalog](guide/CATALOG.md))"),
            ("Russian text kept (`article.ru.md`)", f["full_text"], "files present in each piece folder"),
            ("Metadata and link only", f["metadata_only"], "pieces without `article.ru.md`"),
            ("Machine translations EN, ES, DE (`article.en/es/de.md`)", f["translated_en_es_de"], "files present"),
            ("Pieces with images", f"{f['pieces_with_images']} ({f['images']} images)", "`images/image-*` folders"),
            ("Dates", f"{f['date_first']} – {f['date_last']}", f"`date:`; year only: {len(f['year_only'])}, no date: {len(f['undated'])}"),
            (f"ASRP publications: on ASRP's own channels {f['venue']['asrp-channel']}, by ASRP authors on third-party platforms {f['venue']['asrp-author-platform']}", f["attribution"]["asrp-publication"], "`attribution: asrp-publication`; the split from the original link"),
            ("Listed in the registry `press-mentions/meta.yaml`", f["registered"], "`entities` of the registry"),
        ]
        head = "| What · computed from | Value |"
        after = f"Not listed in the registry yet: {nr}." if nr else "Every piece is listed in the registry."
    else:
        rows = [
            ("Материалы (папки в `press-mentions/` с `meta.yaml`)", f["pieces"], "`press-mentions/*/meta.yaml`"),
            ("Ссылка на оригинал: страница открылась при проверке / не найдена / ещё не проверена", f"{st['live']} / {st['not-found']} / {st['unverified']}", "поле `status:` в `meta.yaml` каждого материала"),
            ("Из открывшихся страниц тот же материал: подтверждено / вероятно / не проверено", f"{f['live_match']['confirmed']} / {f['live_match']['probable']} / {f['live_match']['not_verified']}", "`source_confidence:` у материалов `live`"),
            ("Даты, отличающиеся от живой страницы", len(f["date_differs"]), "дата публикации в `status_note:` и `date:` (сами материалы: [каталог](guide/CATALOG.ru.md))"),
            ("Русский текст сохранён (`article.ru.md`)", f["full_text"], "файлы в папке материала"),
            ("Только метаданные и ссылка", f["metadata_only"], "материалы без `article.ru.md`"),
            ("Машинные переводы EN, ES, DE (`article.en/es/de.md`)", f["translated_en_es_de"], "файлы в папке материала"),
            ("Материалы с изображениями", f"{f['pieces_with_images']} ({f['images']} — всего изображений)", "папки `images/image-*`"),
            ("Даты", f"{f['date_first']} – {f['date_last']}", f"`date:`; только год: {len(f['year_only'])}, без даты: {len(f['undated'])}"),
            (f"Публикации ASRP: на собственных каналах ASRP — {f['venue']['asrp-channel']}, авторов ASRP на сторонних платформах — {f['venue']['asrp-author-platform']}", f["attribution"]["asrp-publication"], "`attribution: asrp-publication`; разбивка — по ссылке на оригинал"),
            ("Перечислены в реестре `press-mentions/meta.yaml`", f["registered"], "`entities` реестра"),
        ]
        head = "| Что · откуда вычислено | Значение |"
        after = f"Ещё не внесены в реестр: {nr}." if nr else "Все материалы внесены в реестр."
    return two_col(head, rows) + "\n\n" + after


def two_col(head, rows):
    """A What / Value table that fits a phone: the source goes under the label (`<br>`), the value keeps its own
    cell (`| 34 |`), so the gate's number check (verify_no_loss H8) reads it as before."""
    # not <sub>: GitHub's stylesheet gives sub line-height 0, so a source that wraps overprints its own row
    return "\n".join([head, "|---|---:|"] + [f"| {a}<br>{c} | {b} |" for a, b, c in rows])


def knowledge_table(f, lang):
    k = f["k"]
    rs, ev, res = k["record_status"], k["evidence_level"], k["source_resolution"]
    hi = ev["E2"] + ev["E3"] + ev["E4"]
    if lang == "en":
        rows = [
            ("Pieces with a document record", k["documents"], "`knowledge/documents/*.yaml`"),
            ("Findings: what a piece says, one statement each", k["findings"], "`knowledge/findings/*.yaml`"),
            ("Record status documented / stated / open", f"{rs.get('proven', 0)} / {rs.get('stated', 0)} / {rs.get('open', 0)}", "`record_status`; documented (stored as `proven`) means a second agent confirmed the piece says it, not that it is true"),
            ("Evidence level E0 / E1 / E2–E4", f"{ev['E0']} / {ev['E1']} / {hi}", "`evidence_level`"),
            ("Sources the pieces cite", f"{k['sources']} ({res.get('resolved', 0)} resolved, {res.get('probable', 0)} probable, {res.get('unresolved', 0)} unresolved)", "`knowledge/sources.yaml`"),
            ("Hub claims about the whole corpus", f"{k['claims']} ({k['claims_hold']} hold as worded, {k['claims_pending']} await a check, {k['claims_open']} open)", "`knowledge/claims.yaml`, `verification.semantic`"),
        ]
        head = "| What · computed from | Value |"
    else:
        rows = [
            ("Материалы с записью документа", k["documents"], "`knowledge/documents/*.yaml`"),
            ("Выводы: что говорит материал, по одному утверждению", k["findings"], "`knowledge/findings/*.yaml`"),
            ("Статус записи: задокументировано / заявлено / открыто", f"{rs.get('proven', 0)} / {rs.get('stated', 0)} / {rs.get('open', 0)}", "`record_status`; «задокументировано» (в данных `proven`) значит, что второй агент подтвердил: материал это говорит, а не что это верно"),
            ("Уровень доказательства E0 / E1 / E2–E4", f"{ev['E0']} / {ev['E1']} / {hi}", "`evidence_level`"),
            ("Источники, на которые ссылаются материалы", f"{k['sources']} ({res.get('resolved', 0)} найдено, {res.get('probable', 0)} вероятно, {res.get('unresolved', 0)} не найдено)", "`knowledge/sources.yaml`"),
            ("Утверждения хаба о корпусе в целом", f"{k['claims']} ({k['claims_hold']} держатся в этой формулировке, {k['claims_pending']} ждут проверки, {k['claims_open']} открыты)", "`knowledge/claims.yaml`, `verification.semantic`"),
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


def attribution_tag(p, lang):
    """Tag for ASRP publications: own channel or ASRP author on a third-party platform (venue, tools/press_data.py)."""
    if p["attribution"] != "asrp-publication":
        return ""
    en, ru = P.VENUE_LABEL.get(p["venue"], ("ASRP publication", "публикация ASRP"))
    return en if lang == "en" else ru


def outlet_cell(p, lang):
    """The outlet, or the visible "Archived text — no publisher page found" label when no publisher page was found."""
    if p["no_publisher_page"]:
        return "**" + P.NO_PUBLISHER_LABEL[0 if lang == "en" else 1] + "**"
    return (p["outlet"] or "—").replace("|", "\\|")


def year_groups(f, lang):
    en = lang == "en"
    return [(y, y) for y in sorted(f["by_year"])] + ([(None, "No date" if en else "Без даты")] if f["undated"] else [])


def heading_id(h):
    return re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-")


def build_catalog(lang, f):
    en = lang == "en"
    page = "guide/CATALOG.md" if en else "guide/CATALOG.ru.md"
    reg = F.registered()
    L = N.page_head(page, lang, [], "Catalog of pieces" if en else "Каталог материалов", GEN, "press-mentions/*/meta.yaml")
    L += ["## Coverage by year and origin" if en else "## Публикации по годам и происхождению", "",
          fig("hero-banner", f, lang, "figures/"), ""]
    groups = year_groups(f, lang)
    if en:
        L += [f"All {f['pieces']} folders of `press-mentions/` with a `meta.yaml`, oldest first: {f['attribution']['third-party']} third-party pieces and {f['attribution']['asrp-publication']} ASRP publications. Status is the piece's own `status:` as of {f['as_of']} (live: the original page opened at the last check; not found: the original could not be resolved; not checked yet: no original link has been matched). Pieces whose original was not found and whose outlet is unknown show **{P.NO_PUBLISHER_LABEL[0]}** in place of the outlet. ASRP publications are tagged “{P.VENUE_LABEL['asrp-channel'][0]}” or “{P.VENUE_LABEL['asrp-author-platform'][0]}” (from the site or ASRP account of the original link). Nothing here is typed by hand.", ""]
    else:
        L += [f"Все папки `press-mentions/` с `meta.yaml` ({f['pieces']}), от старых к новым: материалов третьих лиц — {f['attribution']['third-party']}, публикаций ASRP — {f['attribution']['asrp-publication']}. Состояние — собственное поле `status:` материала на {f['as_of']} (живая: страница оригинала открылась при последней проверке; не найдена: оригинал не удалось найти; ещё не проверена: ссылка на оригинал не сопоставлена). У материалов, оригинал которых не найден и издание неизвестно, вместо издания стоит **{P.NO_PUBLISHER_LABEL[1]}**. Публикации ASRP помечены «{P.VENUE_LABEL['asrp-channel'][1]}» или «{P.VENUE_LABEL['asrp-author-platform'][1]}» (по сайту или аккаунту ASRP в ссылке на оригинал). Ничего не набрано вручную.", ""]
    L += [("**Years:** " if en else "**Годы:** ") + " · ".join(f"[{h}](#{heading_id(h)})" for _, h in groups), ""]
    for year, head in groups:
        L += [f"## {head}", ""]
        # two columns so the table fits a phone: the title, then one short line of facts
        L += (["| Date | Piece |", "|---|---|"] if en else ["| Дата | Материал |", "|---|---|"])
        for p in F.pieces():
            if (p["date"] or "")[:4] != (year or ""):
                continue
            title = (p["title_en"] if en else p["title_ru"]).replace("|", "\\|")
            outlet = outlet_cell(p, lang)
            orig = f"[{'original' if en else 'оригинал'}]({p['url']}): {fmt_status(p['status'], lang)}" if p["url"] else fmt_status(p["status"], lang)
            extra = [x for x in (attribution_tag(p, lang), ("not in the registry" if en else "нет в реестре") if p["slug"] not in reg else "") if x]
            facts = f"{outlet}{'' if p['no_publisher_page'] else ' · ' + orig}<br><sub>{kept(p, lang)}{''.join(' · ' + x for x in extra)}</sub>"
            L.append(f"| {p['date'] or '—'} | **[{title}](../press-mentions/{p['slug']}/)**<br>{facts} |")
        L.append("")
    if f["shared_urls"]:
        L += (["## Open points", "", "Two pieces carry the same original link; which page it belongs to is not settled:", ""] if en else
              ["## Открытые вопросы", "", "У двух материалов одна и та же ссылка на оригинал; какой странице она принадлежит, не решено:", ""])
        for u in f["shared_urls"]:
            L.append(f"- <{u}>: " + ", ".join(f"`{p['slug']}`" for p in F.pieces() if p["url"] == u))
        L.append("")
    return "\n".join(L + N.page_foot(page, lang)) + "\n"


FIGS = G.FIGS
FIG_DESC = {
    "hero-banner": ("The README banner, a front page: every entry by year, pieces by other outlets above the fold, ASRP publications below it (own channels and ASRP authors on third-party platforms, each with its own glyph)",
                    "Баннер README, первая полоса: каждая запись по годам, материалы других изданий над сгибом, публикации ASRP под ним (собственные каналы и авторы ASRP на сторонних платформах, у каждых свой значок)"),
    "outlets-languages": ("Every piece by outlet and language, in one section per venue; glyph = venue, fill = link status",
                          "Каждый материал по изданию и языку, раздел на каждый вид площадки; значок — площадка, заливка — состояние ссылки"),
    "what-is-kept": ("From the original to the archive copy and its translations; the labels counted on the entry pages",
                     "От оригинала к копии в архиве и её переводам; метки, посчитанные на страницах записей"),
    "what-it-rests-on": ("The findings by what each rests on; evidence levels; hub claims that hold vs open",
                         "Выводы по тому, на что опирается каждый; уровни доказательства; утверждения хаба"),
}
FIG_SRC = {"hero-banner": "`press-mentions/*/meta.yaml` (date, attribution)", "outlets-languages": "`press-mentions/*/meta.yaml`",
           "what-is-kept": "piece folders, entry `README.md` labels", "what-it-rests-on": "`knowledge/findings/`, `knowledge/sources.yaml`, `knowledge/claims.yaml`"}


def build_figures(lang, f):
    """Lists, not tables, so the page fits a phone; every path stays in backticks (verify_no_loss H13 reads them)."""
    en = lang == "en"
    page = "guide/FIGURES.md" if en else "guide/FIGURES.ru.md"
    ras = f["raster_files"]
    img_pieces = len({p.split("/")[1] for p in ras})
    L = N.page_head(page, lang, [], "Figures" if en else "Рисунки", GEN, "the repository files")
    if en:
        L += [f"Every image of the repository is reachable from here: the figures drawn for the README, the navigation icons and {len(ras)} raster images archived with the pieces (counted on disk). The previous README showed no image except four shields.io badges; the banner replaces them.", "",
              "## Drawn for the README", "",
              f"Drawn by `tools/showcase/figures.py` (called by `{GEN}`) from the same numbers the pages print, on the research hub's figure engine and `asrp-dark` theme (`tools/theme/asrp-dark.json`), in the hub's palette only (`tools/theme/press.json` names the press roles: violet masthead rule and kicker, gold as-of): a front page with a fold line, newspaper rules and one glyph per venue — cyan clipping for independent press, gold diamond for ASRP's own channels, gold diamond in a grey frame for ASRP authors on third-party platforms. Every text run is measured; the build stops when text would fall below 13 units (11 px in the 846 px column) or leave its box. Each figure is as of {f['as_of']}.", ""]
        for n in FIGS:
            L += [f"- `guide/figures/{n}.en.svg · guide/figures/{n}.ru.svg`: {FIG_DESC[n][0]}.",
                  f"  Data: {FIG_SRC[n]}. Shown in: README. Phone twin: `guide/figures/{PHONE_DIR}/{n}-mobile.en.svg · guide/figures/{PHONE_DIR}/{n}-mobile.ru.svg`."]
        L += ["- `guide/icons/*.svg`: navigation icons of the README \"Start here\" table (decorative, `alt=\"\"`), after the research hub's icon set.", "",
              "## On a phone", "",
              f"Each figure above has a portrait twin in `guide/figures/{PHONE_DIR}/`, drawn by the same code from the same data: 380 units wide, text at least 12 units = 11.3 px in the 358 px phone column. Pages show it through `<picture>` on screens up to 600 px wide; under each figure a folded block gives its description as text (`tools/showcase/mobile_pictures.py`). Every figure is a dark card of its own (asrp-dark), readable on both GitHub themes. What to check on a real phone: [qa/PHONE_CHECK.md](qa/PHONE_CHECK.md); the automated phone-width audit: [qa/mobile_audit.md](qa/mobile_audit.md).", "",
              "## Images archived with the pieces (not redrawn, not embedded)", "",
              "Photos downloaded from the original articles, one folder per image with a `meta.yaml` (AI-written description). They belong to their outlets.", "",
              f"- `press-mentions/*/images/image-*/`: {len(ras)} files, photos from {img_pieces} pieces.", ""]
    else:
        L += [f"Отсюда доступно каждое изображение репозитория: рисунки, нарисованные для README, значки навигации и растровые изображения, сохранённые вместе с материалами (посчитаны на диске): {len(ras)}. В прежнем README не было изображений, кроме четырёх значков shields.io; их заменил баннер.", "",
              "## Нарисовано для README", "",
              f"Рисует `tools/showcase/figures.py` (его вызывает `{GEN}`) по тем же числам, что печатают страницы, на движке рисунков научного хаба и его теме `asrp-dark` (`tools/theme/asrp-dark.json`), только в палитре хаба (`tools/theme/press.json` называет роли архива: фиолетовая линейка шапки и подпись, золотая дата): первая полоса с линией сгиба, газетные линейки и свой значок для каждого вида площадки — голубая вырезка для независимой прессы, золотой ромб для собственных каналов ASRP, золотой ромб в серой рамке для авторов ASRP на сторонних платформах. Каждая строка текста измеряется; сборка останавливается, если текст стал бы меньше 13 единиц (11 px в колонке 846 px) или вышел за свою рамку. Каждый рисунок — на {f['as_of']}.", ""]
        for n in FIGS:
            L += [f"- `guide/figures/{n}.en.svg · guide/figures/{n}.ru.svg`: {FIG_DESC[n][1]}.",
                  f"  Данные: {FIG_SRC[n]}. Где: README. Вариант для телефона: `guide/figures/{PHONE_DIR}/{n}-mobile.en.svg · guide/figures/{PHONE_DIR}/{n}-mobile.ru.svg`."]
        L += ["- `guide/icons/*.svg`: значки навигации таблицы «С чего начать» в README (декоративные, `alt=\"\"`), по набору значков научного хаба.", "",
              "## На телефоне", "",
              f"У каждого рисунка выше есть портретный двойник в `guide/figures/{PHONE_DIR}/`: его рисует тот же код по тем же данным — ширина 380 единиц, текст не меньше 12 единиц = 11,3 px в колонке телефона 358 px. Страницы показывают его через `<picture>` на экранах до 600 px; под каждым рисунком свёрнутый блок даёт его описание текстом (`tools/showcase/mobile_pictures.py`). Каждый рисунок — своя тёмная карточка (asrp-dark), читается в обеих темах GitHub. Что проверить на настоящем телефоне: [qa/PHONE_CHECK.ru.md](qa/PHONE_CHECK.ru.md); автоматический отчёт по ширине телефона: [qa/mobile_audit.md](qa/mobile_audit.md).", "",
              "## Изображения, сохранённые вместе с материалами (не перерисованы, не встроены)", "",
              "Фотографии со страниц оригинальных статей, по папке на изображение с `meta.yaml` (описание написано ИИ). Они принадлежат своим изданиям.", "",
              f"- `press-mentions/*/images/image-*/`: файлов — {len(ras)}, фотографии из материалов ({img_pieces}).", ""]
    for n in FIGS:
        L += [fig(n, f, lang, "figures/"), ""]
    return "\n".join(L + N.page_foot(page, lang)) + "\n"


def build_phone_check(lang, f):
    """A short list for a person with a phone in hand (after the ecosystem hub's docs/qa/PHONE_CHECK.md)."""
    en = lang == "en"
    page = "guide/qa/PHONE_CHECK.md" if en else "guide/qa/PHONE_CHECK.ru.md"
    crumbs = [N.link(page, "guide/FIGURES", lang, "Figures" if en else "Рисунки")]
    if en:
        L = N.page_head(page, lang, crumbs, "Checking on a phone", GEN, "the repository files")
        L += [f"What to open and what to look at. The automated check (`tools/showcase/mobile_audit.py`) draws the pages in a browser at 390 px width with a stylesheet that imitates GitHub; it does not replace a real phone or the GitHub app. This page is a short list for a person with a phone in hand. It takes about 10 minutes.", "",
              "## Where to look", "", "Check both ways; they show pages differently:", "",
              "1. The phone's browser, github.com.", "2. The GitHub app.", "", "In each, the light and the dark theme.", "",
              "## What to open", "",
              "1. The root `README.md`: the banner, the \"Start here\" icons, the figures and the two number tables.",
              f"2. `guide/CATALOG.md`: all {f['pieces']} pieces, one two-column table per year.",
              "3. `press-mentions/README.md`: the registry, a list per status and a two-column table.",
              "4. `guide/knowledge/README.md`: the longest page; the public brief and the hub claims are lists, the evidence map is two columns.",
              "5. `guide/FIGURES.md`: the figure list and the figures again.",
              "6. Any of them in Russian, for comparison.", "",
              "## What to look at", "",
              "- **Figures.** The portrait variant opens (380 units wide), not a shrunken desktop one. Text reads without zooming. Nothing is cut off at the edges.",
              "- **Icons.** The \"Start here\" icons stay about 44 px wide next to their links.",
              "- **Tables.** None of the generated tables runs off the right edge of the screen.",
              "- **Folded blocks.** The \"Figure description\" line opens on a tap and the text inside gives the figure's numbers.",
              "- **Links.** The language switch on line 1, the section bar and the breadcrumb trail of every generated page lead where they should.",
              "- **Themes.** Every figure is a dark card of its own (asrp-dark), readable on both GitHub themes.", "",
              "## Known in advance", "",
              "- The folder tree on the site map (`guide/README.md`) scrolls sideways on a phone. The audit lists it.",
              "- Find-in-page does not find text inside a folded block until the block is opened.", "",
              "## How to report a problem", "",
              "A screenshot and three facts: the page, the way of viewing (browser or app), the theme. That is enough to reproduce it.", "",
              "Automated report: [mobile_audit.md](mobile_audit.md)."]
    else:
        L = N.page_head(page, lang, crumbs, "Проверка на телефоне", GEN, "файлов репозитория")
        L += [f"Что открыть и на что смотреть. Автоматическая проверка (`tools/showcase/mobile_audit.py`) рисует страницы в браузере шириной 390 px со стилями, похожими на GitHub; она не заменяет настоящий телефон и приложение GitHub. Эта страница — короткий список для человека с телефоном в руках. Около 10 минут.", "",
              "## Где смотреть", "", "Проверьте обоими способами, они показывают страницы по-разному:", "",
              "1. Браузер телефона, github.com.", "2. Приложение GitHub.", "", "В каждом — светлая и тёмная тема.", "",
              "## Что открыть", "",
              "1. Корневой `README.ru.md`: баннер, значки «С чего начать», рисунки и две таблицы с числами.",
              f"2. `guide/CATALOG.ru.md`: все материалы ({f['pieces']}), по таблице в два столбца на год.",
              "3. `press-mentions/README.ru.md`: реестр, список по каждому состоянию и таблица в два столбца.",
              "4. `guide/knowledge/README.ru.md`: самая длинная страница; публичный бриф и утверждения хаба — списки, карта доказательств — два столбца.",
              "5. `guide/FIGURES.ru.md`: список рисунков и сами рисунки.",
              "6. Любую из них по-английски, для сравнения.", "",
              "## На что смотреть", "",
              "- **Рисунки.** Открывается портретный вариант (ширина 380 единиц), а не уменьшенный настольный. Текст читается без увеличения. Ничего не обрезано по краям.",
              "- **Значки.** Значки «С чего начать» остаются шириной около 44 px рядом со ссылками.",
              "- **Таблицы.** Ни одна сгенерированная таблица не уходит за правый край экрана.",
              "- **Свёрнутые блоки.** Строка «Описание рисунка» раскрывается касанием, текст внутри даёт числа рисунка.",
              "- **Ссылки.** Переключатель языка в первой строке, строка разделов и цепочка «хлебных крошек» каждой сгенерированной страницы ведут куда нужно.",
              "- **Темы.** Каждый рисунок — своя тёмная карточка (asrp-dark), читается в обеих темах GitHub.", "",
              "## Известно заранее", "",
              "- Дерево папок на карте сайта (`guide/README.ru.md`) на телефоне прокручивается вбок. Отчёт его перечисляет.",
              "- Поиск по странице не находит текст внутри свёрнутого блока, пока блок не раскрыт.", "",
              "## Как сообщить о проблеме", "",
              "Снимок экрана и три факта: страница, способ просмотра (браузер или приложение), тема. Этого достаточно, чтобы воспроизвести.", "",
              "Автоматический отчёт: [mobile_audit.md](mobile_audit.md)."]
    return "\n".join(L + N.page_foot(page, lang)) + "\n"


def tree(f, lang):
    c = (f["pieces"], f["full_text"], f["translated_en_es_de"], f["pieces_with_images"], f["images"])
    if lang == "en":
        return [f"{REPO}/",
                "├── README.md, README.ru.md     # front page and its Russian twin",
                "├── metadata.yaml, data/        # passport and schema.org JSON-LD",
                "├── press-mentions/",
                "│   ├── README(.ru).md, meta.yaml  # the registry",
                "│   ├── index.json              # machine index",
                f"│   └── <slug>/                 # one folder per entry: {c[0]}",
                "│       ├── README.md, meta.yaml",
                f"│       ├── article.ru.md       # Russian text: {c[1]} entries",
                f"│       ├── article.en|es|de.md # machine translations: {c[2]}",
                f"│       └── images/image-NN/    # {c[4]} images, {c[3]} entries",
                "├── knowledge/                  # what the pieces claim",
                "├── guide/                      # catalog, figures, icons, views",
                "├── tools/, tests/              # generators and checks",
                "└── archive/                    # previous README, passport, registry"]
    return [f"{REPO}/",
            "├── README.md, README.ru.md     # главная страница и её двойник",
            "├── metadata.yaml, data/        # паспорт и JSON-LD schema.org",
            "├── press-mentions/",
            "│   ├── README(.ru).md, meta.yaml  # реестр",
            "│   ├── index.json              # машинный индекс",
            f"│   └── <slug>/                 # по папке на запись: {c[0]}",
            "│       ├── README.md, meta.yaml",
            f"│       ├── article.ru.md       # русский текст: записей {c[1]}",
            f"│       ├── article.en|es|de.md # машинные переводы: {c[2]}",
            f"│       └── images/image-NN/    # изображений {c[4]}, записей {c[3]}",
            "├── knowledge/                  # что утверждают материалы",
            "├── guide/                      # каталог, рисунки, значки, виды",
            "├── tools/, tests/              # генераторы и проверки",
            "└── archive/                    # прежние README, паспорт, реестр"]


def build_sitemap(lang, f):
    """guide/README(.ru).md: every page of the archive, how the pages are built and checked (moved from the README),
    and the previous README's navigation index (its section links, now leading into the README)."""
    en = lang == "en"
    page = "guide/README.md" if en else "guide/README.ru.md"
    T = [t for t, _ in NAV[lang]]
    L = N.page_head(page, lang, [], "Site map and how the pages are built" if en else "Карта сайта и как собраны страницы", GEN, "the repository files")
    r = lambda base, label: N.link(page, base, lang, label)  # noqa: E731
    if en:
        L += ["## Every page", "",
              f"- {r('README', 'README')}: the front page; banner, start here, status and the rules of the archive.",
              f"- {r('guide/CATALOG', 'Catalog')}: all {f['pieces']} entries by year.",
              f"- {r('guide/ORIGINS', 'How many independent sources')}: which entries count and how.",
              f"- {r('press-mentions/README', 'Registry')}: the entries by status and by number; machine-readable [`press-mentions/meta.yaml`](../press-mentions/meta.yaml) and [`press-mentions/index.json`](../press-mentions/index.json).",
              f"- One page per entry: `press-mentions/<slug>/README.md` with its label, and `article.<lang>.md` where the text is kept.",
              f"- {r('guide/knowledge/README', 'Knowledge views')} and their [change feed](knowledge/changes.md); the records: [`knowledge/README.md`](../knowledge/README.md), [`knowledge/hub.md`](../knowledge/hub.md).",
              f"- {r('guide/FIGURES', 'Figures')}, [checking on a phone](qa/PHONE_CHECK.md) and the [phone-width audit](qa/mobile_audit.md).",
              "- Rights: [LICENSE](../LICENSE) (CC BY 4.0), [LICENSE-code](../LICENSE-code) (MIT), [NOTICE.md](../NOTICE.md); [SECURITY.md](../SECURITY.md), [CONTRIBUTING.md](../CONTRIBUTING.md).",
              "- For agents: [`llms.txt`](../llms.txt), [`AGENTS.md`](../AGENTS.md), [`metadata.yaml`](../metadata.yaml), [`data/press.jsonld`](../data/press.jsonld), [`CITATION.cff`](../CITATION.cff), [`guide/counts.json`](counts.json).",
              f"- [`archive/`](../archive/): the previous README ([superseded: {ARCH}](../{ARCH})), passport and hand-kept registry.", ""]
    else:
        L += ["## Все страницы", "",
              f"- {r('README', 'README')}: главная страница; баннер, с чего начать, состояние и правила архива.",
              f"- {r('guide/CATALOG', 'Каталог')}: все записи ({f['pieces']}) по годам.",
              f"- {r('guide/ORIGINS', 'Сколько независимых источников')}: какие записи засчитаны и как.",
              f"- {r('press-mentions/README', 'Реестр')}: записи по состоянию и по номерам; машиночитаемо: [`press-mentions/meta.yaml`](../press-mentions/meta.yaml) и [`press-mentions/index.json`](../press-mentions/index.json).",
              f"- Страница каждой записи: `press-mentions/<slug>/README.md` с её меткой и `article.<lang>.md`, где текст сохранён.",
              f"- {r('guide/knowledge/README', 'Виды уголка знаний')} и их [лента изменений](knowledge/changes.md); записи: [`knowledge/README.md`](../knowledge/README.md), [`knowledge/hub.md`](../knowledge/hub.md).",
              f"- {r('guide/FIGURES', 'Рисунки')}, [проверка на телефоне](qa/PHONE_CHECK.ru.md) и [отчёт по ширине телефона](qa/mobile_audit.md).",
              "- Права: [LICENSE](../LICENSE) (CC BY 4.0), [LICENSE-code](../LICENSE-code) (MIT), [NOTICE.md](../NOTICE.md); [SECURITY.ru.md](../SECURITY.ru.md), [CONTRIBUTING.ru.md](../CONTRIBUTING.ru.md).",
              "- Для агентов: [`llms.txt`](../llms.txt), [`AGENTS.md`](../AGENTS.md), [`metadata.yaml`](../metadata.yaml), [`data/press.jsonld`](../data/press.jsonld), [`CITATION.cff`](../CITATION.cff), [`guide/counts.json`](counts.json).",
              f"- [`archive/`](../archive/): прежние README ([заменён: {ARCH}](../{ARCH})), паспорт и реестр, который вёлся вручную.", ""]
    L += ["## Folder tree" if en else "## Дерево папок", "", "```"] + tree(f, lang) + ["```", ""]
    L += [f"## {T[9]}", "", anchor(NAV[lang][9][1]), ""]
    if en:
        L.append(f"The README, its Russian twin, the registry pair `press-mentions/README(.ru).md`, `metadata.yaml`, `guide/` and the figures are generated by `{GEN}` from the repository files; do not edit them by hand. "
                 f"`python3 -I tools/showcase/verify_no_loss.py` checks this layer against its base commit `{F.BASE_SHORT}` (main before the layer): every other file outside the content folders `press-mentions/` and `knowledge/` is byte-identical; "
                 "the previous README and passport are archived byte for byte in [`archive/`](../archive/), except that links to private repositories are plain text, a “superseded” notice is on top and the outdated patent and organization statements are replaced by one line each (all listed in `tools/showcase/redactions.json`); every link, every anchor and every English or Russian half of each old line is present on the README or its Russian twin, or is waived with a reason in `tools/showcase/waivers.json`. "
                 "New entries in the content folders do not trip the check. Build: `python3 tools/showcase/build_pages.py` and `python3 tools/build_knowledge_views.py` (each with `--check`). Tests: `python3 -m unittest discover -s tests/showcase`. "
                 "On a phone each figure shows its portrait twin and a folded text description (`tools/showcase/mobile_pictures.py`); what to check by hand: [qa/PHONE_CHECK.md](qa/PHONE_CHECK.md).")
    else:
        L.append(f"README, его английский двойник, пара реестра `press-mentions/README(.ru).md`, `metadata.yaml`, `guide/` и рисунки собирает `{GEN}` из файлов репозитория; вручную их не правят. "
                 f"`python3 -I tools/showcase/verify_no_loss.py` проверяет этот слой относительно базового коммита `{F.BASE_SHORT}` (main до слоя): все прочие файлы вне папок содержимого `press-mentions/` и `knowledge/` совпадают побайтно; "
                 "прежние README и паспорт лежат в [`archive/`](../archive/) без изменений, кроме трёх правок: ссылки на закрытые репозитории заменены простым текстом, сверху стоит пометка «заменено», а устаревшие сведения о патентах и организации заменены одной строкой каждое (всё перечислено в `tools/showcase/redactions.json`); каждая ссылка, каждый якорь и каждая английская или русская половина каждой старой строки есть в README или в его английском двойнике, либо снята с проверки с причиной в `tools/showcase/waivers.json`. "
                 "Новые записи в папках содержимого проверку не ломают. Сборка: `python3 tools/showcase/build_pages.py` и `python3 tools/build_knowledge_views.py` (у каждого есть `--check`). Тесты: `python3 -m unittest discover -s tests/showcase`. "
                 "На телефоне каждый рисунок показывает свой портретный двойник и свёрнутое текстовое описание (`tools/showcase/mobile_pictures.py`); что проверить вручную: [qa/PHONE_CHECK.ru.md](qa/PHONE_CHECK.ru.md).")
    L += ["", f"## {T[10]}", "", anchor(NAV[lang][10][1]), ""]
    L.append("The previous README's section links, now leading into the README:" if en else "Ссылки на разделы прежнего README, теперь ведут в README:")
    L.append("")
    readme = "../README.md" if en else "../README.ru.md"
    legacy_nav = [(T[0], "overview--обзор"), (T[1], "press-mentions-registry--реестр-упоминаний-прессы"),
                  (T[2], "status-breakdown--разбивка-по-статусам"), (T[4], "structure--структура"), (T[5], "security--безопасность"),
                  (T[6], "asrp-ecosystem--экосистема-asrp"), (T[8], "contact--контакты")]
    L.append(" · ".join(f"[{t}]({readme}#{a})" for t, a in legacy_nav))
    return "\n".join(L + N.page_foot(page, lang)) + "\n"


# ---------------------------------------------------------------------------------------------- registry
REG_IDS = ["press-mentions--упоминания-в-прессе", "note-on-full-text-entries--примечание-о-записях-с-полным-текстом",
           "by-status--по-статусу", "full-registry--полный-реестр", "confirmed-original-outlets--подтверждённые-оригинальные-издания"]
REG_GROUPS = [(("live", True), "Live, full text archived", "Живая, полный текст в архиве"),
              (("live", False), "Live, metadata and link only", "Живая, только метаданные и ссылка"),
              (("unverified", True), "Not checked yet, Russian text archived", "Ещё не проверена, русский текст в архиве"),
              (("unverified", False), "Not checked yet, metadata and link only", "Ещё не проверена, только метаданные и ссылка"),
              (("not-found", True), "Original not found, text archived", "Оригинал не найден, текст в архиве"),
              (("not-found", False), "Original not found, metadata only", "Оригинал не найден, только метаданные")]
REG_HAND = "archive/press-mentions_README_hand-kept_6c19bd2.md"


def reg_status(p, lang):
    s = fmt_status(p["status"], lang)
    return s + ("" if p["full_text"] else (", metadata only" if lang == "en" else ", только метаданные"))


def build_registry(lang, f):
    """press-mentions/README(.ru).md: the registry as a generated EN/RU pair (it was one hand-kept bilingual page with a
    five-column table; that page is kept in archive/)."""
    en = lang == "en"
    page = "press-mentions/README.md" if en else "press-mentions/README.ru.md"
    st, at = f["status"], f["attribution"]
    L = N.page_head(page, lang, [], "Press mentions registry" if en else "Реестр упоминаний в прессе", GEN, "press-mentions/*/meta.yaml")
    L += ["".join(anchor(a) for a in REG_IDS), ""]
    if en:
        L += [f"{f['pieces']} entries, {f['date_first']} to {f['date_last']}: {at['third-party']} third-party pieces and {at['asrp-publication']} ASRP publications ({f['venue']['asrp-channel']} on ASRP's own channels, {f['venue']['asrp-author-platform']} by ASRP authors on third-party platforms, not independent editorial coverage); link to the original as of {f['as_of']}: "
              f"{st['live']} live, {st['not-found']} not found, {st['unverified']} not checked yet. Each entry is a folder `press-mentions/<slug>/` with a short `README.md` and a structured `meta.yaml`; "
              f"the machine-readable lists are [`meta.yaml`](meta.yaml) ({f['registered']} entries) and [`index.json`](index.json). The same entries by year: {N.link(page, 'guide/CATALOG', lang, 'catalog')}. {N.link(page, 'guide/ORIGINS', lang, 'How many of them are independent sources')}.", ""]
    else:
        L += [f"Записей: {f['pieces']}, с {f['date_first']} по {f['date_last']}: материалов третьих лиц — {at['third-party']}, публикаций ASRP — {at['asrp-publication']} (на собственных каналах ASRP — {f['venue']['asrp-channel']}, авторов ASRP на сторонних платформах, не независимых редакционных публикаций — {f['venue']['asrp-author-platform']}); ссылка на оригинал на {f['as_of']}: "
              f"жива — {st['live']}, не найдена — {st['not-found']}, ещё не проверена — {st['unverified']}. Каждая запись — папка `press-mentions/<slug>/` с кратким `README.md` и структурированным `meta.yaml`; "
              f"машиночитаемые списки — [`meta.yaml`](meta.yaml) (записей: {f['registered']}) и [`index.json`](index.json). Те же записи по годам: {N.link(page, 'guide/CATALOG', lang, 'каталог')}. {N.link(page, 'guide/ORIGINS', lang, 'Сколько из них независимых источников')}.", ""]
    pieces = F.pieces()
    L += ["## By status" if en else "## По состоянию", ""]
    for key, h_en, h_ru in REG_GROUPS:
        g = [p for p in pieces if (p["status"], p["full_text"]) == key]
        if not g:
            continue
        L += [f"### {h_en if en else h_ru} ({len(g)})", ""]
        for p in g:
            tag = attribution_tag(p, lang)
            L.append(f"- [{p['title_en'] if en else p['title_ru']}]({p['slug']}/) — {outlet_cell(p, lang)} · {p['date'] or ('no date' if en else 'без даты')}" + (f" · {tag}" if tag else ""))
        L.append("")
    L += ["## Full registry" if en else "## Полный реестр", ""]
    L += ["| Piece | Status |" if en else "| Материал | Состояние |", "|---|---|"]
    for i, p in enumerate(pieces, 1):
        title = (p["title_en"] if en else p["title_ru"]).replace("|", "\\|")
        sub = " · ".join(x for x in (outlet_cell(p, lang), p["date"] or ("no date" if en else "без даты"), attribution_tag(p, lang)) if x)
        L.append(f"| {i}. [{title}]({p['slug']}/)<br><sub>{sub}</sub> | {reg_status(p, lang)} |")
    L.append("")
    probable = [p["slug"] for p in pieces if p["status"] == "live" and p["confidence"] == "probable"]
    L += ["## Outlets" if en else "## Издания", ""]
    per = ", ".join(f"{r} {n}" for r, n in f["by_outlet"].items() if r != "not-found")
    if en:
        L += [f"Site of the original, pieces per site ({f['outlets_confirmed']} sites, ASRP's own channels among them): {per}; original not found: {st['not-found']}. "
              "Outlet names and dates are as recorded in each entry's `meta.yaml`"
              + (f"; {len(probable)} live matches are probable, not confirmed by text: " + ", ".join(f"`{s}`" for s in probable) if probable else "") + ".", ""]
    else:
        L += [f"Сайт оригинала, материалов на сайт (сайтов: {f['outlets_confirmed']}, среди них собственные каналы ASRP): {per}; оригинал не найден: {st['not-found']}. "
              "Названия изданий и даты приведены так, как записаны в `meta.yaml` каждой записи"
              + (f"; совпадения ({len(probable)}) вероятны, но не подтверждены сравнением текста: " + ", ".join(f"`{s}`" for s in probable) if probable else "") + ".", ""]
    L += ["## Note on full-text entries" if en else "## Примечание о записях с полным текстом", ""]
    if en:
        L += ["The Russian text of the first 23 entries came from ASRP's own `asrp.media` publication records, content the organization already held (2026-07-09); "
              "their EN, ES and DE files are machine translations (2026-07-10). Entries whose original was confirmed only by opening the outlet's page carry metadata, "
              "status and a link, not the text: archiving freshly fetched third-party journalism in full was out of scope. "
              f"The hand-kept registry this page replaces is archived as [`{REG_HAND}`](../{REG_HAND}).", ""]
    else:
        L += ["Русский текст первых 23 записей взят из собственных записей публикаций `asrp.media` — контента, который уже был у организации (2026-07-09); "
              "их файлы EN, ES и DE — машинные переводы (2026-07-10). Записи, оригинал которых подтверждён только открытием страницы издания, содержат метаданные, "
              "состояние и ссылку, а не текст: архивировать заново загруженную стороннюю журналистику целиком было вне задачи. "
              f"Реестр, который вёлся вручную и который заменила эта страница, лежит в архиве: [`{REG_HAND}`](../{REG_HAND}).", ""]
    return "\n".join(L + N.page_foot(page, lang)) + "\n"


# ---------------------------------------------------------------------------------------------- hand pages: crumb line
NAV_MARK = "<!-- nav: tools/showcase/build_pages.py -->"
HAND_CRUMBS = {
    "knowledge/README.md": "[ASRP press archive](../README.md) › **Knowledge corner (records)** · readable views: [Knowledge views](../guide/knowledge/README.md) · [Виды знаний](../guide/knowledge/README.ru.md)",
    "knowledge/hub.md": "[ASRP press archive](../README.md) › [Knowledge corner](README.md) › **Hub map (snapshot 2026-12-09)**",
}


def hand_crumbs():
    """Line 1 of the hand-kept knowledge pages: a way back to the root. Rewritten when it carries NAV_MARK, inserted
    otherwise; --check then keeps it current if a pipeline rewrites the page."""
    out = {}
    for rel, crumb in HAND_CRUMBS.items():
        p = ROOT / rel
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        first, _, rest = text.partition("\n")
        body = rest.lstrip("\n") if NAV_MARK in first else text
        out[rel] = f"{crumb} {NAV_MARK}\n\n{body}"
    return out


def build_metadata(f):
    """The repository passport metadata.yaml: fixed fields plus the counts and dates computed from the files."""
    st = f["status"]
    q = lambda s: json.dumps(s, ensure_ascii=False)  # noqa: E731  (a JSON string is a valid YAML scalar)
    by_year = "\n".join(f"    {q(y)}: {n}" for y, n in f["by_year"].items())
    related = "\n".join(f"  - {ORG_URL}/{r}" for r, _, _ in ECOSYSTEM)
    return f"""# Machine-readable passport of ASRP_ASRP.press_Documents.
# Generated by {GEN} from the repository files; do not edit by hand (fix the generator and rerun it).
# The previous hand-written passport is kept in {ARCHIVE['metadata.yaml']} (superseded; outdated statements redacted, see tools/showcase/redactions.json).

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
  Archive of third-party press coverage of ASRP (Advanced Scientific Research
  Projects) and of publications by ASRP authors, kept for the record: media pieces that name
  the organization, its people or its research (lucid dreaming, sleep science,
  neurotechnology), {f['date_first'][:4]}–{f['date_last'][:4]}.
description_ru: >-
  Архив сторонней прессы об ASRP (Advanced Scientific Research Projects) и
  публикаций авторов ASRP, хранимых для архива: материалы СМИ, где названы организация,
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
  third_party: {f['attribution']['third-party']}                # attribution: third-party (one source: the attribution field)
  asrp_publication: {f['attribution']['asrp-publication']}           # attribution: asrp-publication (ASRP's own columns, interviews, posts)
  asrp_own_channel: {f['venue']['asrp-channel']}            # of them on ASRP's own sites or accounts ({", ".join(f['venue_hosts']['asrp-channel'])})
  asrp_author_third_party_platform: {f['venue']['asrp-author-platform']}  # of them by ASRP authors on third-party platforms (not independent editorial coverage)
  archived_text_no_publisher_page: {f['no_publisher_page']}   # status not-found, outlet "not found (self-hosted only)"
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

related_repositories:         # public ASRP repositories (gh repo view --json visibility: PUBLIC, 2026-12-19)
{related}

registry:
  readme: "press-mentions/README.md"
  readme_ru: "press-mentions/README.ru.md"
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
    out = {arch: archived_bytes(name) for name, arch in ARCHIVE.items()}
    out["metadata.yaml"] = build_metadata(f)
    for name, svg in figure_svgs(f).items():
        out[f"guide/{name}"] = svg
    out["README.md"] = build_readme("en", f)
    out["README.ru.md"] = build_readme("ru", f)
    for lang, sfx in (("en", ""), ("ru", ".ru")):
        out[f"guide/README{sfx}.md"] = build_sitemap(lang, f)
        out[f"guide/CATALOG{sfx}.md"] = build_catalog(lang, f)
        out[f"guide/FIGURES{sfx}.md"] = build_figures(lang, f)
        out[f"guide/qa/PHONE_CHECK{sfx}.md"] = build_phone_check(lang, f)
        out[f"press-mentions/README{sfx}.md"] = build_registry(lang, f)
    out["guide/counts.json"] = counts_json(f)
    # phone layout: figures offer their portrait twin through <picture>, with a folded text equivalent (mobile_pictures)
    M.PENDING.clear()
    M.PENDING.update({(ROOT / rel).resolve(): c for rel, c in out.items() if rel.endswith(".svg")})
    for rel in [r for r in out if r.endswith(".md") and r not in ARCHIVE.values()]:
        out[rel] = M.apply(out[rel], ROOT / rel)
    M.PENDING.clear()
    out.update(hand_crumbs())
    return out


def orphans(outs):
    """Drawn files under guide/figures/ and guide/icons/ that no generator writes any more (e.g. a retired figure)."""
    have = [p for d in ("guide/figures", "guide/icons") for p in (ROOT / d).rglob("*.svg")] if (ROOT / "guide").exists() else []
    return sorted(str(p.relative_to(ROOT)) for p in have if str(p.relative_to(ROOT)) not in outs)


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
    gone = orphans(outs)
    if "--check" in sys.argv[1:]:
        if gone:
            print("orphaned (no generator writes them): " + ", ".join(gone))
        print("stale: " + ", ".join(stale) if stale else "showcase pages up to date")
        return 1 if stale or gone else 0
    for rel in gone:
        (ROOT / rel).unlink()
    print("built" + (": " + ", ".join(stale) if stale else " (no change)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
