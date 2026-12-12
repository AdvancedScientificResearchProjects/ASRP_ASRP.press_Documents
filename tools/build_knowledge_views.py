#!/usr/bin/env python3
"""Build the press hub's knowledge views from knowledge/ (ASRP knowledge standard 1.2; ADR-0006 D10, D11, D13).

    python3 tools/build_knowledge_views.py           # write docs/knowledge/*, append to the change feed if statuses moved
    python3 tools/build_knowledge_views.py --check   # exit 1 if a view or the state snapshot is stale

The press corner is a content hub: many third-party pieces, no argument of its own. The D10 views are read for it as:
    evidence map        findings per piece on E0-E4, record status
    claim graph         hub claims (knowledge/claims.yaml) and the pieces they join
    tensions            claims of kind `tension`, `disputed_by` links, refuted findings
    blast zone          what rests on a refuted finding; theses that rest on a finding the verifier left open
    gaps                works cited by two or more pieces that nobody could identify; claims of kind `gap`
    weak supports       each piece's thesis findings (`rests_on`) and their evidence level
    circular            findings marked circular; ASRP-affiliated sources (always shown, ADR-0006 D14)
    changes             status moves since the last build (changes.md, state.json)
    stale               findings not re-checked for 365 days before the newest check
    public brief        what may honestly be said about each piece
Visibility (D13): `.asrp/knowledge-views.yaml`. While `hub_public: false` every research id is shown. When true, ids in
research corners not listed in `public_corners` are replaced by "<corner>: not public" (the fact of the link stays).
English is the canon; Russian comes from the records' `*_ru` fields (D11), never machine-made here.
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import press_data as pdata  # noqa: E402

ROOT = pdata.ROOT
OUT = ROOT / "docs" / "knowledge"
CONFIG = ROOT / ".asrp" / "knowledge-views.yaml"
GEN = "tools/build_knowledge_views.py"
STALE_DAYS = 365


class Hub:
    def __init__(self, corner: dict, pieces: list[dict], cfg: dict):
        self.c = corner
        self.pieces = {p["slug"]: p for p in pieces}
        self.public = bool(cfg.get("hub_public"))
        self.public_corners = set(cfg.get("public_corners") or [])
        self.fid = {}
        for f in corner["findings"]:
            self.fid[f["id"]] = f
        self.doc_of = {f["id"]: f["_doc_slug"] for f in corner["findings"]}

    def rid(self, ref: str, lang: str) -> str:
        """A research id as it may be shown (D13)."""
        corner = ref.split(":", 1)[0]
        if self.public and corner not in self.public_corners:
            return f"{corner}: " + ("not public" if lang == "en" else "не публично")
        return f"`{ref}`"

    def title(self, slug: str, lang: str) -> str:
        d = self.c["documents"].get(slug) or {}
        p = self.pieces.get(slug) or {}
        t = d.get("title_en" if lang == "en" else "title_ru") or p.get("title_en" if lang == "en" else "title_ru") or slug
        return f"[{md(t)}](../../press-mentions/{slug}/)"


def md(s) -> str:
    return str(s or "").replace("|", "/").replace("\n", " ").strip()


def finding_of(ref: str) -> str:
    return ref.split(":", 1)[1] if ref.startswith("press:") else ref


# ---------------------------------------------------------------- views (plain data)
def v_evidence_map(h: Hub):
    rows = []
    for slug, fs in sorted(h.c["by_doc"].items(), key=lambda kv: (str((h.c["documents"].get(kv[0]) or {}).get("published")), kv[0])):
        ev = collections.Counter(f.get("evidence_level") for f in fs)
        rs = collections.Counter(f.get("record_status") for f in fs)
        rows.append({"doc": slug, "date": str((h.c["documents"].get(slug) or {}).get("published")), "findings": len(fs),
                     "core": sum(f.get("tier") == "core" for f in fs), "E0": ev["E0"], "E1": ev["E1"],
                     "E2plus": ev["E2"] + ev["E3"] + ev["E4"], "proven": rs["proven"], "stated": rs["stated"],
                     "open": rs["open"], "refuted": rs["refuted"]})
    return rows


def claim_docs(h: Hub, c: dict) -> list[str]:
    docs = []
    for m in c.get("members") or []:
        ref = m.get("finding") or ""
        if ref.startswith("press:"):
            d = h.doc_of.get(finding_of(ref))
            if d and d not in docs:
                docs.append(d)
    return docs


def v_claims(h: Hub):
    rows = []
    for c in h.c["claims"]:
        research = [m["finding"] for m in c.get("members") or [] if not str(m.get("finding", "")).startswith("press:")]
        rows.append({"id": c["id"], "kind": pdata.claim_kind(c), "docs": claim_docs(h, c), "research": research,
                     "holds": (c.get("verification") or {}).get("semantic") == "pass",
                     "en": c.get("claim_en"), "ru": c.get("claim_ru"),
                     "narrower_en": (c.get("verification") or {}).get("notes"),
                     "narrower_ru": (c.get("verification") or {}).get("notes_ru")})
    rows.sort(key=lambda r: (not r["holds"], -len(r["docs"]), r["id"]))
    return rows


def v_graph(h: Hub):
    pairs = collections.Counter()
    for c in h.c["claims"]:
        ds = sorted(claim_docs(h, c))
        for i, a in enumerate(ds):
            for b in ds[i + 1:]:
                pairs[(a, b)] += 1
    internal = collections.Counter()
    for slug, d in h.c["documents"].items():
        for li in d.get("links_internal") or []:
            internal[li.get("relation")] += 1
    return {"pairs": [{"a": a, "b": b, "claims": n} for (a, b), n in sorted(pairs.items(), key=lambda kv: (-kv[1], kv[0]))],
            "links_internal": dict(sorted(internal.items(), key=lambda kv: (-kv[1], kv[0])))}


def links_research(h: Hub):
    out = []
    for slug, d in h.c["documents"].items():
        for lr in d.get("links_research") or []:
            out.append({"doc": slug, "target": lr.get("target"), "relation": lr.get("relation"),
                        "strength": lr.get("strength"), "finding": lr.get("finding")})
    return sorted(out, key=lambda r: (r["doc"], r["target"] or ""))


def v_tensions(h: Hub):
    return {"claims": [r for r in v_claims(h) if r["kind"] == "tension"],
            "disputed_by": [r for r in links_research(h) if r["relation"] == "disputed_by"],
            "refuted": sorted(f["id"] for f in h.c["findings"] if f.get("record_status") == "refuted")}


def v_blast(h: Hub):
    refuted = {f["id"] for f in h.c["findings"] if f.get("record_status") == "refuted"}
    hit = []
    for slug, d in h.c["documents"].items():
        for r in d.get("rests_on") or []:
            f = h.fid.get(r.get("finding"))
            if f and (f["id"] in refuted or f.get("record_status") == "open"):
                hit.append({"doc": slug, "finding": f["id"], "status": f.get("record_status"), "relation": r.get("relation")})
    claims_hit = [c["id"] for c in h.c["claims"]
                  if any(finding_of(m.get("finding", "")) in refuted for m in c.get("members") or [])]
    return {"refuted": sorted(refuted), "claims_on_refuted": claims_hit, "theses_on_open": sorted(hit, key=lambda r: (r["doc"], r["finding"]))}


def v_gaps(h: Hub):
    rows = []
    for s in h.c["sources"].values():
        docs = sorted({str(p).split("/")[1] for p in s.get("cited_in") or [] if str(p).startswith("press-mentions/")})
        if len(docs) >= 2 and s.get("resolution") != "resolved":
            rows.append({"source": s["id"], "title": s.get("title"), "attribution": s.get("attribution"),
                         "resolution": s.get("resolution"), "docs": docs})
    rows.sort(key=lambda r: (-len(r["docs"]), r["source"]))
    return {"sources": rows, "claims": [r for r in v_claims(h) if r["kind"] == "gap"]}


def v_weak(h: Hub):
    rows = []
    for slug, d in sorted(h.c["documents"].items()):
        fs = [h.fid[r["finding"]] for r in d.get("rests_on") or [] if r.get("finding") in h.fid]
        ev = collections.Counter(f.get("evidence_level") for f in fs)
        rows.append({"doc": slug, "thesis_findings": len(fs), "E0": ev["E0"], "E1": ev["E1"],
                     "E2plus": ev["E2"] + ev["E3"] + ev["E4"],
                     "open": sum(f.get("record_status") == "open" for f in fs),
                     "findings": [f["id"] for f in fs]})
    return rows


def v_circular(h: Hub):
    circ = sorted(f["id"] for f in h.c["findings"] if (f.get("independence") or {}).get("circular") == "yes")
    aff = collections.Counter((f.get("independence") or {}).get("asrp_affiliated") or "unknown" for f in h.c["findings"])
    asrp_src = sorted(s["id"] for s in h.c["sources"].values() if s.get("asrp_ref") or s.get("kind") == "asrp-study")
    return {"circular": circ, "asrp_affiliated": dict(sorted(aff.items())), "asrp_sources": asrp_src}


def ref_date(h: Hub) -> dt.date:
    return max(dt.date.fromisoformat(str(f.get("checked"))) for f in h.c["findings"] if f.get("checked"))


def v_stale(h: Hub):
    ref = ref_date(h)
    return sorted(f["id"] for f in h.c["findings"]
                  if f.get("checked") and (ref - dt.date.fromisoformat(str(f["checked"]))).days > STALE_DAYS)


def v_brief(h: Hub):
    rows = []
    for slug, d in sorted(h.c["documents"].items(), key=lambda kv: (str(kv[1].get("published")), kv[0])):
        fs = h.c["by_doc"].get(slug) or []
        top = max((f.get("evidence_level") or "E0" for f in fs), default="E0")
        rows.append({"doc": slug, "date": str(d.get("published")), "outlet": d.get("outlet"),
                     "link": (h.pieces.get(slug) or {}).get("status"), "byline_asrp": d.get("byline_asrp"),
                     "thesis_en": d.get("thesis_en"), "thesis_ru": d.get("thesis_ru"), "top_level": top,
                     "research": [lr for lr in links_research(h) if lr["doc"] == slug]})
    return rows


def snapshot(h: Hub) -> dict:
    return {"findings": {f["id"]: [f.get("record_status"), f.get("evidence_level"), (f.get("verification") or {}).get("semantic")]
                         for f in sorted(h.c["findings"], key=lambda f: f["id"])},
            "claims": {c["id"]: (c.get("verification") or {}).get("semantic") for c in sorted(h.c["claims"], key=lambda c: c["id"])}}


def diff(old: dict, new: dict) -> list[str]:
    out = []
    for kind in ("findings", "claims"):
        o, n = old.get(kind) or {}, new.get(kind) or {}
        for k in sorted(set(o) | set(n)):
            if k not in o:
                out.append(f"+ {kind[:-1]} `{k}` {n[k]}")
            elif k not in n:
                out.append(f"- {kind[:-1]} `{k}` (was {o[k]})")
            elif o[k] != n[k]:
                out.append(f"~ {kind[:-1]} `{k}` {o[k]} → {n[k]}")
    return out


# ---------------------------------------------------------------- render
T = {
    "crumb": ("[← asrp.press](../../README.md) · English | [Русский](README.ru.md)",
              "[← asrp.press](../../README.ru.md) · [English](README.md) | Русский"),
    "title": ("Press corner — knowledge views", "Уголок прессы — виды знаний"),
    "gen": (f"Generated by `{GEN}` from `knowledge/` (ADR-0006 D10). Do not edit by hand.",
            f"Сгенерировано `{GEN}` из `knowledge/` (ADR-0006 D10). Руками не править."),
    "intro": ("What the press pieces say, what that rests on, and where it meets ASRP research. A finding here records what "
              "a piece says; `proven` means a second agent confirmed the piece says it, not that it is true. Evidence levels: "
              "E0 only claimed, E1 a document is named but no data shown, E2 shown on our data, E3 preregistered, "
              "E4 independent replication. Data as of {asof}.",
              "Что говорят материалы прессы, на чём это стоит и где это встречается с исследованиями ASRP. Вывод здесь "
              "записывает, что говорит материал; `proven` значит, что второй агент подтвердил: материал это говорит, — а не "
              "что это правда. Уровни: E0 только заявлено, E1 назван документ, данных нет, E2 показано на наших данных, "
              "E3 с пререгистрацией, E4 независимая репликация. Данные на {asof}."),
    "vis": ("Visibility (`.asrp/knowledge-views.yaml`): hub_public = {pub}; {what}.",
            "Видимость (`.asrp/knowledge-views.yaml`): hub_public = {pub}; {what}."),
    "vis_all": ("research ids are shown", "идентификаторы исследований показаны"),
    "vis_hide": ("research ids outside public corners are hidden, the link stays",
                 "идентификаторы исследований вне публичных уголков скрыты, связь остаётся"),
    "toc": ("Contents", "Содержание"),
    "brief": ("Public brief: what can honestly be said about each piece", "Публичный бриф: что можно честно сказать о каждом материале"),
    "brief_note": ("The thesis is the piece's, in its own voice; the highest evidence level of any of its findings is given "
                   "next to it. Quote the piece as the piece, not as an ASRP result.",
                   "Тезис принадлежит материалу, его собственным голосом; рядом — наивысший уровень доказательства среди его "
                   "выводов. Цитируйте материал как материал, а не как результат ASRP."),
    "brief_cols": ("| Date | Piece | Outlet | Link | Highest level | Thesis | Research links |\n|---|---|---|---|---|---|---|",
                   "| Дата | Материал | Издание | Ссылка | Наивысший уровень | Тезис | Связи с исследованиями |\n|---|---|---|---|---|---|---|"),
    "claims": ("Hub claims: statements about the whole corpus", "Утверждения хаба: о корпусе в целом"),
    "claims_note": ("From `knowledge/claims.yaml`. {ok} hold as worded; {op} are open: the verifier found only a narrower "
                    "wording, given under each. Quote only the narrower wording of an open claim.",
                    "Из `knowledge/claims.yaml`. {ok} держатся в этой формулировке; {op} открыты: проверка нашла только более "
                    "узкую формулировку, она дана под каждым. У открытого утверждения цитируйте только узкую формулировку."),
    "claims_cols": ("| Claim | Kind | Pieces | Status | Statement |\n|---|---|---|---|---|",
                    "| Утверждение | Вид | Материалов | Статус | Формулировка |\n|---|---|---|---|---|"),
    "holds": ("holds", "держится"), "open": ("open", "открыто"),
    "narrower": ("Narrower wording that holds:", "Узкая формулировка, которая держится:"),
    "graph": ("Pieces joined by shared claims", "Материалы, связанные общими утверждениями"),
    "graph_note": ("{n} pairs of pieces share at least one hub claim. The pairs that share the most:",
                   "Пар материалов с хотя бы одним общим утверждением хаба: {n}. Пары с наибольшим числом общих:"),
    "graph_cols": ("| Piece | Piece | Shared claims |\n|---|---|---|", "| Материал | Материал | Общих утверждений |\n|---|---|---|"),
    "internal": ("Links the pieces make to each other (`links_internal`): {rel}.",
                 "Ссылки материалов друг на друга (`links_internal`): {rel}."),
    "evmap": ("Evidence map", "Карта силы доказательств"),
    "ev_cols": ("| Date | Piece | Findings | Core | E0 | E1 | E2–E4 | proven | stated | open |\n|---|---|---|---|---|---|---|---|---|---|",
                "| Дата | Материал | Выводов | Ядро | E0 | E1 | E2–E4 | proven | stated | open |\n|---|---|---|---|---|---|---|---|---|---|"),
    "tens": ("Tensions and contradictions", "Напряжения и противоречия"),
    "tens_note": ("Refuted findings: {ref}. Claims of kind `tension` record different stances that can both hold; "
                  "`disputed_by` links mark a piece that a research record contradicts.",
                  "Опровергнутых выводов: {ref}. Утверждения вида `tension` записывают разные позиции, которые могут быть верны "
                  "одновременно; связи `disputed_by` отмечают материал, которому противоречит запись исследования."),
    "disp_cols": ("| Piece | Research record | Finding |\n|---|---|---|", "| Материал | Запись исследования | Вывод |\n|---|---|---|"),
    "blast": ("Blast zone", "Зона поражения"),
    "blast_none": ("No finding is refuted, so nothing rests on a refuted finding.",
                   "Опровергнутых выводов нет, поэтому ничто на них не опирается."),
    "blast_open": ("Theses that rest on a finding the verifier left `open`: {n}. Such a piece says more than its quoted words show.",
                   "Тезисов, опирающихся на вывод, который проверка оставила `open`: {n}. Такой материал говорит больше, чем показывают цитаты."),
    "blast_cols": ("| Piece | Finding | Status | Role |\n|---|---|---|---|", "| Материал | Вывод | Статус | Роль |\n|---|---|---|---|"),
    "gaps": ("Gaps", "Пробелы"),
    "gaps_note": ("Works cited by two or more pieces that could not be identified ({n}), and claims of kind `gap`.",
                  "Работы, на которые ссылаются два и более материала, но которые не удалось опознать ({n}), и утверждения вида `gap`."),
    "gaps_cols": ("| Source | How it is cited | Identification | Pieces |\n|---|---|---|---|",
                  "| Источник | Как назван | Опознание | Материалов |\n|---|---|---|---|"),
    "weak": ("Weak supports of each thesis", "Слабые опоры тезисов"),
    "weak_note": ("Every thesis rests on findings at E0–E1 ({n} thesis findings, E2 or higher: {hi}). The list is the queue "
                  "for checking: a claim the press makes about ASRP research is checked in the research corner, not here.",
                  "Каждый тезис стоит на выводах E0–E1 (выводов-опор тезисов: {n}, E2 и выше: {hi}). Список — очередь на "
                  "проверку: утверждение прессы об исследовании ASRP проверяется в уголке исследования, а не здесь."),
    "weak_note_mixed": ("Thesis findings: {n}; at E2 or higher: {hi}. Rows with E0–E1 thesis findings are the queue for checking.",
                        "Выводов-опор тезисов: {n}; на уровне E2 и выше: {hi}. Строки с опорами E0–E1 — очередь на проверку."),
    "weak_cols": ("| Piece | Thesis findings | E0 | E1 | E2–E4 | open |\n|---|---|---|---|---|---|",
                  "| Материал | Выводов-опор | E0 | E1 | E2–E4 | open |\n|---|---|---|---|---|---|"),
    "circ": ("Circular support and affiliation", "Круговая опора и аффилированность"),
    "circ_note": ("Findings marked circular (the piece rests on a work that itself rests on the piece): {c}. Findings by "
                  "affiliation of what they rest on to ASRP: {aff}. Source records that are ASRP's own studies or carry an "
                  "`asrp_ref`: {s}.",
                  "Выводов с круговой опорой (материал опирается на работу, которая сама опирается на материал): {c}. Выводы по "
                  "аффилированности опоры с ASRP: {aff}. Записей источников — собственных исследований ASRP или с `asrp_ref`: {s}."),
    "stale": ("Stale findings", "Устаревшее"),
    "stale_note": ("Findings not re-checked for more than {d} days before the newest check ({ref}): {n}.",
                   "Выводов, не перепроверенных более {d} дней до последней проверки ({ref}): {n}."),
    "changes": ("Changes", "Изменения"),
    "changes_note": ("Status moves between builds are appended to [changes.md](changes.md); the snapshot is [state.json](state.json); "
                     "all views as data: [views.json](views.json).",
                     "Изменения статусов между сборками дописываются в [changes.md](changes.md); снимок — [state.json](state.json); "
                     "все виды как данные — [views.json](views.json)."),
    "none": ("none", "нет"),
}


def t(k: str, lang: str, **kw) -> str:
    s = T[k][0 if lang == "en" else 1]
    return s.format(**kw) if kw else s


SECTIONS = ("brief", "claims", "graph", "evmap", "tens", "blast", "gaps", "weak", "circ", "stale", "changes")


def render(h: Hub, lang: str) -> str:
    asof = ref_date(h).isoformat()
    en = lang == "en"
    L = [t("crumb", lang), "", f"# {t('title', lang)}", "", f"<!-- {t('gen', lang)} -->", "", t("intro", lang, asof=asof), "",
         t("vis", lang, pub=str(h.public).lower(), what=t("vis_hide" if h.public else "vis_all", lang)), "",
         f"**{t('toc', lang)}:** " + " · ".join(f"[{t(s, lang)}](#{s})" for s in SECTIONS), ""]

    def head(key):
        L.extend([f'<a id="{key}"></a>', "", f"## {t(key, lang)}", ""])

    head("brief")
    L += [t("brief_note", lang), "", t("brief_cols", lang)]
    for r in v_brief(h):
        rl = "; ".join(f"{x['relation']} → {h.rid(x['target'], lang)}" for x in r["research"]) or t("none", lang)
        outlet = md(r["outlet"])
        if not en and "not found" in outlet:
            outlet = "издание не подтверждено"
        L.append(f"| {r['date']} | {h.title(r['doc'], lang)} | {outlet} | `{r['link']}` | {r['top_level']} | "
                 f"{md(r['thesis_en'] if en else r['thesis_ru'])} | {rl} |")
    L.append("")

    head("claims")
    cl = v_claims(h)
    L += [t("claims_note", lang, ok=sum(r["holds"] for r in cl), op=sum(not r["holds"] for r in cl)), "", t("claims_cols", lang)]
    for r in cl:
        text = md(r["en"] if en else r["ru"])
        if not r["holds"]:
            nar = r["narrower_en"] if en else (r["narrower_ru"] or r["narrower_en"])
            text += f"<br>**{t('narrower', lang)}** {md(nar)}"
        if r["research"]:
            text += "<br>" + ", ".join(h.rid(x, lang) for x in r["research"])
        L.append(f"| `{r['id']}` | {r['kind']} | {len(r['docs'])} | {t('holds' if r['holds'] else 'open', lang)} | {text} |")
    L.append("")

    head("graph")
    g = v_graph(h)
    L += [t("graph_note", lang, n=len(g["pairs"])), "", t("graph_cols", lang)]
    for p in g["pairs"][:12]:
        L.append(f"| {h.title(p['a'], lang)} | {h.title(p['b'], lang)} | {p['claims']} |")
    L += ["", t("internal", lang, rel=", ".join(f"{k} {v}" for k, v in g["links_internal"].items())), ""]

    head("evmap")
    L.append(t("ev_cols", lang))
    for r in v_evidence_map(h):
        L.append(f"| {r['date']} | {h.title(r['doc'], lang)} | {r['findings']} | {r['core']} | {r['E0']} | {r['E1']} | "
                 f"{r['E2plus']} | {r['proven']} | {r['stated']} | {r['open']} |")
    L.append("")

    head("tens")
    tv = v_tensions(h)
    L += [t("tens_note", lang, ref=len(tv["refuted"])), ""]
    for r in tv["claims"]:
        L.append(f"- `{r['id']}` ({t('holds' if r['holds'] else 'open', lang)}): {md(r['en'] if en else r['ru'])}")
    L += ["", t("disp_cols", lang) if tv["disputed_by"] else t("none", lang)]
    for r in tv["disputed_by"]:
        L.append(f"| {h.title(r['doc'], lang)} | {h.rid(r['target'], lang)} | `{r['finding'] or '—'}` |")
    L.append("")

    head("blast")
    b = v_blast(h)
    if not b["refuted"]:
        L += [t("blast_none", lang), ""]
    else:
        L += [", ".join(f"`{x}`" for x in b["refuted"]) + " → " + (", ".join(f"`{x}`" for x in b["claims_on_refuted"]) or t("none", lang)), ""]
    L += [t("blast_open", lang, n=len(b["theses_on_open"]))]
    if b["theses_on_open"]:
        L += ["", t("blast_cols", lang)]
    for r in b["theses_on_open"]:
        L.append(f"| {h.title(r['doc'], lang)} | `{r['finding']}` | {r['status']} | {r['relation']} |")
    L.append("")

    head("gaps")
    gp = v_gaps(h)
    L += [t("gaps_note", lang, n=len(gp["sources"]))]
    if gp["sources"]:
        L += ["", t("gaps_cols", lang)]
    for r in gp["sources"]:
        L.append(f"| `{r['source']}` | {r['attribution']} | {r['resolution']} | {len(r['docs'])} |")
    L.append("")
    for r in gp["claims"]:
        L.append(f"- `{r['id']}` ({t('holds' if r['holds'] else 'open', lang)}): {md(r['en'] if en else r['ru'])}")
    L.append("")

    head("weak")
    wk = v_weak(h)
    hi = sum(r["E2plus"] for r in wk)
    L += [t("weak_note" if hi == 0 else "weak_note_mixed", lang, n=sum(r["thesis_findings"] for r in wk), hi=hi), "", t("weak_cols", lang)]
    for r in wk:
        L.append(f"| {h.title(r['doc'], lang)} | {r['thesis_findings']} | {r['E0']} | {r['E1']} | {r['E2plus']} | {r['open']} |")
    L.append("")

    head("circ")
    cv = v_circular(h)
    L += [t("circ_note", lang, c=(", ".join(f"`{x}`" for x in cv["circular"]) or t("none", lang)),
            aff=", ".join(f"{k} {v}" for k, v in cv["asrp_affiliated"].items()), s=len(cv["asrp_sources"])), ""]

    head("stale")
    L += [t("stale_note", lang, d=STALE_DAYS, ref=asof, n=len(v_stale(h))), ""]

    head("changes")
    L += [t("changes_note", lang), ""]
    return "\n".join(L)


def views_data(h: Hub) -> dict:
    data = {"generated_by": GEN, "hub_public": h.public, "data_as_of": ref_date(h).isoformat(),
            "public_brief": v_brief(h), "claims": v_claims(h), "claim_graph": v_graph(h), "evidence_map": v_evidence_map(h),
            "tensions": v_tensions(h), "blast_zone": v_blast(h), "gaps": v_gaps(h), "weak_supports": v_weak(h),
            "circular": v_circular(h), "stale": v_stale(h)}
    if not h.public:
        return data
    # D13: mask research ids in the data exactly as on the pages.
    research = {lr["target"] for lr in links_research(h) if lr["target"]}
    research |= {x for r in data["claims"] for x in r["research"]}

    def mask(x):
        if isinstance(x, dict):
            return {k: mask(v) for k, v in x.items()}
        if isinstance(x, list):
            return [mask(v) for v in x]
        return h.rid(x, "en").strip("`") if isinstance(x, str) and x in research else x
    return mask(data)


def render_feed(old: str, changes: list[str], asof: str, first: bool, h: Hub) -> str:
    head = ("[← knowledge views](README.md)\n\n# Change feed / Лента изменений\n\n"
            f"<!-- Generated by `{GEN}`; newest first. Do not edit by hand. -->\n")
    body = old.split("-->\n", 1)[1] if "-->\n" in old else ""
    if first:
        entry = (f"\n## {asof}\n\nFirst build: {len(h.c['findings'])} findings, {len(h.c['claims'])} hub claims recorded. / "
                 f"Первая сборка: записано выводов — {len(h.c['findings'])}, утверждений хаба — {len(h.c['claims'])}.\n")
    elif changes:
        entry = f"\n## {asof}\n\n" + "\n".join(f"- {c}" for c in changes) + "\n"
    else:
        return old
    return head + entry + body


def load_hub() -> Hub:
    cfg = pdata.read_yaml(CONFIG) if CONFIG.exists() else {}
    return Hub(pdata.load_corner(), pdata.load_pieces(), cfg or {})


def outputs(h: Hub) -> dict[str, str]:
    prev = json.loads((OUT / "state.json").read_text(encoding="utf-8")) if (OUT / "state.json").exists() else None
    old_feed = (OUT / "changes.md").read_text(encoding="utf-8") if (OUT / "changes.md").exists() else ""
    snap = snapshot(h)
    asof = ref_date(h).isoformat()
    return {
        "README.md": render(h, "en") + "\n",
        "README.ru.md": render(h, "ru") + "\n",
        "views.json": json.dumps(views_data(h), ensure_ascii=False, indent=1) + "\n",
        "state.json": json.dumps(snap, ensure_ascii=False, indent=1) + "\n",
        "changes.md": render_feed(old_feed, diff(prev or {}, snap), asof, prev is None, h),
    }


CORNER_README = ROOT / "knowledge" / "README.md"


def corner_contents(h: Hub) -> str:
    """The contents table of knowledge/README.md (its numbers were typed by the assembler and went stale)."""
    f = h.c["findings"]
    core = sum(x.get("tier") == "core" for x in f)
    rs = collections.Counter(x.get("record_status") for x in f)
    basis = collections.Counter(x.get("basis") for x in f)
    res = collections.Counter(s.get("resolution") for s in h.c["sources"].values())
    steps = collections.Counter(r.get("step") for r in h.c["runs"])
    dedup = (h.c["manifest"].get("counts") or {}).get("sources_before_dedup")
    j = lambda c: " · ".join(f"{k} {v}" for k, v in sorted(c.items(), key=lambda kv: (-kv[1], str(kv[0]))))
    return "\n".join([
        f"<!-- generated by {GEN} -->", "| | |", "|---|---|",
        f"| Document records (`documents/`) | {len(h.c['documents'])} |",
        f"| Findings (`findings/`) | {len(f)} — core {core}, raw {len(f) - core} |",
        f"| Record status | {j(rs)} |", f"| Basis | {j(basis)} |",
        f"| Sources (`sources.yaml`) | {len(h.c['sources'])}" + (f" (from {dedup} before merging duplicates)" if dedup else "")
        + f" — {j(res)} |",
        f"| Hub claims (`claims.yaml`) | {len(h.c['claims'])} |",
        f"| Runs (`runs/`) | {j(steps)} |"])


def fill_corner_readme(text: str, h: Hub) -> str:
    pat = re.compile(r"(<!-- generated:corner-contents -->)(.*?)(<!-- /generated:corner-contents -->)", re.S)
    return pat.sub(lambda m: m.group(1) + "\n" + corner_contents(h) + "\n" + m.group(3), text)


def main() -> int:
    h = load_hub()
    outs = outputs(h)
    stale = [n for n, s in outs.items() if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != s]
    corner_old = CORNER_README.read_text(encoding="utf-8")
    corner_new = fill_corner_readme(corner_old, h)
    if corner_new != corner_old:
        stale.append("../../knowledge/README.md")
    if "--check" in sys.argv[1:]:
        if stale:
            print("stale knowledge views:", ", ".join(stale), f"— run python3 {GEN}")
            return 1
        print("knowledge views up to date")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for n in stale:
        if n.endswith("knowledge/README.md") and n.startswith(".."):
            CORNER_README.write_text(corner_new, encoding="utf-8")
            print("wrote knowledge/README.md (contents block)")
            continue
        (OUT / n).write_text(outs[n], encoding="utf-8")
        print("wrote", f"docs/knowledge/{n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
