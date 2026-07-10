# asrp.press

External-memory layer: how ASRP is reflected in the outside world, as opposed to what ASRP publishes
about itself — third-party coverage only, not ASRP's own outreach. This repo attaches to
`asrp.memory` as a submodule under `press/`. Visibility: **private by default**.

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

---

## Source of truth

Context brief: `asrp.memory` (`context/05-submodule-layer.md` §3, `context/08-external-surface.md`
§6a/6b/6c), collected 2026-07-07 → 2026-07-09.
