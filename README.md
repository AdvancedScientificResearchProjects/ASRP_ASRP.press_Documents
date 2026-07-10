# asrp.press

**Key split, don't mix these:**
- [`press-mentions/`](press-mentions/) — what **third parties** write about us (outside outlets,
  independent coverage).

---

## `press-mentions/`

23 entries of third-party coverage of ASRP, sourced from an `asrp.media` production DB dump
(2026-07-09) plus a 2026-07-10 web-search pass to resolve original-source URLs. Status: 15 confirmed
live, 1 confirmed dead (no archived snapshot), 7 not yet found.

Each entry is `press-mentions/<slug>/`:

```
press-mentions/<slug>/
├── README.md          # short summary: title, date/outlet, original source link, status, excerpt
├── meta.yaml           # structured metadata (title, date, outlet, url, status, tags, ...)
├── article.ru.md       # original article text (Russian)
├── article.en.md       # LLM translation
├── article.es.md       # LLM translation
└── article.de.md       # LLM translation
```

The Russian body is the original text; EN/ES/DE were machine-translated from it (2026-07-10). See
[`press-mentions/README.md`](press-mentions/README.md) for the full registry, status breakdown, and
confirmed original outlets.

## Source of truth

