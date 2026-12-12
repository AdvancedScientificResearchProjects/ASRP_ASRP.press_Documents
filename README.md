# asrp.press — ASRP in other people's press

<!-- asrp.memory:passport -->
> **Passport / Паспорт:** `asrp.press` · status `active` · classification `PUBLIC` · mounted in [asrp.memory](https://github.com/AdvancedScientificResearchProjects/asrp.memory) at `sources/press` · machine-readable: [`metadata.yaml`](./metadata.yaml)

English | [Русский](README.ru.md)

Outside outlets wrote about ASRP (Advanced Scientific Research Projects), its people and its research: lucid dreaming,
sleep, neurotechnology, markets. Press links die: outlets restructure, pages are taken down. This archive keeps each
piece with its outlet, date, link status and, where ASRP holds it, the original Russian text, so the record survives
the link. A knowledge corner then reads the pieces as one body and records what they claim and what each claim rests on.

It holds other people's words. It is **not** an experimental study: there are no protocols or results here, and a
statement does not become a finding because a newspaper printed it.

<!-- generated:summary -->
**34 pieces** from 13 confirmed outlets, 2021-08-10 to 2025-06-20. Link check: **24 live**, 5 original not found, 5 not checked yet. Russian text kept for 28; 23 also have EN/ES/DE machine translations; 6 are metadata and link only.
<!-- /generated:summary -->

![One mark per press piece on a timeline, one row per outlet; mark shape shows whether the original link is live, not found or not checked yet](docs/visuals/clippings-wall.en.svg)

## Three ways in

| You want to | Start here | Then |
|---|---|---|
| find a piece, its date, outlet and original link | [Registry by year](press-mentions/README.md) | the piece folder: `README.md`, `article.ru.md`, `meta.yaml` |
| know what the press says ASRP found, and whether a study backs it | [Knowledge views](docs/knowledge/README.md) | [hub map](knowledge/hub.md), [hub claims](knowledge/claims.yaml), [corner guide](knowledge/README.md) |
| use the archive as data | [`metadata.yaml`](metadata.yaml), [`press-mentions/index.json`](press-mentions/index.json), [`docs/counts.json`](docs/counts.json) | [`knowledge/`](knowledge/README.md), [AGENTS.md](AGENTS.md) |

## What the archive keeps

![Five bars, each covering all pieces: link status, text kept or metadata only, translations, images, knowledge record](docs/visuals/what-is-kept.en.svg)

- **Russian originals** come from ASRP's own `asrp.media` database dump (2026-07-09), where the pieces had been cached.
  A web-search pass on 2026-07-10 matched them to the outlets' pages.
- **Translations** (`article.en.md`, `article.es.md`, `article.de.md`) are machine (LLM) translations of the Russian
  text, made 2026-07-10. Quote the Russian original.
- **Metadata only.** Six pieces were found later through links supplied and opened on 2026-07-10. Copying freshly
  fetched third-party journalism was left out on purpose; they keep title, date, outlet, status and the link.
- **Added 2026-12-11.** Five pieces from outside outlets that name ASRP: Russian text, outlet and date from the text;
  the original link is not matched yet (`unverified`).
- Outlet names and dates are taken from the pieces as printed; none is invented. A link that is not found stays
  `not-found`.

## What the press claims, and what it rests on

![Bars: what the findings rest on; the evidence level of the same findings; how many hub claims hold as worded](docs/visuals/what-it-rests-on.en.svg)

<!-- generated:corner -->
The knowledge corner holds **28 document records** (one per piece with text; 6 pieces have no text to read), **822 findings** (161 core) and **184 sources** (76 identified, 20 probable, 88 unresolved). Every finding is at **E0 or E1**: the press claims, or names a document without showing data (630 E0, 192 E1, none higher). Record status: 411 proven, 259 stated, 152 open. Of **48 hub claims** about the corpus, 29 hold as worded and 19 are open. 45 links point from pieces to ASRP research records (24 same_topic, 9 explains, 9 qualifies, 2 disputed_by, 1 hypothesis_source); a retelling is never counted as support. Data as of 2026-12-11.
<!-- /generated:corner -->

How to read the two axes (ASRP knowledge standard, ADR-0006 D4): `record_status` says whether the **record** is right
(`proven` = a second agent confirmed the piece really says this; it does **not** mean the claim is true), and the
evidence level `E0`–`E4` says how strong the **claim** is. A press retelling of an ASRP study is recorded as
`explains`, never as support; for what the study itself shows, go to the research corner the link names.

## Layout

```
asrp.press/
├── README.md, README.ru.md      this page
├── metadata.yaml                machine-readable passport and counts
├── press-mentions/
│   ├── README.md, README.ru.md  registry by year (generated)
│   ├── meta.yaml, index.json    machine registries (generated)
│   └── <slug>/                  one folder per piece
│       ├── README.md            title, date, outlet, link, status
│       ├── meta.yaml            structured metadata
│       ├── article.ru.md        Russian text (original)
│       ├── article.{en,es,de}.md  machine translations
│       └── images/image-NN/     archived images with a meta.yaml each
├── knowledge/                   knowledge corner (ASRP knowledge standard 1.2, content hub)
├── docs/
│   ├── knowledge/               knowledge views (generated)
│   ├── visuals/                 the pictures on this page (generated)
│   └── counts.json              every number on this page (generated)
├── tools/                       generators (Python)
├── scripts/build-index.mjs      builds press-mentions/index.json (Node)
└── tests/                       checks that run in CI
```

Every number on this page is computed from the files by [`tools/build_press.py`](tools/build_press.py); the knowledge
views by [`tools/build_knowledge_views.py`](tools/build_knowledge_views.py). How to add a piece and regenerate:
[CONTRIBUTING.md](CONTRIBUTING.md).

## Rights

The pieces belong to their outlets and authors. They are archived here as a record of what was published about ASRP,
not republished as ASRP's own work, and no licence is granted over them. Rights holders who want a piece removed or
reduced to a link can write to info@asrp.tech. Bylines are public; no private contact data of journalists or sources
is stored. Details: [SECURITY.md](SECURITY.md).

## Related repositories

| Repository | Relation to this archive |
|---|---|
| [asrp.memory](https://github.com/AdvancedScientificResearchProjects/asrp.memory) | reads this archive at `sources/press` |
| [asrp.research-hub](https://github.com/AdvancedScientificResearchProjects/asrp.research-hub) | holds the research records that `links_research` in `knowledge/` point to |
| [Banchenko_Dream_Research_Study](https://github.com/AdvancedScientificResearchProjects/Banchenko_Dream_Research_Study) | the dream-synchronisation study several pieces retell |
| [ASRP_Agents_Hierarchy](https://github.com/AdvancedScientificResearchProjects/ASRP_Agents_Hierarchy) | repository, documentation and visual standards this archive follows (`.asrp/project.yaml`) |

Some of these repositories are not public; a link may need organisation access.

### Patent applications (cross-reference only)

This archive is a record of press coverage and is not the subject of any patent filing. The applications below are
listed only so a reader can tell them apart from what the press says. They are applications, not granted patents,
unless the linked filing shows a grant; this archive asserts no grant. Two press pieces rest the Body Food System
concept on a US Copyright Office registration, which is not a patent (hub claim `c-bfs-copyright-record-shared`).

| Subject | Application | Filing record |
|---|---|---|
| Fractal Biomedical System | KZ 2025/1095.1 | [repository](https://github.com/denisbanchenko/Kazpatent_Fractal_Biomedical_System_Patent) |
| ASRP.art | KZ 2025/0592.1 + PCT | [repository](https://github.com/denisbanchenko/Kazpatent_Axionetic_Sensing_Reactions_Platform_in_Art_Patent) |
| ASRP.drift | KZ 2026/0347.1 (incoming no. 413554) | [repository](https://github.com/denisbanchenko/Kazpatent_Advanced_Synchro_Resonance_Platform_For_Deep_Resonant_Patent) |
| GFS | KZ 2025/1096.1 | [repository](https://github.com/denisbanchenko/Kazpatent_Global_Forecasting_System_Patent) |
| Biophotonic Neurodiagnostic | KZ 2025/1097.1 | [repository](https://github.com/denisbanchenko/Kazpatent_Biophotonic_Neurodiagnostic_System_Patent) |
| Inspira-X | KZ 2025/0914.1 | [repository](https://github.com/denisbanchenko/Kazpatent_Inspira-X_Respiratory_Analysis_Patent) |
| Body Food System | number not recorded here | [repository](https://github.com/denisbanchenko/Kazpatent_Body_Food_System_Patent) |

## Security, contributing, agents

[SECURITY.md](SECURITY.md) (classification, what is never stored, how to report) ·
[CONTRIBUTING.md](CONTRIBUTING.md) (add a piece, regenerate, checks) · [AGENTS.md](AGENTS.md) (rules for AI agents).

## Contact

| Field | Value |
|---|---|
| **Organization** | ТОО "Перспективные Научно-Исследовательские Разработки" / Advanced Scientific Research Projects LLP |
| **Country** | Republic of Kazakhstan |
| **Website** | [asrp.tech](https://asrp.tech) |
| **Email** | info@asrp.tech |

| Purpose | Contact |
|---|---|
| **General inquiries** | info@asrp.tech |
| **Research collaboration** | info@asrp.tech |
| **Security issues** | info@asrp.tech |

> ⚠️ **Address:** use the organization's registered address only — not any member's home address.
