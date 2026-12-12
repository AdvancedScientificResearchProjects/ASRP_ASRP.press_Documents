[← asrp.press](README.md)

# AGENTS.md — rules for AI agents working in asrp.press

This repository is an archive of **other people's words** about ASRP: third-party press pieces, kept with outlet, date
and link status, plus a knowledge corner that records what the pieces claim. Machine-readable project record:
[`.asrp/project.yaml`](.asrp/project.yaml). Standards: `ASRP_Agents_Hierarchy/docs/standards/` (repository,
documentation, visual, quality) and the ASRP knowledge standard 1.2 (asrp.memory `rules/knowledge-standard.md`).

## Never
- Never invent an outlet, date, byline, link or status. Unknown stays unknown: `not-found`, `unverified`, `null`.
- Never present a press statement as an ASRP result or as true. A finding records what a piece says; `proven` means
  only that a second agent confirmed the piece says it.
- Never call a patent application a patent, never write "the company's patent". Applicants are individuals.
- Never add personal data (private contacts, home addresses, health of named people), secrets, prices or e-mail
  addresses other than info@asrp.tech.
- Never copy the full text of a piece that is kept as metadata only; those six stay metadata and link.
- Never hand-edit a generated file (list below); fix its generator and rerun it.
- Never rename a piece folder: folder names are ids used by `knowledge/`, `index.json` and asrp.memory.

## Generated files and their generators
| File | Generator |
|---|---|
| `docs/counts.json`, `docs/visuals/*.svg`, `press-mentions/README.md`, `press-mentions/README.ru.md`, `press-mentions/meta.yaml`, the `generated:` blocks in `README.md`, `README.ru.md`, `metadata.yaml` | `python3 tools/build_press.py` |
| `docs/knowledge/*`, the contents block of `knowledge/README.md` | `python3 tools/build_knowledge_views.py` |
| `press-mentions/index.json` | `node scripts/build-index.mjs` (CI on main) |

## Before you finish
```
python3 tools/build_press.py && python3 tools/build_knowledge_views.py
node scripts/build-index.mjs            # after npm ci
python3 -m unittest discover -s tests
python3 <asrp.memory>/tools/check_knowledge.py .    # knowledge corner: 0 errors
```

## Language
English pages have a Russian twin (`X.md` / `X.ru.md`) with the same content; no mixed-language cells. Knowledge
records: English is the canon, Russian goes in the `*_ru` fields and is written, not machine-generated (ADR-0006 D11).
Russian article texts are the originals; `article.en/es/de.md` are machine translations and are labelled so.
