#!/usr/bin/env python3
"""Generate data/press.jsonld (schema.org JSON-LD) from press-mentions/*/meta.yaml. Every value is read, none typed.

    python3 tools/build_jsonld.py           # write data/press.jsonld
    python3 tools/build_jsonld.py --check   # exit 1 if data/press.jsonld is stale or a node breaks the rules below
Needs PyYAML (tools/requirements.txt).

Graph: the ASRP Organization, a Dataset (this archive) and an ItemList of every entry.
  * Organization @id is the ROR id https://ror.org/03v7hjb52: the ASRP Research Hub's registry.jsonld names ASRP by
    the same ROR identifier/sameAs, so the two graphs join on it.
  * attribution third-party: NewsArticle (VideoObject on youtube.com, Article on wikipedia.org); publisher is the outlet
    as recorded, left out when the original was not found (status not-found); author only when meta.yaml records one, verbatim (a byline string, never split into made-up Persons).
  * attribution asrp-publication: Article (VideoObject / SocialMediaPosting on youtube.com / linkedin.com); creator is
    ASRP; author is the recorded byline, else ASRP; publisher is ASRP on ASRP's own channels, else the outlet.
  * headline: the title in the piece's language (title_ru for Russian pieces, title otherwise); the other title is
    alternativeHeadline. url / isBasedOn: original_source_url; archivedAt: archive_url. A null value is left out.
  * Licence: CC BY 4.0 covers ASRP's own material only; third-party texts are excluded (NOTICE.md).
No claim of a piece is restated here: nodes carry bibliographic metadata only.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import press_data as P  # noqa: E402

OUT = P.ROOT / "data" / "press.jsonld"
REPO = "https://github.com/AdvancedScientificResearchProjects/ASRP_ASRP.press_Documents"
BLOB = REPO + "/blob/main/"
RAW = "https://raw.githubusercontent.com/AdvancedScientificResearchProjects/ASRP_ASRP.press_Documents/main/"
ROR = "https://ror.org/03v7hjb52"
ORG = {"@type": "Organization", "@id": ROR, "name": "Advanced Scientific Research Projects LLC",
       "legalName": "Advanced Scientific Research Projects LLC", "alternateName": "ASRP",
       "url": "https://asrp.tech", "identifier": ROR, "sameAs": ROR}
CC_BY = "https://creativecommons.org/licenses/by/4.0/"
# outlets that are ASRP's own channels (publisher = ASRP); matched against meta.yaml `outlet`
OWN_CHANNEL = ("asrp.media", "ASRPmedia", "ADVANCED SCIENTIFIC RESEARCH PROJECTS LLC")
NOT_FOUND = "not found"


def node_type(m: dict, dom: str) -> str:
    if "youtube.com" in dom:
        return "VideoObject"
    if m["attribution"] == "third-party":
        return "Article" if "wikipedia.org" in dom else "NewsArticle"
    return "SocialMediaPosting" if "linkedin.com" in dom else "Article"


def outlet_node(outlet: str, row) -> dict | None:
    if not outlet or outlet.startswith(NOT_FOUND):
        return None
    o = {"@type": "Organization", "name": P._base_name(outlet)}
    if row and "." in row and " " not in row:
        o["url"] = "https://" + row
    return o


def piece_node(p: dict, m: dict) -> dict:
    page = f"{REPO}/tree/main/press-mentions/{p['slug']}"
    lang = m.get("language")
    titles = [str(m["title_ru"]), str(m["title"])] if lang == "ru" else [str(m["title"]), str(m.get("title_ru") or "")]
    dom = P._host(p["url"]) or ""
    own = m["attribution"] == "asrp-publication"
    n = {"@type": node_type(m, dom), "@id": page + "#publication", "name": titles[0], "headline": titles[0]}
    if titles[1] and titles[1] != titles[0]:
        n["alternativeHeadline"] = titles[1]
    if p["date"]:
        n["datePublished"] = p["date"]
    if lang:
        n["inLanguage"] = lang
    if p["url"]:
        n["url"] = p["url"]
        n["isBasedOn"] = p["url"]
    if m.get("archive_url"):
        n["archivedAt"] = m["archive_url"]
    if m.get("author"):
        n["author"] = str(m["author"])
    elif own:
        n["author"] = {"@id": ROR}
    if own:
        n["creator"] = {"@id": ROR}
    if own and any(k in p["outlet"] for k in OWN_CHANNEL):
        n["publisher"] = {"@id": ROR}
    else:
        pub = None if m.get("status") == "not-found" else outlet_node(p["outlet"], p["row"])
        if pub:
            n["publisher"] = pub
    # asrp_role in meta.yaml: "subject" (default) or "mentioned" (ASRP is not the subject of the piece).
    role = m.get("asrp_role", "subject")
    if role not in ("subject", "mentioned"):
        raise SystemExit(f"{p['slug']}/meta.yaml: asrp_role must be subject or mentioned, not {role!r}")
    n["about" if role == "subject" else "mentions"] = {"@id": ROR}
    n["mainEntityOfPage"] = page
    n["genre"] = "ASRP publication" if own else "third-party material, kept for the record"
    tr = [lg for lg in ("en", "es", "de") if (P.PRESS / p["slug"] / f"article.{lg}.md").exists()]
    if tr:
        n["workTranslation"] = [{"@type": "CreativeWork", "inLanguage": lg, "url": f"{BLOB}press-mentions/{p['slug']}/article.{lg}.md",
                                 "description": "machine translation"} for lg in tr]
    return n


def render() -> str:
    c = P.counts()
    pieces = P.load_pieces()
    graph = [ORG]
    nodes = []
    for p in pieces:
        m = P.read_yaml(P.PRESS / p["slug"] / "meta.yaml")
        nodes.append(piece_node(p, m))
    a = c["attribution"]
    graph.append({
        "@type": "Dataset", "@id": REPO + "#dataset", "name": "ASRP Press Archive", "alternateName": "Архив прессы ASRP",
        "description": (f"Archive of press coverage of Advanced Scientific Research Projects LLC (ASRP) and of publications by "
                        f"ASRP authors, kept for the record: {c['pieces']} entries ({a['third-party']} third-party, "
                        f"{a['asrp-publication']} ASRP publications), {c['date_first'][:4]}-{c['date_last'][:4]}, with outlet, "
                        "author where recorded, date, original and archived links. What a press piece says about ASRP is "
                        "the statement of that piece, not ASRP's finding; where the origin is not established, the entry says so."),
        "url": REPO, "creator": {"@id": ROR}, "publisher": {"@id": ROR}, "about": {"@id": ROR},
        "inLanguage": ["en", "ru"], "isAccessibleForFree": True,
        "license": CC_BY,
        "usageInfo": BLOB + "NOTICE.md",
        "conditionsOfAccess": ("CC BY 4.0 covers ASRP's own texts, metadata, indexes and README files. Third-party press "
                               "texts and images are excluded: they are not licensed by ASRP; rights stay with each author "
                               "and outlet (NOTICE.md)."),
        "temporalCoverage": f"{c['date_first']}/{c['date_last']}",
        "dateModified": c["as_of"],
        "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": RAW + "press-mentions/index.json"},
                         {"@type": "DataDownload", "encodingFormat": "application/ld+json", "contentUrl": RAW + "data/press.jsonld"}],
        "mainEntity": {"@id": REPO + "#itemlist"},
    })
    graph.append({"@type": "ItemList", "@id": REPO + "#itemlist", "name": "ASRP Press Archive: entries",
                  "itemListOrder": "https://schema.org/ItemListOrderAscending", "numberOfItems": len(nodes),
                  "itemListElement": [{"@type": "ListItem", "position": i, "item": n} for i, n in enumerate(nodes, 1)]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1) + "\n"


def problems(text: str) -> list[str]:
    """Rules --check enforces on the rendered graph."""
    out = []
    g = json.loads(text)["@graph"]
    items = next(x for x in g if x["@type"] == "ItemList")["itemListElement"]
    if len(items) != len(P.load_pieces()):
        out.append(f"ItemList has {len(items)} items, archive has {len(P.load_pieces())}")

    def walk(v, path):
        if v is None or v == "" or v == []:
            out.append(f"empty value at {path}")
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, f"{path}.{k}")
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{path}[{i}]")
    walk(g, "@graph")
    for it in items:
        n = it["item"]
        for k in ("@type", "@id", "name", "headline", "mainEntityOfPage"):
            if k not in n:
                out.append(f"{n.get('@id')}: missing {k}")
        if ("about" in n) == ("mentions" in n):
            out.append(f"{n.get('@id')}: needs exactly one of about / mentions")
    return out


if __name__ == "__main__":
    text = render()
    bad = problems(text)
    if bad:
        sys.exit("data/press.jsonld: " + "; ".join(bad[:10]))
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            sys.exit("data/press.jsonld is stale: run python3 tools/build_jsonld.py")
        print(f"data/press.jsonld up to date ({len(json.loads(text)['@graph'][-1]['itemListElement'])} items)")
    else:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text(text, encoding="utf-8")
        print(f"wrote {OUT.relative_to(P.ROOT)}")
