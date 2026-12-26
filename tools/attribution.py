#!/usr/bin/env python3
"""Attribution labels and NOTICE.md of asrp.press, built from press-mentions/*/meta.yaml.

    python3 tools/attribution.py            # write NOTICE.md and the labels
    python3 tools/attribution.py --check    # exit 1 if anything is stale or a meta.yaml is invalid

What it owns (nothing else in the piece folders is touched):
  * line 1 of every press-mentions/<slug>/README.md: the breadcrumb (archive › registry › catalog year, EN · RU).
  * NOTICE.md: the rights notice and the register of third-party entries and of ASRP publications.
  * line 4 of every press-mentions/<slug>/README.md: the label, chosen by the `attribution:` field of meta.yaml
      third-party       "Third-party material, kept for the record / Материал третьего лица, приводится для архива"
      asrp-publication  "ASRP publication / Публикация ASRP" (columns by ASRP people, ASRP's own channels and papers)
      plus, computed by tools/press_data.py, the venue line for ASRP publications hosted outside ASRP domains and the
      "Archived text — no publisher page found" line for not-found pieces with no known outlet;
      `origin: not-established` gets its own statement line, which does not say that the outlet wrote the text
    with outlet, author (only if recorded), date, original link and archive link (only if recorded), one fact per
    rendered line (<br>) but on one physical line; links show the host name. The label
    replaces the former "*date — outlet*" line, so no other line moves: knowledge/ locators (README.md:N) stay valid.
  * lines 2-3 of every article.ru/en/es/de.md: a blank line and the same label; article.en/es/de.md add lines 4-5, a
    blank line and the machine-translation label. Inserted after the H1 once, then kept up to date; the article text
    below is never touched. (When the labels were added, knowledge/ locators article.ru.md:N were shifted by 2.)
Third-party texts themselves are never edited, also where they state ASRP facts wrongly.
"""
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import press_data as P  # noqa: E402  (venue and the "no publisher page" label: one definition)

ROOT = Path(__file__).resolve().parents[1]
PRESS = ROOT / "press-mentions"
KINDS = ("third-party", "asrp-publication")
MARK = "<!-- label: tools/attribution.py -->"
MT_LANGS = ("en", "es", "de")
CONTACT = "info@asrp.tech"
HOLDER = "Advanced Scientific Research Projects LLC (Florida, USA)"


def pieces():
    out = []
    for d in sorted(p for p in PRESS.iterdir() if p.is_dir() and (p / "meta.yaml").exists()):
        m = yaml.safe_load((d / "meta.yaml").read_text(encoding="utf-8")) or {}
        out.append((d, m))
    return out


def link(url):
    """Short link text (the host name), full URL in the href: the label stays readable on a phone."""
    host = urlsplit(url).netloc.lower()
    host = host[4:] if host.startswith("www.") else host
    return f"[{host or url}]({url})"


def esc(s):
    return str(s).replace("|", "\\|").strip()


def no_outlet(m):
    """True when meta.yaml records no outlet: empty, or a "not found ..." value such as "not found (self-hosted only)"."""
    return not m.get("outlet") or str(m["outlet"]).strip().lower().startswith("not found")


def label(m):
    tp = m.get("attribution") == "third-party"
    head = ("**Third-party material, kept for the record / Материал третьего лица, приводится для архива.**" if tp else
            "**ASRP publication / Публикация ASRP.**")
    parts = []
    v = P.venue(m.get("attribution"), m.get("original_source_url"), m.get("author"))
    if v in P.VENUE_LABEL:
        parts.append("**" + " / ".join(P.VENUE_LABEL[v]) + ".**")
    if P.no_publisher_page(str(m.get("status")), m.get("outlet")):
        parts.append("**" + " / ".join(P.NO_PUBLISHER_LABEL) + ".**")
    unsettled = tp and m.get("origin") == "not-established"
    lost = unsettled and not m.get("original_source_url")
    parts.append(f"Outlet / Издание: {esc(m.get('outlet') or 'not found / не найдено')}"
                 + (" (as recorded, not confirmed / по записи, не подтверждено)" if lost and not no_outlet(m) else ""))
    if m.get("author"):
        parts.append(f"Author / Автор: {esc(m['author'])}")
    parts.append(f"Published / Дата: {m.get('date') or 'undated / без даты'}")
    parts.append(f"Original / Оригинал: {link(m['original_source_url']) if m.get('original_source_url') else 'not found / не найден'}")
    if m.get("archive_url"):
        parts.append(f"Archived copy / Архивная копия: {link(m['archive_url'])}")
    if tp and no_outlet(m):
        # outlet "not found (...)": no outlet is known, so the label must not say an outlet wrote the text
        tail = ["No outlet is known for this text. Statements about ASRP in it are kept as the text has them; ASRP has not "
                "verified them / Издание этого текста не известно. Утверждения об ASRP в нём приводятся так, как в тексте; "
                "ASRP их не проверяла.",
                "Rights stay with the author, not licensed by ASRP / Права у автора, ASRP их не лицензирует.",
                f"[NOTICE](../../NOTICE.md) · {CONTACT}"]
    elif lost:
        by, by_ru = m.get("saved_copy_author"), m.get("saved_copy_author_ru") or m.get("saved_copy_author")
        tail = ["The original was not found. " + (f"The saved copy names {esc(by)} as author; the authorship is not independently "
                "confirmed. " if by else "Who wrote the text is not established. ")
                + "Statements about ASRP are kept as the saved copy has them; ASRP has not verified them / Оригинал не найден. "
                + (f"Автором в сохранённой копии назван {esc(by_ru)}; авторство независимо не подтверждено. " if by else
                   "Кто написал текст, не установлено. ")
                + "Утверждения об ASRP приводятся так, как в сохранённой копии; ASRP их не проверяла.",
                "Rights stay with the rights holder, not licensed by ASRP / Права у правообладателя, ASRP их не лицензирует.",
                f"[NOTICE](../../NOTICE.md) · {CONTACT}"]
    elif unsettled:
        if m.get("origin_label"):  # written for this entry in meta.yaml, both languages
            who, who_ru = m["origin_label"], m["origin_label_ru"]
        elif m.get("author"):
            who = ("The page named above published this material and names the author shown; any link of the author to ASRP has "
                   "not been established.")
            who_ru = "Материал опубликован на указанной странице, автор указан по ней; связь автора с ASRP не установлена."
        else:
            who = "The page named above published this text; whose work it is has not been established."
            who_ru = "Текст опубликован на указанной странице; чья это работа, не установлено."
        tail = [f"{who} Statements about ASRP are kept as the page has them; ASRP has not verified them / {who_ru} "
                "Утверждения об ASRP приводятся так, как на странице; ASRP их не проверяла.",
                "Rights stay with the author and outlet, not licensed by ASRP / Права у автора и издания, ASRP их не лицензирует.",
                f"[NOTICE](../../NOTICE.md) · {CONTACT}"]
    elif tp:
        tail = ["Statements about ASRP in this text are the outlet's, as the outlet wrote them; ASRP has not verified them "
                "/ Утверждения об ASRP в этом тексте — слова издания; ASRP их не проверяла.",
                "Rights stay with the author and outlet, not licensed by ASRP / Права у автора и издания, ASRP их не лицензирует.",
                f"[NOTICE](../../NOTICE.md) · {CONTACT}"]
    else:
        tail = ["Written by ASRP people or published on an ASRP channel; claims in it are the authors' as published, not "
                "independently verified / Написано людьми ASRP или опубликовано на канале ASRP; утверждения в тексте — слова "
                "авторов в опубликованном виде, независимо не проверены.", "[NOTICE](../../NOTICE.md)"]
    # One physical line (knowledge/ locators count lines), one fact per rendered line via <br>.
    facts = parts[:-2] + [parts[-2] + " · " + parts[-1]] if m.get("archive_url") else parts
    return "> " + "<br>".join([head] + facts + tail) + " " + MARK


MT = ("> **Machine translation by ASRP; not reviewed or endorsed by the outlet. / Машинный перевод ASRP; издание его не "
      "проверяло и не одобряло.** Original / Оригинал: [article.ru.md](article.ru.md). " + MARK)


CRUMB_OLD = "[← Media Mentions](../README.md)"


def entry_crumb(m):
    """Line 1 of an entry README: archive › registry › catalog year (EN · RU)."""
    y = str(m.get("date") or "")[:4]
    en, ru = (f"Catalog, {y}", f"Каталог, {y}") if y.isdigit() else ("Catalog, no date", "Каталог, без даты")
    a_en, a_ru = (y, y) if y.isdigit() else ("no-date", "без-даты")
    return (f"[ASRP press archive](../../README.md) › [Press mentions](../README.md) › "
            f"[{en}](../../guide/CATALOG.md#{a_en}) · [{ru}](../../guide/CATALOG.ru.md#{a_ru})")


def readme_text(path, m):
    lines = path.read_text(encoding="utf-8").split("\n")
    if not (len(lines) > 4 and lines[2].startswith("# ") and lines[4] == ""):
        raise ValueError(f"{path}: unexpected layout (line 3 must be the H1, line 5 empty)")
    old = lines[3]
    if not (old.endswith(MARK) or re.fullmatch(r"\*.*\*", old)):
        raise ValueError(f"{path}: line 4 is neither a label nor the former '*date — outlet*' line")
    if not (lines[0] == CRUMB_OLD or lines[0].startswith("[ASRP press archive](../../README.md) › ")):
        raise ValueError(f"{path}: line 1 is not the entry crumb")
    lines[0] = entry_crumb(m)
    lines[3] = label(m)
    return "\n".join(lines)


def article_text(path, m):
    """After the H1: a blank line and the attribution label; translations add a blank line and the MT label."""
    lines = path.read_text(encoding="utf-8").split("\n")
    if not lines[0].startswith("# "):
        raise ValueError(f"{path}: line 1 must be the H1")
    while len(lines) > 2 and lines[1] == "" and lines[2].endswith(MARK):
        del lines[1:3]
    block = ["", label(m)] + ([] if path.name == "article.ru.md" else ["", MT])
    lines[1:1] = block
    return "\n".join(lines)


def row(d, m):
    cells = [f"[`{d.name}`](press-mentions/{d.name}/)", esc(m.get("outlet") or "—"), esc(m.get("author") or "—"),
             str(m.get("date") or "—"),
             f"[link]({m['original_source_url']})" if m.get("original_source_url") else "not found",
             f"[archive]({m['archive_url']})" if m.get("archive_url") else "—",
             "full text" + (" + EN/ES/DE MT" if (d / "article.en.md").exists() else "") if (d / "article.ru.md").exists()
             else "metadata, excerpts"]
    if (d / "images").is_dir():
        cells[-1] += f", {len([x for x in (d / 'images').glob('image-*') if x.is_dir()])} images"
    return "| " + " | ".join(cells) + " |"


def notice(ps):
    tp = [(d, m) for d, m in ps if m.get("attribution") == "third-party"]
    own = [(d, m) for d, m in ps if m.get("attribution") == "asrp-publication"]
    head = "| Entry | Outlet | Author | Date | Original | Archived copy | Kept here |\n|---|---|---|---|---|---|---|"
    return "\n".join([
        "# NOTICE / УВЕДОМЛЕНИЕ", "",
        f"<!-- Generated by tools/attribution.py from press-mentions/*/meta.yaml; do not edit by hand. -->", "",
        f"Copyright (c) 2021-2026 {HOLDER}.", "",
        "- ASRP's own texts, metadata, indexes and README files: Creative Commons Attribution 4.0 International, see [LICENSE](LICENSE).",
        "- Code (`scripts/`, `tools/`, `tests/`): MIT, see [LICENSE-code](LICENSE-code).",
        "- Third-party material listed below: not licensed by ASRP.", "",
        "- Собственные тексты ASRP, метаданные, индексы и README: Creative Commons Attribution 4.0 International, см. [LICENSE](LICENSE).",
        "- Код (`scripts/`, `tools/`, `tests/`): MIT, см. [LICENSE-code](LICENSE-code).",
        "- Материалы третьих лиц из списка ниже ASRP не лицензирует.", "",
        "## Third-party material / Материал третьих лиц", "",
        "Each entry below is third-party press material, kept for the record and published in full where the archive has "
        "the text. Copyright in the article and its images belongs to the author and/or outlet named in the entry; the "
        "Russian text is reproduced as published. The EN/ES/DE versions are machine translations made by ASRP, derivative "
        "works that are not reviewed or endorsed by the outlet. Where a piece states facts about ASRP, they are shown as "
        "the outlet wrote them and are not ASRP statements; the text is not corrected. Where the origin of a text is not "
        "established, the label of the entry says so. Outlet names and logos belong to "
        "their owners; no affiliation or endorsement is implied.", "",
        "Каждая запись ниже — материал третьего лица (публикация прессы), приводится для архива, полностью, если текст есть "
        "в архиве. Авторские права на статью и её изображения принадлежат автору и/или изданию, указанному в записи; русский "
        "текст приводится как опубликован. Версии EN/ES/DE — машинные переводы ASRP, производные произведения, издание их не "
        "проверяло и не одобряло. Утверждения материала об ASRP приведены так, как написало издание, и не являются "
        "заявлениями ASRP; текст не исправляется. Если происхождение текста не установлено, об этом сказано в пометке "
        "записи. Названия и логотипы изданий принадлежат их владельцам; связь или одобрение "
        "не подразумеваются.", "",
        f"Entries: {len(tp)}. Author and archived copy are shown only where recorded in the entry's `meta.yaml`. / "
        f"Записей: {len(tp)}. Автор и архивная копия указаны, только если записаны в `meta.yaml` записи.", "",
        head, *[row(d, m) for d, m in tp], "",
        "## ASRP publications / Публикации ASRP", "",
        "Columns and papers by ASRP people and posts on ASRP's own channels, kept for the record. They are ASRP's own texts, "
        "under [LICENSE](LICENSE) to the extent ASRP holds the rights; the terms of the outlet or platform for its own "
        "edition (layout, images, comments) are not affected. Machine translations of them are labelled as such.", "",
        "Колонки и статьи людей ASRP и посты на собственных каналах ASRP, приводятся для архива. Это собственные тексты ASRP, "
        "на условиях [LICENSE](LICENSE) в той мере, в какой права принадлежат ASRP; условия издания или платформы для её "
        "собственной публикации (вёрстка, изображения, комментарии) не затрагиваются. Машинные переводы помечены.", "",
        f"Entries: {len(own)}. / Записей: {len(own)}.", "",
        head, *[row(d, m) for d, m in own], "",
        "## Takedown / Обращение правообладателей", "",
        f"Rights holders: write to {CONTACT} with the entry and proof of rights. We acknowledge within 3 business days and, "
        "on a valid claim, remove the material or shorten it to metadata and a link.", "",
        f"Правообладатели: напишите на {CONTACT}, укажите запись и подтверждение прав. Мы ответим в течение 3 рабочих дней "
        "и при обоснованном требовании удалим материал или сократим его до метаданных и ссылки.", "",
    ])


def outputs():
    ps = pieces()
    bad = [d.name for d, m in ps if m.get("attribution") not in KINDS]
    if bad:
        raise ValueError(f"attribution must be one of {KINDS}: {bad}")
    out = {ROOT / "NOTICE.md": notice(ps)}
    for d, m in ps:
        out[d / "README.md"] = readme_text(d / "README.md", m)
        for lang in ("ru",) + MT_LANGS:
            f = d / f"article.{lang}.md"
            if f.exists():
                out[f] = article_text(f, m)
    return out


def main():
    check = "--check" in sys.argv[1:]
    try:
        outs = outputs()
    except ValueError as e:
        print(f"error: {e}")
        return 1
    stale = [p for p, t in outs.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
    if not check:
        for p in stale:
            p.write_text(outs[p], encoding="utf-8")
    rel = [str(p.relative_to(ROOT)) for p in stale]
    if check:
        print(f"stale ({len(rel)}): " + ", ".join(rel[:10]) if rel else "attribution labels and NOTICE.md up to date")
        return 1 if rel else 0
    print(f"wrote {len(rel)} files" if rel else "no change")
    return 0


if __name__ == "__main__":
    sys.exit(main())
