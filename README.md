# asrp.press

External-memory layer: how ASRP is reflected in the outside world, as opposed to what ASRP publishes
about itself. This repo attaches to `asrp.memory` as a submodule under `press/`. Visibility: **private
by default** — some outreach material touches negotiations/defense contacts (NSWC IHD, DARPA) and must
not be public.

**Key split, don't mix these:**
- [`press-mentions/`](press-mentions/) — what **third parties** write about us (outside outlets,
  independent coverage).
- `outreach-log/` — what **we** publish/send ourselves (LinkedIn posts, outreach threads, contact
  cases). *Not built yet — seed material lives in `ASRP_ecosystem_marketing/README.md` in the
  `asrp.memory` brief; see "Planned" below.*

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

## `outreach-log/` (planned)

Not yet extracted into this repo. Seed content, once built:
- **Outreach cases** — 3 B2B cases (NSWC IHD/Cardillo, Cortical Labs, Stanford/Nolan Lab) from
  `ASRP_ecosystem_marketing/README.md`'s "Outreach Dynamics" section → `outreach-log/cases/`. Some of
  this is sensitive (negotiations, defense topics) — keep private even though the repo already is.
- **LinkedIn** — manual export of posts/outreach threads (bots are blocked from auto-collection) →
  `outreach-log/linkedin/`.
- Public partner list (`asrp.tech/collaborations`) stitches into the `partnerships/` layer of
  `asrp.memory` instead of being duplicated here — index/link only.

The canonical social-channel registry lives in `asrp.memory`'s `materials/channels.md`, not in this
repo or a separate archive — do not create a `channels/` folder here.

---

## Source of truth

Context brief: `asrp.memory` (`context/05-submodule-layer.md` §3, `context/08-external-surface.md`
§6a/6b/6c), collected 2026-07-07 → 2026-07-09.
