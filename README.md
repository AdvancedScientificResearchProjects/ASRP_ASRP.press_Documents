# ASRP press archive

<a id="asrp-press-archive"></a><a id="архив-прессы-asrp"></a>

English · [Русский](README.ru.md)

> **Passport:** `ASRP_ASRP.press_Documents` · status `active` · classification `PUBLIC` · machine-readable: [`metadata.yaml`](./metadata.yaml)

**Archive of press coverage of ASRP (Advanced Scientific Research Projects) and of publications by ASRP authors, kept for the record.**

> **Third-party material, kept for the record.** Pieces by other outlets are kept as the outlet wrote them: where a piece states a fact about ASRP wrongly, its text is not corrected. Rights in each third-party piece stay with its outlet and author.

<div align="center">

[![ASRP](https://img.shields.io/badge/ASRP-Research-blue)](https://github.com/AdvancedScientificResearchProjects)
![Language](https://img.shields.io/badge/Language-EN%2F%2FRU-brightgreen)
![Mode](https://img.shields.io/badge/Mode-Hub-informational)
![Status](https://img.shields.io/badge/Status-Active-success)

</div>

---

**Navigate:** [What it is](#what-it-is) · [Find a piece](#find-a-piece) · [Status](#status) · [Check a claim](#check-a-claim) · [Structure](#structure) · [Security](#security) · [ASRP ecosystem](#asrp-ecosystem) · [Licence](#licence) · [Contact](#contact) · [How this page is built](#how-this-page-is-built) · [Navigation index](#navigation-index)

**Guide:** [Catalog of all 61 entries](guide/CATALOG.md) · [Figures](guide/FIGURES.md) · [Knowledge views](guide/knowledge/README.md) · [Previous README (archive)](archive/README_pre-showcase_7bfc845.md)

## What it is

<a id="overview--обзор"></a><a id="english"></a><a id="русский"></a>

As of 2026-12-14 (the latest link check recorded in the entries) the archive holds **61** entries dated 2021-08-10 to 2026-09-10 (2 give only the year, 1 has no date): press pieces that name ASRP, its people or its research (lucid dreaming, sleep science, neurotechnology), from 29 outlets; for 5 pieces the original outlet was not found. 25 entries are ASRP's own columns, interviews and posts (`attribution: asrp-publication`). The archive holds other people's words, not ASRP results. Every number on this page is computed from the files by `tools/showcase/build_pages.py`.

**Why it exists.** Press links rot: outlets restructure, articles are taken down, sites disappear. Each entry keeps the piece's metadata, a link to the original and, where the archive has it, the text, whether or not the original still loads. The Russian texts of the first entries come from the database of ASRP's own site asrp.media (2026-07-09); the original links were checked by a web search on 2026-07-10 and by later passes, dated in each entry's `meta.yaml`. The English, Spanish and German texts are machine translations. The archive is plain Markdown and YAML, for people and for AI agents. It is not an experimental study: it has no protocols and no results.

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/clippings-wall-mobile.en.svg"><img src="guide/figures/clippings-wall.en.svg" alt="Every piece on its date and outlet"></picture>

<details><summary>Figure description</summary>

As of 2026-12-14: 61 entries, 2021-08-10 to 2026-09-10. One mark is one piece; one row is one outlet. Each mark sits on the piece's date; its shape gives the link status. Pieces per outlet: habr.com 7, samara.aif.ru 7, tproger.ru 7, mospravda.ru 3, 1prime.ru 2, asrp.media 2, astanahub.com 2, digital-report.ru 2, medzdrav.info 2, panor.ru 2, youtube.com 2, argumenti.ru 1, braintools.ru 1, decornews.ru 1, dzen.ru 1, en.wikipedia.org 1, forbes.ru 1, get-investor.ru 1, hoff.ru 1, iz.ru 1, kp.ru 1, linkedin.com 1, oatext.com 1, osnmedia.ru 1, postnews.ru 1, qje.su 1, ria.ru 1, rzd-partner.ru 1, severpost.ru 1, outlet not confirmed 5. Pieces per year: 2021 7, 2022 7, 2023 15, 2024 12, 2025 15, 2026 4, no date 1. Link to the original: live: page opened at check (51); original not found (5); not checked yet (5).

</details>

## Find a piece

<a id="press-mentions-registry--реестр-упоминаний-прессы"></a>

- [guide/CATALOG.md](guide/CATALOG.md): all 61 entries by date, with outlet, link status and what the archive keeps; built from each entry's `meta.yaml`.
- [`press-mentions/README.md`](press-mentions/README.md): the registry, kept by hand; 61 entries are listed in its machine-readable twin [`press-mentions/meta.yaml`](press-mentions/meta.yaml). The checked status of each piece is in the piece's own `meta.yaml`.
- [`press-mentions/`](press-mentions/): one folder per entry. [`press-mentions/index.json`](press-mentions/index.json): machine index written by `scripts/build-index.mjs`; [`metadata.yaml`](metadata.yaml): the repository passport.
- [`data/press.jsonld`](data/press.jsonld): schema.org JSON-LD (Dataset and ItemList of all 61 entries), written by `tools/build_jsonld.py`.

## Status

<a id="status-breakdown--разбивка-по-статусам"></a>

| What · computed from | Value |
|---|---:|
| Pieces (folders in `press-mentions/` with a `meta.yaml`)<br><sub>`press-mentions/*/meta.yaml`</sub> | 61 |
| Original link: page opened at check / not found / not checked yet<br><sub>`status:` in each piece's `meta.yaml`</sub> | 51 / 5 / 5 |
| Of the opened pages, same piece: confirmed / probable / not verified<br><sub>`source_confidence:` of the `live` pieces</sub> | 41 / 2 / 8 |
| Dates that differ from the live page<br><sub>publication date in `status_note:` vs `date:`: `al-borsa-what-is-types-of-trading-platforms-and-how-to-make-money-from-them`, `al-mustathmir-ma-hi-tabi-at-al-nashat-wa-kayfiat-istithmar-ra-s-al-mal-li-tahqiq-al-rubh`, `study-of-clear-dreams-in-russia`</sub> | 3 |
| Russian text kept (`article.ru.md`)<br><sub>files present in each piece folder</sub> | 28 |
| Metadata and link only<br><sub>pieces without `article.ru.md`</sub> | 33 |
| Machine translations EN, ES, DE (`article.en/es/de.md`)<br><sub>files present</sub> | 23 |
| Pieces with images<br><sub>`images/image-*` folders</sub> | 8 (24 images) |
| Dates<br><sub>`date:`; year only: 2, no date: 1</sub> | 2021-08-10 – 2026-09-10 |
| Pieces published by ASRP itself<br><sub>`attribution: asrp-publication`</sub> | 25 |
| Listed in the registry `press-mentions/meta.yaml`<br><sub>`entities` of the registry</sub> | 61 |

Every piece is listed in the registry.

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/what-is-kept-mobile.en.svg"><img src="guide/figures/what-is-kept.en.svg" alt="What the archive keeps of each piece"></picture>

<details><summary>Figure description</summary>

As of 2026-12-14: each bar is all 61 entries. Numbers are pieces unless marked. Link to the original: 51 live, 5 not found, 5 not checked yet. Text in the archive: 28 Russian text kept, 33 metadata and link only. Machine translations to EN, ES, DE: 23 translated, 5 Russian only, 33 no text. Images from the original page: 8 with images, 53 without, 24 images in all. Record in the knowledge corner: 55 record, 6 no text to read.

</details>

## Check a claim

The knowledge corner (`knowledge/`) reads the pieces as a body: what each one states, what the statement rests on, and which statements about the whole corpus hold. A finding records what a piece says; it is not an ASRP result and not a verified fact.

| What · computed from | Value |
|---|---:|
| Pieces with a document record<br><sub>`knowledge/documents/*.yaml`</sub> | 55 |
| Findings: what a piece says, one statement each<br><sub>`knowledge/findings/*.yaml`</sub> | 875 |
| Record status proven / stated / open<br><sub>`record_status`; `proven` means a second agent confirmed the piece says it, not that it is true</sub> | 411 / 287 / 177 |
| Evidence level E0 / E1 / E2–E4<br><sub>`evidence_level`</sub> | 684 / 191 / 0 |
| Sources the pieces cite<br><sub>`knowledge/sources.yaml`</sub> | 188 (84 resolved, 31 probable, 73 unresolved) |
| Hub claims about the whole corpus<br><sub>`knowledge/claims.yaml`, `verification.semantic`</sub> | 48 (29 hold as worded, 19 open) |

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/what-it-rests-on-mobile.en.svg"><img src="guide/figures/what-it-rests-on.en.svg" alt="What the press statements rest on"></picture>

<details><summary>Figure description</summary>

875 findings recorded from 55 pieces in the knowledge corner (knowledge/findings/). What each finding rests on: the piece's own words only 549; unnamed sources: “scientists say” 116; a named person, body or work, no reference 116; a printed reference: title, link or DOI 85; a mix of the above 9. Strength of evidence of the same findings: E0 only claimed: 684, E1 a document, no data shown: 191, E2, E3, E4: 0. Hub claims: statements about the whole corpus (knowledge/claims.yaml): 29 hold as worded, 19 open: the verifier found only a narrower wording.

</details>

Views per piece and per claim: [guide/knowledge/README.md](guide/knowledge/README.md) (built by `tools/build_knowledge_views.py`). Records: [`knowledge/README.md`](knowledge/README.md), [`knowledge/hub.md`](knowledge/hub.md), [`knowledge/claims.yaml`](knowledge/claims.yaml).

## Structure

<a id="structure--структура"></a>

```
ASRP_ASRP.press_Documents/
├── README.md, README.ru.md      # this page and its Russian twin (generated)
├── metadata.yaml                # repository passport (generated)
├── data/press.jsonld            # schema.org JSON-LD (generated)
├── press-mentions/
│   ├── README.md, meta.yaml     # the registry, kept by hand
│   ├── index.json               # machine index (scripts/build-index.mjs)
│   └── <slug>/                  # one folder per entry: 61
│       ├── README.md, meta.yaml # summary and structured metadata
│       ├── article.ru.md        # Russian text: 28 entries
│       ├── article.en|es|de.md  # machine translations: 23 entries
│       └── images/image-NN/     # photo + meta.yaml (AI-written description): 24 images, 8 entries
├── knowledge/                   # knowledge corner: what the pieces claim and what it rests on
├── guide/                       # catalog, figures, knowledge views (generated)
├── tools/, tests/               # generators and checks
└── archive/                     # previous README and passport (private links redacted)
```

Images were downloaded from the source articles; each has a `meta.yaml` with an AI-written description.

## Security

<a id="security--безопасность"></a><a id="data-classification--классификация-данных"></a>

### Data Classification

| Level | Access | Marking | Description |
|----------------|-----------------|---------------------|----------------------|
| **PUBLIC** | Open | GREEN | General information |
| **RESEARCH** | Team Only | YELLOW | Research data |
| **RESTRICTED** | Core Team | RED | Sensitive analysis |
| **INTERNAL** | Director Only | BLACK | Director-level review only |

> **Note:** All content in this archive is **PUBLIC**: it reproduces press that was already published, and pieces ASRP published itself. No private personal contact information of journalists or sources is stored beyond public bylines.

Removal requests and reports: [SECURITY.md](SECURITY.md).

## ASRP ecosystem

<a id="asrp-ecosystem--экосистема-asrp"></a><a id="related-repositories--связанные-репозитории"></a>

### Related Repositories

- [ASRP_ASRP.press_Documents](https://github.com/AdvancedScientificResearchProjects/ASRP_ASRP.press_Documents): Press archive (this repository)
- [ASRP_UAP_Reverse_Engineering_Study](https://github.com/AdvancedScientificResearchProjects/ASRP_UAP_Reverse_Engineering_Study): UAP research hub
- [ASRP_Hyperbolic_Field_Agricultural_Study](https://github.com/AdvancedScientificResearchProjects/ASRP_Hyperbolic_Field_Agricultural_Study): Hyperbolic-field plant and seed study

Related: [ASRP Research Hub](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub), the registry of ASRP studies. Its JSON-LD and [`data/press.jsonld`](data/press.jsonld) name ASRP by the same ROR id, so the two graphs join.

Other ASRP repositories (research studies, hubs, knowledge bases) exist within the organization; those that are private are not listed here. No private repository is implied to be open.

### Patent applications

<a id="patent-portfolio--патентный-портфель"></a>

This press archive is not the subject of any patent application: it is a record of media coverage. The table lists patent applications related to ASRP research, for cross-reference only. The applicants are individuals (the inventors); no assignment to an ASRP company is documented.

| Subject | Application · repository of the applicant |
|---|---|
| **Fractal Biomedical System** | KZ 2025/1095.1<br>[View](https://github.com/denisbanchenko/Kazpatent_Fractal_Biomedical_System_Patent) |
| **ASRP.art** | KZ 2025/0592.1<br>[View](https://github.com/denisbanchenko/Kazpatent_Axionetic_Sensing_Reactions_Platform_in_Art_Patent) |
| **ASRP.drift** | KZ 2026/0347.1 (413554 was its incoming number)<br>[View](https://github.com/denisbanchenko/Kazpatent_Advanced_Synchro_Resonance_Platform_For_Deep_Resonant_Patent) |
| **GFS** | KZ 2025/1096.1<br>[View](https://github.com/denisbanchenko/Kazpatent_Global_Forecasting_System_Patent) |
| **Biophotonic Neurodiagnostic** | KZ 2025/1097.1<br>[View](https://github.com/denisbanchenko/Kazpatent_Biophotonic_Neurodiagnostic_System_Patent) |
| **Inspira-X** | KZ 2025/0914.1<br>[View](https://github.com/denisbanchenko/Kazpatent_Inspira-X_Respiratory_Analysis_Patent) |
| **Body Food System** | no patent application documented; US Copyright registration TXu002116250, a copyright record, not a patent |

Status (Kazpatent cabinet snapshot of 2026-07-14): applications at examination stages; no grant is documented. The international application PCT/KZ2026/000010 (ASRP.art) has been deemed withdrawn since 2026-05-12. The reply deadline on the ASRP.drift application passed on 2026-08-18; its current status is not confirmed.

## Licence

ASRP's own texts, metadata, indexes and README files are licensed under [CC BY 4.0](LICENSE); the code (`scripts/`, `tools/`, `tests/`) under [MIT](LICENSE-code). Third-party press material is not licensed by ASRP: rights stay with each author and outlet. [NOTICE.md](NOTICE.md) lists the 36 third-party entries and the 25 ASRP publications. Each entry page and each article file opens with its label, “Third-party material, kept for the record” or “ASRP publication”, with outlet, author where recorded, date, original link and archived copy where recorded; every machine translation is labelled as such. Copyright (c) 2021-2026 Advanced Scientific Research Projects LLC. Rights holders: write to info@asrp.tech (see NOTICE.md).

## Contact

<a id="contact--контакты"></a><a id="corporate-contact--корпоративные-контакты"></a>

### Corporate contact

| Field | Value |
|---|---|
| **Organization** | Advanced Scientific Research Projects LLC (Florida, USA) |
| **Address for patent correspondence** | ТОО «Перспективные научно-исследовательские разработки» (a limited liability partnership in the Republic of Kazakhstan) |
| **Website** | [asrp.tech](https://asrp.tech) |
| **Email** | info@asrp.tech |

| Purpose | Contact |
|---------------|------------------|
| **General Inquiries** | info@asrp.tech |
| **Research Collaboration** | info@asrp.tech |
| **Security Issues** | info@asrp.tech |

> ⚠️ **Address:** use the organization's registered address only — not any member's home address.

**Last updated:** 2026-12-14

## How this page is built

This page, its Russian twin, `metadata.yaml`, `guide/` and the figures are generated by `tools/showcase/build_pages.py` from the repository files; do not edit them by hand. `python3 -I tools/showcase/verify_no_loss.py` checks this layer against its base commit `7bfc845` (main before the layer): every other file outside the content folders `press-mentions/` and `knowledge/` is byte-identical; the previous README and passport are archived byte for byte in [`archive/`](archive/), except that links to private repositories are plain text (listed in `tools/showcase/redactions.json`); every link, every anchor and every English or Russian half of each old line is present on this page or its Russian twin, or is waived with a reason in `tools/showcase/waivers.json`. New entries in the content folders do not trip the check. Build: `python3 tools/showcase/build_pages.py` and `python3 tools/build_knowledge_views.py`. Tests: `python3 -m unittest discover -s tests/showcase`. On a phone each figure shows its portrait twin and a folded text description (`tools/showcase/mobile_pictures.py`); what to check by hand: [guide/qa/PHONE_CHECK.md](guide/qa/PHONE_CHECK.md).

## Navigation index

<a id="quick-navigation--быстрая-навигация"></a><a id="navigation-index--навигационный-индекс"></a>

[What it is](#overview--обзор) · [Find a piece](#press-mentions-registry--реестр-упоминаний-прессы) · [Status](#status-breakdown--разбивка-по-статусам) · [Structure](#structure--структура) · [Security](#security--безопасность) · [ASRP ecosystem](#asrp-ecosystem--экосистема-asrp) · [Contact](#contact--контакты)
