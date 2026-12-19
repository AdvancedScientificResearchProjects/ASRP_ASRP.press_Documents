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
B = "https://github.com/AdvancedScientificResearchProjects/ASRP_ASRP.press_Documents/blob/main/"


def render() -> str:
    c = P.counts()
    s = c["status"]
    return f"""# ASRP Press Archive

> Archive of press coverage of Advanced Scientific Research Projects LLC (ASRP) and of publications by
> ASRP authors, kept for the record: {c['pieces']} entries, {c['date_first'][:4]}-{c['date_last'][:4]}. Each entry has a
> structured meta.yaml; {c['full_text']} also carry the archived text and {c['metadata_only']} are metadata and a link only.
> Machine-readable index: {B}press-mentions/index.json; schema.org JSON-LD: {B}data/press.jsonld.

## Read first
- [README]({B}README.md): overview and status of the archive (Russian: [README.ru.md]({B}README.ru.md))
- [Registry of entries]({B}press-mentions/README.md): one row per entry; each entry folder has its own meta.yaml
- [Knowledge corner]({B}knowledge/README.md): what the press says about ASRP research, checked claim by claim
- [Passport]({B}metadata.yaml): machine-readable summary, generated from the repository files
- [LICENSE]({B}LICENSE) and [NOTICE]({B}NOTICE.md): terms, and what the licence does not cover
- [JSON-LD]({B}data/press.jsonld): schema.org Dataset and ItemList of all {c['pieces']} entries (written by tools/build_jsonld.py)

## Related
- [ASRP Research Hub](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub): registry of ASRP studies; its JSON-LD names ASRP by the same ROR id (https://ror.org/03v7hjb52)

## Caveats
- The press texts are third-party works kept for the record. What a press piece says about ASRP is the outlet's statement, not ASRP's finding.
- {c['initiated_by_asrp']} entries are ASRP's own columns, interviews and posts (attribution: asrp-publication); they are marked separately from outside coverage.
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
