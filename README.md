# asrp.press

Archive of third-party press coverage of **ASRP** (Advanced Scientific Research Projects) — media
mentions of the organization, its people, and its research (lucid dreaming, sleep science,
neurotechnology) in outside publications.

## Why this repo exists

Press links rot: outlets restructure, articles get taken down, sites disappear. This repo preserves
each mention as full text with structured metadata, independent of whether the original URL still
loads. The Russian originals were recovered from an `asrp.media` production DB dump (2026-07-09),
where the mentions had been cached; a web-search pass (2026-07-10) then resolved and verified the
original-source URLs.

The archive is plain Markdown + YAML, designed to be readable by both humans and AI agents (it is
consumed as a source by the `asrp.memory` knowledge base).

## Contents

**[`press-mentions/`](press-mentions/)** — 23 entries, 2021–2024. Original outlets include
Аргументы и факты (samara.aif.ru), Типичный программист (tproger.ru), Московская правда,
РИА Новости / ПРАЙМ (1prime.ru), Аргументы недели, СеверПост, and others.

**Status:** 17 confirmed live · 1 confirmed dead (no archived snapshot) · 5 not found by web search.

Each entry is `press-mentions/<slug>/`:

```
press-mentions/<slug>/
├── README.md           # short summary: title, date/outlet, original source link, status, excerpt
├── meta.yaml           # structured metadata (title, date, outlet, url, status, tags, ...)
├── article.ru.md       # original article text (Russian)
├── article.en.md       # LLM translation
├── article.es.md       # LLM translation
├── article.de.md       # LLM translation
└── images/             # article images, where present (8 of 23 entries)
    └── image-NN/
        ├── photo.png   # downloaded image
        └── meta.yaml   # image metadata incl. AI-written description
```

The Russian body is the original text; EN/ES/DE were machine-translated from it (2026-07-10).
Images were downloaded from the source articles and archived with AI-described metadata per image.

See [`press-mentions/README.md`](press-mentions/README.md) for the full registry, status breakdown,
and confirmed original outlets, and [`press-mentions/meta.yaml`](press-mentions/meta.yaml) for the
machine-readable index.
