#!/usr/bin/env python3
"""guide/ORIGINS.md and ORIGINS.ru.md: how many independent sources the archive holds and how they are counted.

    python3 tools/build_origins.py            # write the pages
    python3 tools/build_origins.py --check    # exit 1 if a page is stale

Everything comes from press-mentions/*/meta.yaml through tools/press_data.py. Needs PyYAML.
"""
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "showcase")]
import nav as N  # noqa: E402
import press_data as P  # noqa: E402

GEN = "tools/build_origins.py"
# 1prime.ru (PRIME) and ria.ru (RIA Novosti) belong to one media group.
SAME_GROUP = {"1prime.ru": "ria.ru"}
# The one counted piece that assesses a study by ASRP people (article.ru.md:11).
ASSESSES = "will-brainwave-synchronization-allow-for-shared-dreaming"
TYPE = {
    "journalism": ("journalism", "журналистика"), "analysis": ("analysis", "анализ"),
    "interview": ("interview", "интервью"), "press-release": ("press release", "пресс-релиз"),
    "reprint": ("reprint or rewrite", "перепечатка или пересказ"), "translation": ("translation", "перевод"),
    "asrp-text": ("ASRP's own text", "текст ASRP"), "not-established": ("not established", "не установлено"),
}
RELATION = {
    "shares-passage": ("share a passage; direction not shown", "общий фрагмент; направление не показано"),
    "quoted-in": ("the second quotes the first", "вторая цитирует первую"),
    "version-of": ("two language pages of one catalogue entry", "две языковые страницы одной каталожной записи"),
    "rewritten-as": ("the second rewrites the first", "вторая пересказывает первую"),
    "same-interview": ("video and text of one interview", "видео и текст одного интервью"),
    "probable-translation": ("the second is probably a translation of the first", "вторая — вероятно, перевод первой"),
    "reprinted-as": ("the second reprints the first", "вторая — перепечатка первой"),
}


def build(lang: str) -> str:
    i = 0 if lang == "en" else 1
    t = lambda en, ru: (en, ru)[i]
    page = t("guide/ORIGINS.md", "guide/ORIGINS.ru.md")
    pieces = P.load_pieces()
    num = lambda p: p["slug"]
    counted = [p for p in pieces if p["independent"]]
    named = [p for p in counted if p["names_asrp"]]
    other = sorted({str(p["names_asrp_as"]) for p in named if p["names_asrp_as"]})
    n_other = sum(bool(p["names_asrp_as"]) for p in named)
    by_other = t(f" ({n_other} by its Russian name, {', '.join(other)})", f" ({n_other} — под русским именем {', '.join(other)})") if other else ""
    outlets = lambda ps: len({p["row"] for p in ps})
    groups = lambda ps: len({SAME_GROUP.get(p["row"], p["row"]) for p in ps})
    sole = [p for p in pieces if str(p["not_counted"]).startswith("the only speaker")]
    link = lambda slug: f"[`{slug}`](../press-mentions/{slug}/)"
    title = t("How many independent sources", "Сколько независимых источников")
    out = N.page_head(page, lang, [], title, GEN, "press-mentions/*/meta.yaml")
    wide = counted + sole
    out += [
        t(f"**{len(counted)} publications by {outlets(counted)} outlets** ({groups(counted)} if PRIME and RIA Novosti are one group) are counted as independent publications. "
          f"**{len(named)} of them name ASRP**{by_other}, in {outlets(named)} outlets ({groups(named)}).",
          f"**Независимыми публикациями засчитаны {len(counted)} материалов {outlets(counted)} изданий** ({groups(counted)}, если ПРАЙМ и РИА Новости считать одной группой). "
          f"**ASRP названа в {len(named)} из них**{by_other}, изданий {outlets(named)} ({groups(named)})."), "",
        t(f"With {len(sole)} pieces whose only speaker is the ASRP person the figures would be {len(wide)} publications by {outlets(wide)} outlets ({groups(wide)}). Those pieces are left out as interviews in effect.",
          f"С материалами, где единственный говорящий — человек из ASRP (их {len(sole)}), было бы {len(wide)} материалов {outlets(wide)} изданий ({groups(wide)}). Эти материалы не засчитаны: по сути это интервью."), "",
        t("**What this number is not.** It counts editorial work by other outlets, mostly pieces that quote an ASRP person as an expert. "
          "A quoted expert is still ASRP speaking. We did not find in these pieces an outlet checking an ASRP research result itself, so none is counted as confirmation of a result. "
          f"One digest ({link(ASSESSES)}, Phase Today, 2024-01-18) assesses a study by the group of Denis Banchenko and says that it was not peer reviewed and that the method has no confirmation.",
          "**Чем это число не является.** Считаются редакционные материалы других изданий, в основном с комментарием человека из ASRP в роли эксперта. "
          "Комментарий эксперта — это всё равно слова ASRP. Мы не нашли в этих материалах самостоятельной проверки издателем результатов исследований ASRP, поэтому подтверждением результата не считается ни один. "
          f"Один дайджест ({link(ASSESSES)}, Phase Today, 2024-01-18) оценивает исследование группы Дениса Банченко и пишет, что оно не рецензировано, а метод не имеет подтверждений."), "",
        "## " + t("How it is counted", "Как считали"), "",
        t("A piece is counted when all of this holds:", "Материал засчитан, если выполнено всё:"), "",
        t("1. another outlet's piece (`attribution: third-party`);", "1. материал другого издания (`attribution: third-party`);"),
        t("2. `origin` is journalism or analysis, decided from the saved text or the original page, not from the title;",
          "2. `origin` — журналистика или анализ; решено по сохранённому тексту или странице оригинала, не по названию;"),
        t("3. the original (or its web-archive copy) was opened and the date of that check is recorded;",
          "3. оригинал (или его копия в веб-архиве) открыт, дата проверки записана;"),
        t("4. it is not a reprint, rewrite or translation of another entry;", "4. это не перепечатка, пересказ или перевод другой записи;"),
        t("5. the ASRP person is not the only speaker in the piece, and the section about ASRP is not their own contribution.",
          "5. человек из ASRP — не единственный говорящий в материале, и раздел об ASRP — не его собственный текст."), "",
        t("Interviews and press releases are never counted as independent confirmation. Several pieces by one outlet count as several publications and one outlet.",
          "Интервью и пресс-релизы независимым подтверждением не считаются. Несколько материалов одного издания — несколько публикаций и одно издание."), "",
        "## " + t("Counted", "Засчитаны"), "",
        t("| Date, outlet | Entry, type, check |", "| Дата, издание | Запись, тип, проверка |"), "|---|---|",
    ]
    for p in counted:
        bits = [link(p["slug"]), TYPE[p["origin"]][i],
                (t(f"names ASRP by its Russian name ({p['names_asrp_as']})", f"ASRP названа русским именем ({p['names_asrp_as']})") if p["names_asrp_as"]
                 else t("names ASRP", "ASRP названа")) if p["names_asrp"] else t("ASRP not named", "ASRP не названа"),
                f"[{t('original', 'оригинал')}]({p['url']}) " + t("checked", "проверен") + f" {p['original_checked']}"
                + (t(" (web-archive copy)", " (копия в веб-архиве)") if p["checked_via"] == "web-archive" else "")]
        date = p["date"]
        if p["page_date"]:
            date = p["page_date"] + "<br>" + t(f"(registry: {p['date']})", f"(в реестре: {p['date']})")
        out.append(f"| {date}<br>{p['row']} | {'<br>'.join(bits)} |")
    rest = [p for p in pieces if not p["independent"]]
    by = collections.Counter(p["origin"] for p in rest)
    out += ["", "## " + t("Not counted", "Не засчитаны"), "",
            t(f"{len(rest)} of {len(pieces)} entries.", f"Записей: {len(rest)} из {len(pieces)}."), "",
            t("| Type | Entries |", "| Тип | Записей |"), "|---|---:|"]
    out += [f"| {TYPE[o][i]} | {by[o]} |" for o in P.ORIGINS if by[o]]
    own = [p for p in rest if p["not_counted"]]
    nocheck = [p for p in rest if p["origin"] in ("journalism", "analysis") and p["attribution"] == "third-party" and not p["original_checked"]]
    out += [""]
    out += [t(f"{link(p['slug'])} is journalism but is not counted: {p['not_counted']}.",
              f"{link(p['slug'])} — журналистика, но не засчитана: {p['not_counted_ru']}.") + "\n" for p in own]
    out += [t(f"{link(p['slug'])} is not counted: its original page was not found.",
              f"{link(p['slug'])} не засчитана: страница оригинала не найдена.") + "\n" for p in nocheck]
    out += ["", "## " + t("Linked texts", "Связанные тексты"), "", t("| Entries | Link |", "| Записи | Связь |"), "|---|---|"]
    for p in pieces:
        for x in p["same_text"]:
            r = x["relation"]
            if r in RELATION and (r not in ("shares-passage", "version-of", "same-interview") or p["slug"] < x["id"]):
                out.append(f"| {link(p['slug'])}<br>{link(x['id'])} | {x.get(t('note', 'note_ru')) or RELATION[r][i]} |")
    out += ["", "## " + t("Limits", "Ограничения"), "",
            t("- The types were assigned and checked by AI models; no person re-read them. Each entry's `origin_basis` in `meta.yaml` gives the ground.",
              "- Типы назначены и проверены ИИ-моделями; человек их не перечитывал. Основание каждой записи — `origin_basis` в `meta.yaml`."),
            t("- Many entries are metadata cards without the text; `not established` is used where the card does not show who wrote the piece.",
              "- Многие записи — карточки без текста; там, где карточка не показывает, кто писал, стоит «не установлено»."),
            t("- Only pieces in this archive are counted, and the archive is not complete: at least four more samara.aif.ru pieces of 2021–2022 quote an ASRP person.",
              "- Считаются только материалы этого архива, а он неполон: ещё как минимум четыре материала samara.aif.ru 2021–2022 годов цитируют человека из ASRP."),
            t("- Whether an outlet was paid for a piece was not checked.", "- Платность публикаций не проверялась.")]
    out += N.page_foot(page, lang)
    return "\n".join(out) + "\n"


def main() -> int:
    stale = []
    for lang, name in (("en", "guide/ORIGINS.md"), ("ru", "guide/ORIGINS.ru.md")):
        path, text = P.ROOT / name, build(lang)
        if "--check" in sys.argv:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(name)
        else:
            path.write_text(text, encoding="utf-8")
    if stale:
        print("stale:", ", ".join(stale))
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
