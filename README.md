# ASRP PRESS ARCHIVE

<!-- asrp.memory:passport -->
> **Passport / Паспорт:** `asrp.press` · status `active` · classification `PUBLIC` · mounted in [asrp.memory](https://github.com/AdvancedScientificResearchProjects/asrp.memory) at `sources/press` · machine-readable: [`metadata.yaml`](./metadata.yaml)

English · [Русский](README.ru.md)

**Archive of third-party press coverage of ASRP (Advanced Scientific Research Projects)**

---

<div align="center">

| Repository | Status |
|-------------------------|----------------|
| `asrp.press` | ACTIVE |

**Organization:** Advanced Scientific Research Projects (ASRP)

[![ASRP](https://img.shields.io/badge/ASRP-Research-blue)](https://github.com/AdvancedScientificResearchProjects)
[![Language](https://img.shields.io/badge/Language-EN%2F%2FRU-brightgreen)]()
[![Mode](https://img.shields.io/badge/Mode-Hub-informational)]()
[![Status](https://img.shields.io/badge/Status-Active-success)]()

**Part of Advanced Scientific Research Projects (ASRP) Ecosystem**

</div>

---

**Navigate:** [What it is](#what-it-is) · [Find a piece](#find-a-piece) · [Status](#status) · [Check a claim](#check-a-claim) · [Structure](#structure) · [Security](#security) · [ASRP Ecosystem](#asrp-ecosystem) · [Contact](#contact) · [How this page is built](#how-this-page-is-built) · [Navigation index](#navigation-index)

**Guide:** [Catalog of all 34 pieces](guide/CATALOG.md) · [Figures](guide/FIGURES.md) · [Knowledge views](guide/knowledge/README.md) · [Previous README (archive)](archive/README_2026-12-12_pre-showcase.md)

## What it is

<a id="overview--обзор"></a>

This archive keeps **34** pieces of outside journalism that name ASRP, its people or its research, dated 2021-08-10 to 2025-06-20, from 13 confirmed outlets; for 5 pieces the original outlet was not found. It holds other people's words, not ASRP's results. Every number on this page is computed from the files by `tools/showcase/build_pages.py`; the previous README's own numbers (29 entries, 2021–2024, July 2026) are kept below as it wrote them.

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/clippings-wall-mobile.en.svg"><img src="guide/figures/clippings-wall.en.svg" alt="Every piece on its date and outlet"></picture>

<details><summary>Figure description</summary>

34 pieces, 2021-08-10 to 2025-06-20. One mark is one piece; one row is one outlet. Each mark sits on the piece's date; its shape gives the link status. Pieces per outlet: samara.aif.ru 7, tproger.ru 7, mospravda.ru 3, 1prime.ru 2, digital-report.ru 2, argumenti.ru 1, get-investor.ru 1, kp.ru 1, postnews.ru 1, qje.su 1, rzd-partner.ru 1, severpost.ru 1, РИА Новости 1, outlet not confirmed 5. Pieces per year: 2021 7, 2022 7, 2023 13, 2024 6, 2025 1. Link to the original: live: original found and loads (24); original not found (5); not checked yet (5).

</details>

### From the previous README

This repository is a **press archive** — a curated record of third-party press coverage of **ASRP** (Advanced Scientific Research Projects): media mentions of the organization, its people, and its research (lucid dreaming, sleep science, neurotechnology) published by outside outlets between 2021 and 2024.

**Why this repo exists.** Press links rot: outlets restructure, articles get taken down, sites disappear. This repo preserves each mention as full text with structured metadata, independent of whether the original URL still loads. The Russian originals were recovered from an `asrp.media` production database dump (2026-07-09), where the mentions had been cached; a web-search pass (2026-07-10) then resolved and verified the original-source URLs.

The archive is plain Markdown + YAML, designed to be readable by both humans and AI agents (it is consumed as a source by the `asrp.memory` knowledge base). It is **not** an experimental study — there are no protocols, results, or experimental-design sections here; the [`press-mentions/`](press-mentions/) registry is the central index.

## Find a piece

<a id="press-mentions-registry--реестр-упоминаний-прессы"></a>

- [guide/CATALOG.md](guide/CATALOG.md): all 34 pieces by date, with outlet, link status and what the archive keeps; built from each piece's `meta.yaml`.
- [`press-mentions/README.md`](press-mentions/README.md): the registry as kept by hand; it lists 29 pieces (the 5 newer folders are in the catalog). Its `meta.yaml` sets every entry to `unverified`; the per-piece `meta.yaml` carries the checked status.
- [`press-mentions/index.json`](press-mentions/index.json): machine index written by `scripts/build-index.mjs`; [`metadata.yaml`](metadata.yaml): the repository passport.

**EN / RU:** The full registry — every entry with its title, date, original outlet, status, and links — lives in [`press-mentions/README.md`](press-mentions/README.md). That file is the central index for this archive. The machine-readable index is [`press-mentions/meta.yaml`](press-mentions/meta.yaml).

## Status

<a id="status-breakdown--разбивка-по-статусам"></a>

| What · computed from | Value |
|---|---:|
| Pieces (folders in `press-mentions/` with a `meta.yaml`)<br><sub>`press-mentions/*/meta.yaml`</sub> | 34 |
| Original link: live / not found / not checked yet<br><sub>`status:` in each piece's `meta.yaml`</sub> | 24 / 5 / 5 |
| Russian text kept (`article.ru.md`)<br><sub>files present in each piece folder</sub> | 28 |
| Metadata and link only (copyright)<br><sub>pieces without `article.ru.md`</sub> | 6 |
| Machine translations EN, ES, DE (`article.en/es/de.md`)<br><sub>files present</sub> | 23 |
| Pieces with images<br><sub>`images/image-*` folders</sub> | 8 (24 images) |
| Dates<br><sub>`date:`</sub> | 2021-08-10 – 2025-06-20 |
| Listed in the registry `press-mentions/meta.yaml`<br><sub>`entities` of the registry</sub> | 29 |

Not listed in the registry yet: `mospravda-chatgpt-2023-02-08`, `ria-fazy-luny-2025-06-20`, `tproger-neurointerfaces-hr-2024-12-05`, `tproger-pet-projects-2024-03-25`, `tproger-vr-lucid-dreams-2024-12-09`.

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/what-is-kept-mobile.en.svg"><img src="guide/figures/what-is-kept.en.svg" alt="What the archive keeps of each piece"></picture>

<details><summary>Figure description</summary>

Each bar is all 34 pieces. Numbers are pieces unless marked. Link to the original: 24 live, 5 not found, 5 not checked yet. Text in the archive: 28 Russian text kept, 6 metadata and link only (copyright). Machine translations to EN, ES, DE: 23 translated, 5 Russian only, 6 no text. Images from the original page: 8 with images, 26 without, 24 images in all. Record in the knowledge corner: 28 record, 6 no text to read.

</details>

### Status breakdown in the previous README

| Status | Count | Meaning |
|---|---|---|
| **Live — full text archived** | 18 | Original outlet found and loads; full text + translations preserved |
| **Live — metadata only** | 6 | Confirmed live via user-supplied URL, archived as metadata + link (added 2026-07-10) |
| **Not found by web search** | 5 | Original could not be resolved by the 2026-07-10 web-search pass; kept honest |
| **Total** | **29** | 2021–2024 / 2021–2024 |

**EN:** 24 confirmed live (18 with full text, 6 metadata-only) · 5 not found. Outlet names and dates are taken from the original articles; none are invented.

**Last Updated:** July 2026
**Status:** The archive holds 29 third-party press mentions (2021–2024); 24 are confirmed live and 5 were not found by web search, with no invented outlets or dates.

## Check a claim

The knowledge corner (`knowledge/`) reads the pieces as a body: what each one states, what the statement rests on, and which statements about the whole corpus hold. A finding records what a piece says; it is not an ASRP result and not a verified fact.

| What · computed from | Value |
|---|---:|
| Pieces with a document record<br><sub>`knowledge/documents/*.yaml`</sub> | 28 |
| Findings: what a piece says, one statement each<br><sub>`knowledge/findings/*.yaml`</sub> | 822 |
| Record status proven / stated / open<br><sub>`record_status`; `proven` means a second agent confirmed the piece says it, not that it is true</sub> | 411 / 259 / 152 |
| Evidence level E0 / E1 / E2–E4<br><sub>`evidence_level`</sub> | 630 / 192 / 0 |
| Sources the pieces cite<br><sub>`knowledge/sources.yaml`</sub> | 184 (76 resolved, 20 probable, 88 unresolved) |
| Hub claims about the whole corpus<br><sub>`knowledge/claims.yaml`, `verification.semantic`</sub> | 48 (29 hold as worded, 19 open) |

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/what-it-rests-on-mobile.en.svg"><img src="guide/figures/what-it-rests-on.en.svg" alt="What the press statements rest on"></picture>

<details><summary>Figure description</summary>

822 findings recorded from 28 pieces in the knowledge corner (knowledge/findings/). What each finding rests on: the piece's own words only 503; unnamed sources: “scientists say” 114; a named person, body or work, no reference 112; a printed reference: title, link or DOI 84; a mix of the above 9. Strength of evidence of the same findings: E0 only claimed: 630, E1 a document, no data shown: 192, E2, E3, E4: 0. Hub claims: statements about the whole corpus (knowledge/claims.yaml): 29 hold as worded, 19 open: the verifier found only a narrower wording.

</details>

Views per piece and per claim: [guide/knowledge/README.md](guide/knowledge/README.md) (built by `tools/build_knowledge_views.py`). Records: [`knowledge/README.md`](knowledge/README.md), [`knowledge/hub.md`](knowledge/hub.md), [`knowledge/claims.yaml`](knowledge/claims.yaml).

## Structure

<a id="structure--структура"></a>

```
asrp.press/
├── README.md                    # this file — archive overview (EN/RU)
├── metadata.yaml                # machine-readable point of truth
└── press-mentions/
    ├── README.md                # full registry: 29 entries, status breakdown, outlets
    ├── meta.yaml                # machine-readable index
    └── <slug>/                  # one folder per mention (29 total)
        ├── README.md            # short summary: title, date/outlet, source link, status, excerpt
        ├── meta.yaml            # structured metadata (title, date, outlet, url, status, tags, ...)
        ├── article.ru.md        # original article text (Russian)  — 23 entries
        ├── article.en.md        # LLM translation                  — 23 entries
        ├── article.es.md        # LLM translation                  — 23 entries
        ├── article.de.md        # LLM translation                  — 23 entries
        └── images/              # article images, where present (8 of 23 full-text entries)
            └── image-NN/
                ├── photo.<ext>  # downloaded image
                └── meta.yaml    # image metadata incl. AI-written description
```

**EN:** 23 entries carry full text in 4 languages (the Russian body is the original; EN/ES/DE are LLM translations dated 2026-07-10); the other 6 (metadata-only) carry `README.md` + `meta.yaml` only. Images were downloaded from the source articles and archived with AI-described metadata per image.

Counted now: 34 piece folders, 28 with `article.ru.md`, 23 with EN/ES/DE translations, 8 with images. Added next to the tree above: `knowledge/` (the knowledge corner), and the showcase layer `guide/`, `tools/`, `tests/`, `archive/`.

## Security

<a id="security--безопасность"></a>

### Data Classification

| Level | Access | Marking | Description |
|----------------|-----------------|---------------------|----------------------|
| **PUBLIC** | Open | GREEN | General information |
| **RESEARCH** | Team Only | YELLOW | Research data |
| **RESTRICTED** | Core Team | RED | Sensitive analysis |
| **INTERNAL** | Director Only | BLACK | Director-level review only |

> **Note:** All content in this archive is **PUBLIC** — it reproduces already-published third-party press. No private personal contact information of journalists or sources is stored beyond public bylines.

Removal requests and reports: [SECURITY.md](SECURITY.md).

## ASRP Ecosystem

<a id="asrp-ecosystem--экосистема-asrp"></a>

<div align="center">

### Related Repositories

</div>

| Repository | Direction | Link |
|-------------------------|------------------------|---------------|
| **asrp.press** | Press archive (this repo) | [View](https://github.com/AdvancedScientificResearchProjects/asrp.press) |
| **UAP Reverse Engineering Study** | UAP research hub | [View](https://github.com/AdvancedScientificResearchProjects/UAP_Reverse_Engineering_Study) |
| **Hyperbolic Field Agricultural Study** | Hyperbolic-field plant & seed study | [View](https://github.com/AdvancedScientificResearchProjects/Hyperbolic_Field_Agricultural_Study) |
| **ASRP Portfolio (Public)** | Engineering portfolio | [View](https://github.com/AdvancedScientificResearchProjects/asrp-portfolio-public) |

> **EN:** Additional ASRP repositories (research studies, hubs, second-brain knowledge bases) exist within the organization; several are still private and are not listed here. No private repository is implied to be open.

<div align="center">

### Patent Portfolio

</div>

> **EN / RU:** This press archive is **not** the subject of any patent filing — it is a record of media coverage, not intellectual property. The table below lists the ASRP organization's grounding patents for cross-reference only.

| Patent | Application | Link |
|----------------|---------------------|---------------|
| **Fractal Biomedical System** | KZ 2025/1095.1 | [View](https://github.com/denisbanchenko/Kazpatent_Fractal_Biomedical_System_Patent) |
| **ASRP.art** | KZ 2025/0592.1 + PCT | [View](https://github.com/denisbanchenko/Kazpatent_Axionetic_Sensing_Reactions_Platform_in_Art_Patent) |
| **ASRP.drift** | KZ 413554 | [View](https://github.com/denisbanchenko/Kazpatent_Advanced_Synchro_Resonance_Platform_For_Deep_Resonant_Patent) |
| **GFS** | KZ 2025/1096.1 | [View](https://github.com/denisbanchenko/Kazpatent_Global_Forecasting_System_Patent) |
| **Biophotonic Neurodiagnostic** | KZ 2025/1097.1 | [View](https://github.com/denisbanchenko/Kazpatent_Biophotonic_Neurodiagnostic_System_Patent) |
| **Inspira-X** | KZ 2025/0914.1 | [View](https://github.com/denisbanchenko/Kazpatent_Inspira-X_Respiratory_Analysis_Patent) |
| **Body Food System** | _pending_ | [View](https://github.com/denisbanchenko/Kazpatent_Body_Food_System_Patent) |

> **Patent status note:** applications are provisional/pending unless granted; patent status is not asserted as confirmed.

An application is not a granted patent: the Application column lists application numbers, and the applicants are individuals.

## Contact

<a id="contact--контакты"></a>

<div align="center">

### Corporate Contact

</div>

| Field | Value |
|--------------|------------------|
| **Organization** | ТОО "Перспективные Научно-Исследовательские Разработки" / Advanced Scientific Research Projects LLP |
| **Country** | Republic of Kazakhstan |
| **Website** | [asrp.tech](https://asrp.tech) |
| **Email** | info@asrp.tech |

| Purpose | Contact |
|---------------|------------------|
| **General Inquiries** | info@asrp.tech |
| **Research Collaboration** | info@asrp.tech |
| **Security Issues** | info@asrp.tech |

> ⚠️ **Address:** use the organization's registered address only — not any member's home address.

## How this page is built

This presentation layer only adds files; it changes no piece, record or script. `python3 -I tools/showcase/verify_no_loss.py` proves that every other file is byte-identical to tag `pre-showcase-2026-12` (git blob ids) and that the previous README is archived byte-for-byte in [`archive/`](archive/); every link and every English or Russian half of each old line is present on this page or its Russian twin. Build: `python3 tools/showcase/build_pages.py` (pages, figures, `guide/counts.json`) and `python3 tools/build_knowledge_views.py`. Tests: `python3 -m unittest discover -s tests/showcase`. On a phone each figure shows its portrait twin and a folded text description (`tools/showcase/mobile_pictures.py`); what to check by hand: [guide/qa/PHONE_CHECK.md](guide/qa/PHONE_CHECK.md).

## Navigation index

<a id="quick-navigation--быстрая-навигация"></a>
<a id="navigation-index--навигационный-индекс"></a>

Section table and index of the previous README (its anchors still lead to the matching sections above):

| Section | Description | Status |
|---|---|---|
| [Overview](#overview--обзор) | What this archive is and why it exists | Defined |
| [Press Mentions Registry](#press-mentions-registry--реестр-упоминаний-прессы) | Central index of all 29 entries | Available |
| [Status Breakdown](#status-breakdown--разбивка-по-статусам) | 24 live / 5 not-found honesty | Available |
| [Structure](#structure--структура) | Folder layout of the archive | In sync |
| [Security](#security--безопасность) | Data classification | Defined |
| [ASRP Ecosystem](#asrp-ecosystem--экосистема-asrp) | Related repos + patent portfolio | Defined |
| [Contact](#contact--контакты) | Corporate contact | Available |

[Overview](#overview--обзор) · [Press Mentions Registry](#press-mentions-registry--реестр-упоминаний-прессы) · [Status Breakdown](#status-breakdown--разбивка-по-статусам) · [Structure](#structure--структура) · [Security](#security--безопасность) · [ASRP Ecosystem](#asrp-ecosystem--экосистема-asrp) · [Contact](#contact--контакты)
