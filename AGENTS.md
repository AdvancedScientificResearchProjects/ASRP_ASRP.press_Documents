[← ASRP_ASRP.press_Documents](README.md)

# AGENTS.md — rules for AI agents working in ASRP_ASRP.press_Documents

This repository is an archive of press pieces about ASRP and of pieces ASRP published itself, kept with outlet, date
and link status, plus a knowledge corner that records what the pieces claim. Machine-readable project record:
[`.asrp/project.yaml`](.asrp/project.yaml). It follows the ASRP repository, documentation, visual and quality
standards and the ASRP knowledge standard 1.2; those documents live in private ASRP repositories and are not needed
to work here: every check below runs from this repository alone.

## Never
- Never invent an outlet, date, byline, link or status. Unknown stays unknown: `not-found`, `unverified`, `null`.
- Never present a press statement as an ASRP result or as true. A finding records what a piece says; *documented* (stored as `proven`) means
  only that a second agent confirmed the piece says it.
- Never correct a third-party text; it is kept as the outlet wrote it ("Third-party material, kept for the record").
- Never call a patent application a patent, never write "the company's patent". Applicants are individuals.
  The rights holder and organization is Advanced Scientific Research Projects LLC (Florida); the Kazakh LLP is only
  the address for patent correspondence.
- Never add personal data (private contacts, home addresses, health of named people), secrets, prices or e-mail
  addresses other than info@asrp.tech.
- Never link a private repository or use a path that leads outside this repository in a public file.
- Never hand-edit a generated file (list below); fix its generator and rerun it.
- Never rename a piece folder: folder names are ids used by `knowledge/`, `index.json` and the company knowledge base.

## Generated files and their generators
| File | Generator |
|---|---|
| `README.md`, `README.ru.md`, `metadata.yaml`, `guide/CATALOG*.md`, `guide/FIGURES*.md`, `guide/figures/**/*.svg`, `guide/counts.json`, `guide/qa/PHONE_CHECK*.md`, `archive/*_pre-showcase_*` | `python3 tools/showcase/build_pages.py` |
| `guide/knowledge/*` | `python3 tools/build_knowledge_views.py` |
| `guide/ORIGINS.md`, `guide/ORIGINS.ru.md` | `python3 tools/build_origins.py` |
| `guide/qa/mobile_audit.*` | `python3 tools/showcase/mobile_audit.py` (needs playwright and markdown-it-py) |
| `press-mentions/index.json` | `node scripts/build-index.mjs` (after `npm ci`) |
| `NOTICE.md`, line 4 of `press-mentions/*/README.md`, the label lines after the H1 of `press-mentions/*/article.*.md` | `python3 tools/attribution.py` (from `attribution:` in each `meta.yaml`: `third-party` or `asrp-publication`) |

`press-mentions/README.md` and `press-mentions/meta.yaml` (the registry) are kept by hand.

## Origin of a piece
`meta.yaml` carries `origin` (`journalism`, `analysis`, `interview`, `press-release`, `reprint`, `translation`,
`asrp-text`, `not-established`) with `origin_basis`; `same_text` links copies and shared passages; `original_checked`
(date) with `original_checked_via` records that the original was opened; `not_counted` states why a piece is left out of
the independent count; `names_asrp` is recorded for counted pieces. Decide from the text, never from the title.
An interview or a press release is never independent confirmation.

## Showcase layer
The README twins, `metadata.yaml` and `guide/` are built from the files. `python3 -I tools/showcase/verify_no_loss.py`
must print `RESULT PASS`: every file of the base commit (`BASE_SHA` in `tools/showcase/showcase_facts.py`) outside the
content folders `press-mentions/` and `knowledge/` unchanged, the old README and passport archived byte-identical
after the redactions listed in `tools/showcase/redactions.json` (private links as plain text, applied to the base as
well; a "superseded" notice and one-line replacements of outdated statements, in the archived copy only),
every old link, anchor and English / Russian half of each old line present in `README.md` / `README.ru.md` (or waived
with a reason in `tools/showcase/waivers.json`). New entries do not fail it. Never edit the gate or the waivers to
make it pass. Figures are drawn with `tools/showcase/figures.py`.

## Before you finish
```
python3 -m pip install -r tools/requirements.txt
python3 tools/attribution.py && python3 tools/showcase/build_pages.py && python3 tools/build_knowledge_views.py && python3 tools/build_origins.py
npm ci && node scripts/build-index.mjs
python3 -m unittest discover -s tests/showcase
python3 -I tools/showcase/verify_no_loss.py
```
CI does not run these checks: its only workflow, `.github/workflows/press-index.yml`, rebuilds
`press-mentions/index.json`. Run them locally before you push. The knowledge corner is also checked with the
ASRP knowledge checker (standard 1.2) where that private tool is available: 0 errors.

## Language
English pages have a Russian twin (`X.md` / `X.ru.md`) with the same content; no mixed-language cells. Product names
(ASRP.art, ASRP.drift, Body Food System, …) are never translated. Knowledge records: English is the canon, Russian goes
in the `*_ru` fields and is written, not machine-generated. Russian article texts are the originals;
`article.en/es/de.md` are machine translations and are labelled so.
