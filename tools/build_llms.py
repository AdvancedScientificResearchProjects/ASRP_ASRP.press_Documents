#!/usr/bin/env python3
"""Generate llms.txt (llmstxt.org format) from the repository files. Every number is computed, none typed.

    python3 tools/build_llms.py           # write llms.txt
    python3 tools/build_llms.py --check   # exit 1 if llms.txt is stale
Needs PyYAML (tools/requirements.txt).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import press_data as P  # noqa: E402

OUT = P.ROOT / "llms.txt"
ORG = "https://github.com/AdvancedScientificResearchProjects"
B = ORG + "/ASRP_ASRP.press_Documents/blob/main/"


def render() -> str:
    c = P.counts()
    s = c["status"]
    return f"""# ASRP Press Archive

> Archive of third-party press coverage of Advanced Scientific Research Projects LLC (ASRP) and of
> publications by ASRP authors, kept for the record: {c['pieces']} entries, {c['date_first'][:4]}-{c['date_last'][:4]}. Each entry has a
> structured meta.yaml; {c['full_text']} also carry the archived text and {c['metadata_only']} are metadata and a link only.
> Machine-readable index: {B}press-mentions/index.json; schema.org JSON-LD: {B}data/press.jsonld.

## Read first
- [README]({B}README.md): overview and status of the archive (Russian: [README.ru.md]({B}README.ru.md))
- [Catalog]({B}guide/CATALOG.md): all {c['pieces']} entries by year with outlet, link status and what is kept (complete, generated)
- [Registry of entries]({B}press-mentions/README.md): the entries by status and by number (Russian: [README.ru.md]({B}press-mentions/README.ru.md)); each entry folder has its own meta.yaml
- [Knowledge views]({B}guide/knowledge/README.md): the public brief: what each piece claims, what that rests on, which corpus claims hold
- [Knowledge corner]({B}knowledge/README.md): records of what each piece claims, checked by agents, not by humans
- [Site map]({B}guide/README.md): every page of the archive and how the pages are generated and checked
- [Passport]({B}metadata.yaml): machine-readable summary, generated from the repository files
- [LICENSE]({B}LICENSE) and [NOTICE]({B}NOTICE.md): terms, and what the licence does not cover
- [JSON-LD]({B}data/press.jsonld): schema.org Dataset and ItemList of all {c['pieces']} entries (written by tools/build_jsonld.py)

## Related
- [ASRP_Research_Hub]({ORG}/ASRP_Research_Hub): registry of ASRP studies, publications and patent applications; its JSON-LD names ASRP by the same ROR id (https://ror.org/03v7hjb52)
- [ASRP_Ecosystem_Marketing]({ORG}/ASRP_Ecosystem_Marketing): the ASRP ecosystem, its directions and products
- [ASRP_ASRP.media_Documents]({ORG}/ASRP_ASRP.media_Documents): ASRP's own media channel asrp.media, the source of the first entries' Russian texts

## Caveats
- Third-party pieces are kept for the record as the outlet wrote them. What a press piece says about ASRP is the statement of that piece, not ASRP's finding; where the origin is not established, the entry says so.
- {c['attribution']['asrp-publication']} entries are ASRP's own columns, interviews and posts and {c['attribution']['third-party']} are third-party pieces (field `attribution` in each meta.yaml); each entry page carries its label.
- Of the ASRP publications, {c['venue']['asrp-channel']} are on ASRP's own channels (ASRP's sites and ASRP's own accounts: {", ".join(c['venue_hosts']['asrp-channel'])}) and {c['venue']['asrp-author-platform']} are by ASRP authors on third-party platforms ({", ".join(c['venue_hosts']['asrp-author-platform'])}): not independent editorial coverage.
- {c['no_publisher_page']} entries are archived text with no publisher page found (status not-found, no outlet known).
- Link status as of {c['as_of']}: {s['live']} live, {s['not-found']} not found, {s['unverified']} unverified. Unknown values stay unknown.
- Patents named in the archive are applications, not granted patents.
- ASRP Science is ASRP's own imprint; peer review is not documented there.
- No claim here is clinically validated; nothing is medical advice.
- Translations (EN, ES, DE) are machine translations of the Russian original.
"""


if __name__ == "__main__":
    text = render()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            sys.exit("llms.txt is stale: run python3 tools/build_llms.py")
        print("llms.txt up to date")
    else:
        OUT.write_text(text, encoding="utf-8")
        print(f"wrote {OUT.name}")
