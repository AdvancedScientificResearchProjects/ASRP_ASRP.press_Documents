"""Read the press archive and its knowledge corner from repository files. No numbers live anywhere else.

Used by tools/showcase/build_pages.py (README, guide pages, counts, figures) and tools/build_knowledge_views.py (knowledge views).
Needs PyYAML.
"""
from __future__ import annotations

import collections
import re
from pathlib import Path
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parents[1]
PRESS = ROOT / "press-mentions"
KNOW = ROOT / "knowledge"

STATUSES = ("live", "not-found", "unverified")  # order used everywhere
ATTRIBUTIONS = ("third-party", "asrp-publication")
# What kind of text a piece is (`origin:` in meta.yaml, with `origin_basis:`). not-established is a normal value.
ORIGINS = ("journalism", "analysis", "interview", "press-release", "reprint", "translation", "asrp-text", "not-established")
# `same_text[].relation` values that make a piece a copy of another one: it adds no source.
COPY_RELATIONS = ("reprint-of", "rewrite-of", "probable-translation-of")
RELATIONS = COPY_RELATIONS + ("reprinted-as", "rewritten-as", "probable-translation", "version-of", "same-interview",
                              "shares-passage", "quoted-in", "quotes")


def independent(attribution, origin, checked, not_counted, same_text) -> bool:
    """True when a piece is counted as an independent publication (guide/ORIGINS.md): another outlet's journalism or
    analysis, original opened, not a copy. Interviews and press releases never count. It says nothing about whether the
    claims in the piece are true."""
    return (attribution == "third-party" and origin in ("journalism", "analysis") and bool(checked) and not not_counted
            and not any(x["relation"] in COPY_RELATIONS for x in same_text))
# Where a piece sits, computed from `attribution` and the host of `original_source_url` in meta.yaml (no other source):
#   third-party           independent press (attribution: third-party)
#   asrp-channel          an ASRP publication on a domain ASRP runs (ASRP_HOSTS)
#   asrp-author-platform  an ASRP publication hosted by someone else (Habr, Astana Hub, LinkedIn, Dzen, tproger, ...)
VENUES = ("third-party", "asrp-channel", "asrp-author-platform")
ASRP_HOSTS = ("asrp.media", "asrp.tech")
# ASRP's own accounts on other platforms, matched by account, not by platform (an ASRP author's personal profile on
# the same platform stays asrp-author-platform): (host, URL path prefix of the account) or (host, recorded `author`)
# where the URL does not name the account (a YouTube watch?v= link).
ASRP_ACCOUNT_PATHS = (("linkedin.com", "/posts/asrptech_"), ("linkedin.com", "/company/asrptech"))
ASRP_ACCOUNT_AUTHORS = (("youtube.com", "ASRPmedia (channel)"),)
VENUE_LABEL = {
    "asrp-channel": ("ASRP publication (ASRP's own channel)", "публикация ASRP (собственный канал ASRP)"),
    "asrp-author-platform": ("By an ASRP author on a third-party platform (not independent editorial coverage)",
                             "Автор ASRP на сторонней платформе (не независимая редакционная публикация)"),
}
# Shown instead of the outlet for pieces whose original was not found and whose outlet is "not found (self-hosted only)".
NO_PUBLISHER_LABEL = ("Archived text — no publisher page found", "Архивный текст — страница издателя не найдена")


def read_yaml(p: Path):
    with p.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _host(url: str | None) -> str | None:
    if not url:
        return None
    h = urlparse(url).netloc.lower()
    for pre in ("www.", "m."):
        if h.startswith(pre):
            h = h[len(pre):]
    return h or None


_DOMAIN_IN_NAME = re.compile(r"\(([a-z0-9.-]+\.[a-z]{2,})\)")


def venue(attribution, url, author=None) -> str | None:
    """VENUES key of a piece; None for an ASRP publication with no original link (host unknown, not guessed)."""
    if attribution == "third-party":
        return "third-party"
    if attribution != "asrp-publication":
        return None
    h = _host(url)
    if not h:
        return None
    if any(h == d or h.endswith("." + d) for d in ASRP_HOSTS):
        return "asrp-channel"
    path = urlparse(url).path
    if any(h == ah and path.startswith(ap) for ah, ap in ASRP_ACCOUNT_PATHS) or \
            any(h == ah and str(author or "").strip() == aa for ah, aa in ASRP_ACCOUNT_AUTHORS):
        return "asrp-channel"
    return "asrp-author-platform"


def no_publisher_page(status, outlet) -> bool:
    """True when the original was not found and meta.yaml records no outlet ("not found (self-hosted only)")."""
    return status == "not-found" and (not outlet or str(outlet).strip().lower().startswith("not found"))


def _base_name(outlet: str) -> str:
    return outlet.split(" (")[0].split(" — mirrored")[0].strip()


_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_YEAR = re.compile(r"^\d{4}$")
_ISO = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")


def date_kind(date: str | None) -> str:
    """'day' (YYYY-MM-DD), 'year' (the source gives the year only) or 'none' (no date recorded)."""
    if date and _DAY.match(date):
        return "day"
    if date and _YEAR.match(date):
        return "year"
    if date is None:
        return "none"
    raise ValueError(f"unexpected date format: {date!r}")


def last_check(note) -> str | None:
    """The latest ISO date written in a piece's status_note (the day its link was last checked), or None."""
    found = _ISO.findall(str(note or ""))
    return max(found) if found else None


def date_differs(date, note) -> bool:
    """True when the status_note records a publication date (day precision, before 2026) other than `date:`, i.e. the
    live page prints a different date than the archive."""
    if not date or len(date) != 10:
        return False
    note = str(note or "")
    found = _ISO.findall(note) + ["%s-%s-%s" % (y, mo, d) for d, mo, y in re.findall(r"\b(\d{2})\.(\d{2})\.(\d{4})\b", note)]
    return any(x < "2026-01-01" and x != date for x in found)


# The label each entry page opens with (written by tools/attribution.py), by attribution.
PAGE_LABEL = {"third-party": "Third-party material, kept for the record", "asrp-publication": "ASRP publication / Публикация ASRP"}


def _label_on_page(readme: Path, attribution) -> bool:
    """True when the entry page carries the label of its own attribution (counted on disk for the figures)."""
    return readme.exists() and PAGE_LABEL.get(attribution, "\0") in readme.read_text(encoding="utf-8")


def load_pieces() -> list[dict]:
    """One dict per press-mentions/<slug>/ folder that has a meta.yaml, sorted by date then slug."""
    pieces = []
    for d in sorted(p for p in PRESS.iterdir() if p.is_dir()):
        mp = d / "meta.yaml"
        if not mp.exists():
            continue
        m = read_yaml(mp)
        images = sorted(x for x in (d / "images").glob("image-*") if x.is_dir()) if (d / "images").is_dir() else []
        date = m.get("date")
        date = None if date in (None, "") else str(date)
        same = m.get("same_text") or []
        if m.get("origin") not in ORIGINS or not m.get("origin_basis"):
            raise ValueError(f"{d.name}/meta.yaml: origin must be one of {ORIGINS} and carry origin_basis")
        for x in same:
            if x.get("relation") not in RELATIONS or not (PRESS / str(x.get("id")) / "meta.yaml").exists():
                raise ValueError(f"{d.name}/meta.yaml: bad same_text entry {x}")
        pieces.append({
            "slug": d.name,
            "origin": m["origin"],
            "same_text": same,
            "original_checked": str(m.get("original_checked") or "") or None,
            "checked_via": m.get("original_checked_via"),
            "names_asrp": m.get("names_asrp"),
            "names_asrp_as": m.get("names_asrp_as"),  # the other name the piece uses for ASRP, when "ASRP" itself is not in it
            "not_counted": m.get("not_counted"),
            "not_counted_ru": m.get("not_counted_ru"),
            "page_date": str(m.get("page_date") or "") or None,
            "independent": independent(m.get("attribution"), m["origin"], m.get("original_checked"), m.get("not_counted"), same),
            "title_en": str(m.get("title") or d.name),
            "title_ru": str(m.get("title_ru") or m.get("title") or d.name),
            "date": date,  # "YYYY-MM-DD", "YYYY" (the source gives the year only) or None (no date on the page)
            "date_kind": date_kind(date),
            "checked": last_check(m.get("status_note")),
            "outlet": str(m.get("outlet") or ""),
            "url": m.get("original_source_url") or None,
            "status": str(m.get("status")),
            "uuid": m.get("uuid"),
            "attribution": m.get("attribution"),  # third-party | asrp-publication (label and NOTICE.md: tools/attribution.py)
            "venue": venue(m.get("attribution"), m.get("original_source_url"), m.get("author")),  # VENUES key, computed
            "no_publisher_page": no_publisher_page(str(m.get("status")), m.get("outlet")),
            "confidence": str(m.get("source_confidence")),  # does the opened page match the archived piece
            "date_differs": date_differs(date, m.get("status_note")),
            "full_text": (d / "article.ru.md").exists(),
            "translated": all((d / f"article.{lang}.md").exists() for lang in ("en", "es", "de")),
            "images": len(images),
            "record": (KNOW / "documents" / f"{d.name}.yaml").exists(),
            "language": str(m.get("language") or ""),
            "tags": [str(x) for x in m.get("tags") or []],
            "archive_copy": bool(m.get("archive_url")),
            "label_on_page": _label_on_page(d / "README.md", m.get("attribution")),
        })
    pieces.sort(key=lambda p: (p["date"] or "9999", p["slug"]))  # undated pieces last
    # outlet row: domain printed in the outlet name, else the URL host, else the domain another piece of the same
    # outlet carries, else the outlet name itself (a proper noun). Pieces whose original was not found share one row.
    known = {}
    for p in pieces:
        m = _DOMAIN_IN_NAME.search(p["outlet"])
        dom = m.group(1) if m else _host(p["url"])
        if dom and p["status"] != "not-found":
            known.setdefault(_base_name(p["outlet"]), dom)
    for p in pieces:
        if p["status"] == "not-found":
            p["row"] = None
            continue
        m = _DOMAIN_IN_NAME.search(p["outlet"])
        p["row"] = (m.group(1) if m else None) or _host(p["url"]) or known.get(_base_name(p["outlet"])) or p["outlet"]
    return pieces


def load_corner() -> dict:
    sources = {s["id"]: s for s in (read_yaml(KNOW / "sources.yaml") or {}).get("sources", [])}
    manifest = read_yaml(KNOW / "manifest.yaml") or {}
    aliases = {}
    for m in (manifest.get("source_aliases") or {}).values():
        aliases.update(m or {})
    findings, by_doc = [], {}
    for f in sorted((KNOW / "findings").glob("*.yaml")):
        rows = (read_yaml(f) or {}).get("findings") or []
        for x in rows:
            x["_doc_slug"] = f.stem
        by_doc[f.stem] = rows
        findings.extend(rows)
    documents = {}
    for f in sorted((KNOW / "documents").glob("*.yaml")):
        documents[f.stem] = (read_yaml(f) or {}).get("document") or {}
    claims = (read_yaml(KNOW / "claims.yaml") or {}).get("claims") or []
    runs = [read_yaml(f) for f in sorted((KNOW / "runs").glob("*.yaml"))]
    return {"sources": sources, "aliases": aliases, "findings": findings, "by_doc": by_doc,
            "documents": documents, "claims": claims, "runs": runs, "manifest": manifest}


def rests_on(f: dict, corner: dict) -> str:
    """What a finding rests on: 'self' (the piece's own words only), or the attribution of its other sources
    (implicit, named, explicit, speaker, none), or 'mixed' when they differ."""
    atts = set()
    for e in f.get("evidence") or []:
        s = e.get("source")
        if s in (None, "self"):
            continue
        s = corner["aliases"].get(s, s)
        atts.add((corner["sources"].get(s) or {}).get("attribution") or "unknown")
    if not atts:
        return "self"
    return atts.pop() if len(atts) == 1 else "mixed"


def claim_kind(c: dict) -> str:
    m = re.search(r"kind: ([\w-]+)", c.get("notes_en") or "")
    return m.group(1) if m else "unspecified"


def counts() -> dict:
    """Every number the hub shows. Written to guide/counts.json by tools/showcase/build_pages.py."""
    pieces = load_pieces()
    corner = load_corner()
    st = collections.Counter(p["status"] for p in pieces)
    dated = [p for p in pieces if p["date_kind"] == "day"]
    years = collections.Counter(p["date"][:4] for p in pieces if p["date"])
    rows = collections.Counter(p["row"] or "" for p in pieces)
    fnd = corner["findings"]
    claims = corner["claims"]
    rel = collections.Counter(lr.get("relation") for d in corner["documents"].values() for lr in d.get("links_research") or [])
    return {
        "pieces": len(pieces),
        "registered_before_2026_12": sum(1 for p in pieces if p["uuid"]),
        "status": {s: st.get(s, 0) for s in STATUSES},
        "full_text": sum(p["full_text"] for p in pieces),
        "metadata_only": sum(not p["full_text"] for p in pieces),
        "translated_en_es_de": sum(p["translated"] for p in pieces),
        "russian_only": sum(p["full_text"] and not p["translated"] for p in pieces),
        "pieces_with_images": sum(p["images"] > 0 for p in pieces),
        "images": sum(p["images"] for p in pieces),
        "date_first": min(p["date"] for p in dated),
        "date_last": max(p["date"] for p in dated),
        "year_only": sorted(p["slug"] for p in pieces if p["date_kind"] == "year"),
        "undated": sorted(p["slug"] for p in pieces if p["date_kind"] == "none"),
        "by_year": dict(sorted(years.items())),
        "as_of": max(filter(None, (p["checked"] for p in pieces)), default=None),
        # one source for "ASRP publication" everywhere: the `attribution` field (the retired `initiated_by` is not counted)
        "attribution": {k: sum(p["attribution"] == k for p in pieces) for k in ATTRIBUTIONS},
        "venue": {k: sum(p["venue"] == k for p in pieces) for k in VENUES},
        "venue_hosts": {k: dict(sorted(collections.Counter(_host(p["url"]) for p in pieces if p["venue"] == k).items()))
                        for k in VENUES[1:]},
        "no_publisher_page": sum(p["no_publisher_page"] for p in pieces),
        "attribution_by_year": {y: {k: sum((p["date"] or "")[:4] == ("" if y == "none" else y) and p["attribution"] == k for p in pieces)
                                    for k in ATTRIBUTIONS} for y in sorted(years) + (["none"] if any(not p["date"] for p in pieces) else [])},
        "labels_on_pages": {k: sum(p["attribution"] == k and p["label_on_page"] for p in pieces) for k in ATTRIBUTIONS},
        "original_link_recorded": sum(bool(p["url"]) for p in pieces),
        "archive_copy_linked": sum(p["archive_copy"] for p in pieces),
        "by_language": dict(sorted(collections.Counter(p["language"] for p in pieces).items(), key=lambda kv: (-kv[1], kv[0]))),
        # of the pieces whose original page opened at the check (status live): is it the same piece?
        "live_match": {"confirmed": sum(p["status"] == "live" and p["confidence"] == "confirmed" for p in pieces),
                       "probable": sum(p["status"] == "live" and p["confidence"] == "probable" for p in pieces),
                       "not_verified": sum(p["status"] == "live" and p["confidence"] not in ("confirmed", "probable") for p in pieces)},
        "date_differs": sorted(p["slug"] for p in pieces if p["date_differs"]),
        "outlets_confirmed": len([r for r in rows if r]),
        "by_outlet": dict(sorted(((r or "not-found", n) for r, n in rows.items()), key=lambda kv: (-kv[1], kv[0]))),
        "shared_urls": sorted({p["url"] for p in pieces if p["url"] and sum(q["url"] == p["url"] for q in pieces) > 1}),
        "knowledge": {
            "documents": len(corner["documents"]),
            "pieces_without_record": sum(not p["record"] for p in pieces),
            "findings": len(fnd),
            "core": sum(f.get("tier") == "core" for f in fnd),
            "record_status": dict(sorted(collections.Counter(f.get("record_status") for f in fnd).items())),
            "evidence_level": {lvl: sum(f.get("evidence_level") == lvl for f in fnd) for lvl in ("E0", "E1", "E2", "E3", "E4")},
            "basis": dict(sorted(collections.Counter(f.get("basis") for f in fnd).items())),
            "rests_on": dict(sorted(collections.Counter(rests_on(f, corner) for f in fnd).items(), key=lambda kv: -kv[1])),
            "sources": len(corner["sources"]),
            "source_resolution": dict(sorted(collections.Counter(s.get("resolution") for s in corner["sources"].values()).items())),
            "claims": len(claims),
            "claims_hold": sum((c.get("verification") or {}).get("semantic") == "pass" for c in claims),
            "claims_pending": sum((c.get("verification") or {}).get("semantic") == "pending" for c in claims),
            "claims_open": sum((c.get("verification") or {}).get("semantic") not in ("pass", "pending") for c in claims),
            "links_research": sum(rel.values()),
            "links_research_by_relation": dict(sorted(rel.items(), key=lambda kv: (-kv[1], kv[0]))),
            "runs": len(corner["runs"]),
            "data_as_of": max(str(x.get("checked") or x.get("as_of") or "") for x in fnd) if fnd else None,
        },
    }
