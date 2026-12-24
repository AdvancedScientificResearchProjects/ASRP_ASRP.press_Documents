[ASRP press archive](../README.md) › [Knowledge corner](README.md) › **Hub map (snapshot 2026-12-09)** <!-- nav: tools/showcase/build_pages.py -->

# Hub map — press corner / Карта хаба — уголок прессы

What the 28 press pieces about ASRP or its speakers say as a body, what that rests on, and how it meets ASRP research.
This map is a snapshot of 2026-12-09 and reads those 28 documents; the corner now holds 55 document records (current counts:
`manifest.yaml`, `README.md`). Records checked by agents, not by humans.
The registry is `knowledge/claims.yaml` (48 hub claims, writer `agent:opus:run-press-0701`; verifier `agent:sonnet:run-press-0702`, 2026-12-09: 29 claims
`stated` with semantic pass, 19 claims `open` with semantic fail). Only the 29 passing claims are shown below; the 19 failed
claims are not shown in this view (ADR-0007 O4) and stay in `claims.yaml` for audit only. Every number below is computed from
`knowledge/` files on 2026-12-09; none is estimated.
The hub records what the corpus says and what it rests on; it does not judge whether a teaching is true.

## Corpus at a glance / Корпус в цифрах

| | |
|---|---|
| Documents with a record | 28 (6 more press items have no text of record, `manifest.yaml`) |
| By year | 2021: 4 · 2022: 5 · 2023: 12 · 2024: 6 · 2025: 1 |
| By genre | explainer 8 · opinion 7 · interview 6 · news 5 · practice-guide 1 · memoir 1 |
| ASRP byline (`byline_asrp`) | yes 12 · unknown 9 · no 7 |
| Most frequent outlets | tproger.ru 7 · AiF-Samara 4 · mospravda.ru 3 · 1prime.ru 2 · outlet not found, self-hosted copy only 5 (three phrasings in `outlet`) |
| Findings | 483 (core 152) · own-text 284 · study-text 199 · voice: speaker 209, author 162, editor 112 |
| Evidence levels of findings | E0 387 · E1 96 · none higher (3 lowered from E1 by the D6 spot check of 2026-12-19, `runs/run-press-spot-1219.yaml`) |
| Hub claims | 48 (29 pass · 19 open) · E0 31 · E1 17 · 226 press member slots naming 185 distinct press findings from 23 of 28 documents · research links of 10 claims shown only as private-study links (D8) |

Claim kinds: recurring-idea 12 · presentation-over-time 8 · presentation 6 · gap 5 · tension 4 · shared-source 3 ·
chain-stronger-than-study 3 · basis 3 · shared-text 2 · basis-drift 1 · chain-drift 1.

## Themes and claims / Темы и утверждения

### 1. Sleep, light and melatonin / Сон, свет и мелатонин
The densest recurring teaching, carried by pieces under Banchenko's name (2022-12 to 2024-01).
- `c-retina-light-melatonin-chain` — retina (near-IR, near-UV) → serotonin → melatonin; the chain shortens over time.
- `c-red-lamps-for-sleep` — red lamps as the practical advice; 3 documents, no study named (no link to research: the press never states the pineal claim).
- `c-incandescent-lamp-basis-shifts` — the tungsten-lamp statement moves from general knowledge (2022) to "our studies" (2024).
- `c-insomnia-explainer-reused` — one insomnia explainer printed in two documents (5 matched statement pairs).
- `c-sleep-as-health-lever` — sleep as a lever of health, cognition and disease prediction.
- `c-own-team-studies-unnamed` — the team's own studies are cited but cannot be identified.

### 2. Lucid dreaming as teaching / Осознанные сны как учение
- `c-lucid-dreaming-learnable-skill` — diary, reality checks, dream plan, waking after about 4.5 h; "effective methods" with no success rate.
- `c-lucid-dream-definitions-drift` — four registers of definition (consciousness, PFC, levels, polysomnography); no conflict.
- `c-lucid-dream-body-health-claims` — control of body, rejuvenation, learning in dreams, drug-free treatment; unsourced.
- `c-lucid-dream-risk-stances` — harmless vs possibly harmful vs "dangerous beyond a threshold": stances, not a contradiction.
- `c-dreams-carry-hidden-information` — "all dreams are prophetic" (2021) → hidden patterns (2023) → accurate dream books (2024).
- `c-who-leads-the-field` — the West leads dream research, Russia leads biocommunication: different fields.

### 3. Market, cocoa and nutrition / Рынок, какао и питание
- `c-lucid-dream-market-exists` — a goods market (2023) becomes the "Banchenko Market" that moves world markets (2024).
- `c-bfs-copyright-record-shared` — both BFS pieces rest on one US Copyright Office record: a registration, not a patent.
- `c-finland-diet-story-unreferenced` — Finland as diet evidence in two pieces, never referenced.
- `c-cautious-investing-advice` — finance advice is cautious throughout (diversify, no guaranteed profit, avoid crypto in 2022).

### 4. Dream synchronisation and AI — chains to research / Синхронизация снов и ИИ — цепочки к исследованиям
- `c-dream-sync-retold-stronger` — the 2023 column states more than the study concludes; the 2024 interview drops its caveats.
- `c-dream-sync-lucid-result-diverges` — "including lucid dreams" (2023) vs "lucid dreams did not increase" (2024): divergence, not contradiction.
- `c-dream-ai-model-accuracy-claimed` — "statistically significant", "high accuracy", "indispensable" with no figure.
- `c-sync-caveats-only-outside-asrp` — only the piece of unknown authorship says "not peer-reviewed, method unconfirmed".
- `c-banchenko-algorithm-paper-cited-for-different-things` — one ASRP paper cited for professions, an AI ecosystem and pineal calcification.
- `c-asrp-research-retold-by-asrp-voices` — 5 of 5 documents resting on ASRP study records have an ASRP byline or speaker.

### 5. How ASRP and its people are presented / Как представлены ASRP и её люди
- `c-banchenko-titles-vary` — 11 documents, titles from psychokinetic and mystic to investor and head of ASRP.
- `c-asrp-name-expanded-differently` — three expansions of ASRP, one misspelt.
- `c-banchenko-credited-as-author-of-interviews` — the speaker is credited as author of the material in 3 documents.
- `c-ras-joint-experiment-announced-only` — three pieces in 8 days of January 2022 announce a joint RAS study; no later mention.
- `c-nft-role-drifts` — NFT: data container (2022-01) → rights registration (2022-09) → origin of the market paradigm (2024-06).

### 6. Neurointerfaces and psi / Нейроинтерфейсы и пси
- `c-soviet-psi-tradition-as-basis` — rabbit telepathy, a 1981 "discovery" book and 2019 MoD articles, none opened.

### 7. Source base and gaps (corpus-wide) / Источники и пробелы (по корпусу)
- `c-implicit-science-catch-all` — "scientists say": 75 findings in 18 documents rest only on implicit sources.

## Source base / Источниковая база

What the 483 findings rest on (evidence sources other than `self`, grouped by the source's `attribution`):

| Basis of the finding | Findings |
|---|---|
| the document's own words only (`self`) | 284 |
| implicit sources only ("scientists say", unnamed studies) | 75 |
| named sources only (a person, institution or work named, no reference) | 66 |
| explicit sources only (title, link or DOI printed) | 53 |
| mixed attributions | 5 |

Sources (`sources.yaml`, 138 records): attribution named 57 · speaker 28 · implicit 27 · explicit 24 · none 2;
resolution resolved 54 · probable 10 · unresolved 74. Kinds: interview 28 · other 28 · unspecified 19 · article 11 ·
media-article 10 · book 9 · web 7 · tradition 5 · asrp-study 5 · report 5 · own-publication 3 · other kinds 8.

**What the corpus leans on most.** Beyond the speakers' own voice, the most common basis is the unnamed "scientists say"
(75 findings, 18 of 23 documents, 22 of them core). Only three source records are used by more than one document:

| Source | Documents | Note |
|---|---|---|
| `banchenko-algorithm-paper` (ASRP study, `asrp_ref` banchenko-dream-research) | 4 | the corpus's most-used source; cited for different results (`c-banchenko-algorithm-paper-cited-for-different-things`) |
| `asrp-body-food-system-record` (US Copyright Office record) | 2 | the BFS concept; a registration, not a patent |
| `banchenko-market-paper` (ASRP study) | 2 | the "Banchenko Market"; 6 findings |

Likely shared works kept as separate records (not merged; see open questions): Freud (`freud-royal-road-keys-aif`,
`mot-freud-1900`), the Blokhin concept (`tp-blokhin-concept`, `ed-blokhin-concept`), the February 2019 MoD journal article
(`nrev-armeyskiy-vestnik-2019`, `ed-army-collection-2019`), Finnish diet studies (`finland-and-other-country-nutrition-studies`,
`finland-diet-studies`), anapanasati (`anapanasati-yoga-tradition`, `mp-anapanasati`).

**What everything hangs on.** ASRP's own research enters through 5 source records (`banchenko-algorithm-paper`,
`banchenko-market-paper`, `ed-dream-sync-paper`, `tp-kapustin-model`, `tp-osf-study`) carrying 26 findings (17 core) in
5 documents; a sixth record, the synchronisation preprint `pr-preprint` (10 findings in 1 document), is the same study but has
no `asrp_ref`. No ASRP study in the press is cited with a control group or a test statistic; the sample appears only as "a group of seven"
(`press:f-ed-econ-sync-partial`) and the one ratio retold is "2.5 times" (`press:f-sync-dream-dreams-2-5x`).

## Bridges to research / Мосты к исследованиям

Visibility (D8, ADR-0007 D9; `.asrp/knowledge-views.yaml` → `hub_public: true`): every research corner these documents
link to is a **private** study, so each link is shown only as the fact of a link — the study's name and
"(closed ASRP materials)", without the text or id of the research claim; the full relation, strength and notes are kept
in the closed module.

34 links from 24 documents to private studies (one per document and study, in `links_research` in the ADR-0008 A14 form, relation `same_topic`):
`banchenko-dream-research:(closed ASRP materials)` 22 · `axionetic-art:(closed ASRP materials)` 4 · `asrp-drift:(closed ASRP materials)` 4 · `gms:(closed ASRP materials)` 2 · `global-forecasting-system:(closed ASRP materials)` 2.

| Date | Document | Private study |
|---|---|---|
| 2021-08-10 | `d-aif-samara-neural-revolution-banchenko-space-p` | `axionetic-art:(closed ASRP materials)` |
| 2021-11-17 | `d-keys-to-the-subconscious-mind-lucid-dreams-and` | `asrp-drift:(closed ASRP materials)` |
| 2021-11-17 | `d-keys-to-the-subconscious-mind-lucid-dreams-and` | `banchenko-dream-research:(closed ASRP materials)` |
| 2022-01-25 | `d-digital-report-what-motivates-the-rich-fund-lu` | `axionetic-art:(closed ASRP materials)` |
| 2022-01-25 | `d-digital-report-what-motivates-the-rich-fund-lu` | `banchenko-dream-research:(closed ASRP materials)` |
| 2022-12-21 | `d-mospravda-sleep-winter-night-insomnia` | `banchenko-dream-research:(closed ASRP materials)` |
| 2023-02-28 | `d-al-arq-leys-hkma-madha-tf-al-lm-tstae-al-nwm` | `banchenko-dream-research:(closed ASRP materials)` |
| 2023-03-24 | `d-research-on-methods-of-inducing-lucid-dreaming` | `banchenko-dream-research:(closed ASRP materials)` |
| 2023-04-27 | `d-severpost-expert-on-what-helps-to-sleep-in-pol` | `banchenko-dream-research:(closed ASRP materials)` |
| 2023-06-16 | `d-how-does-artificial-intelligence-help-in-study` | `banchenko-dream-research:(closed ASRP materials)` |
| 2023-06-16 | `d-how-does-artificial-intelligence-help-in-study` | `gms:(closed ASRP materials)` |
| 2023-07-25 | `d-frequent-interior-design-mistakes` | `banchenko-dream-research:(closed ASRP materials)` |
| 2023-09-02 | `d-al-hulm-wal-ramz-kayf-talhim-al-ahlam-al-hayat` | `banchenko-dream-research:(closed ASRP materials)` |
| 2023-09-03 | `d-4-future-technologies-that-will-change-the-wor` | `banchenko-dream-research:(closed ASRP materials)` |
| 2023-09-05 | `d-tproger-from-pet-project-to-research` | `banchenko-dream-research:(closed ASRP materials)` |
| 2024-01-10 | `d-postnews-sleep-quality-and-health` | `banchenko-dream-research:(closed ASRP materials)` |
| 2024-01-18 | `d-not-found-shared-dreaming-brainwave-sync` | `axionetic-art:(closed ASRP materials)` |
| 2024-01-18 | `d-not-found-shared-dreaming-brainwave-sync` | `banchenko-dream-research:(closed ASRP materials)` |
| 2024-03-25 | `d-tproger-pet-projects-that-will-shoot` | `asrp-drift:(closed ASRP materials)` |
| 2024-03-25 | `d-tproger-pet-projects-that-will-shoot` | `banchenko-dream-research:(closed ASRP materials)` |
| 2024-06-10 | `d-aif-samara-economy-of-dreams` | `asrp-drift:(closed ASRP materials)` |
| 2024-06-10 | `d-aif-samara-economy-of-dreams` | `banchenko-dream-research:(closed ASRP materials)` |
| 2024-06-10 | `d-aif-samara-economy-of-dreams` | `global-forecasting-system:(closed ASRP materials)` |
| 2024-10-22 | `d-psychokinetic-banchenko-quitting-sugar-improve` | `banchenko-dream-research:(closed ASRP materials)` |
| 2024-12-05 | `d-tproger-neurointerfaces-in-hr` | `axionetic-art:(closed ASRP materials)` |
| 2024-12-05 | `d-tproger-neurointerfaces-in-hr` | `global-forecasting-system:(closed ASRP materials)` |
| 2024-12-05 | `d-tproger-neurointerfaces-in-hr` | `gms:(closed ASRP materials)` |
| 2024-12-09 | `d-tproger-vr-and-lucid-dreams-olympic-training` | `banchenko-dream-research:(closed ASRP materials)` |
| 2025-03-06 | `d-lucid-dreaming-induction-methods-effectiveness` | `banchenko-dream-research:(closed ASRP materials)` |
| 2025-06-20 | `d-ria-moon-phases-and-human-influence` | `banchenko-dream-research:(closed ASRP materials)` |
| 2025-09-17 | `d-my-first-ai-blockchain-hackathon-global-foreca` | `asrp-drift:(closed ASRP materials)` |
| 2025-09-17 | `d-my-first-ai-blockchain-hackathon-global-foreca` | `banchenko-dream-research:(closed ASRP materials)` |
| 2025-10-29 | `d-how-ai-helps-study-lucid-dreams` | `banchenko-dream-research:(closed ASRP materials)` |
| 2026-09-10 | `d-how-to-arrange-a-veranda-or-terrace-in-a-priva` | `banchenko-dream-research:(closed ASRP materials)` |

**Chains source → ASRP research → article.** Where an article retells an ASRP study, the press side is in the claims
`c-dream-sync-retold-stronger`, `c-dream-sync-lucid-result-diverges`, `c-dream-ai-model-accuracy-claimed`,
`c-banchenko-algorithm-paper-cited-for-different-things`, `c-lucid-dream-market-exists` and `c-nft-role-drifts`; the
research side is `banchenko-dream-research:(closed ASRP materials)` or `gms:(closed ASRP materials)`. Retellings enter every claim as
`explains` (checker K22), never as support.

## Tensions / Напряжения

Differences of stance, recorded as tension, not contradiction (this run found no two quoted statements in the corpus that
cannot both hold):
- Safety of lucid-dream practice (`c-lucid-dream-risk-stances`).
- Who leads the field — dream research vs biocommunication (`c-who-leads-the-field`).
- Lucid dreams in the synchronisation study — emphasis differs between 2023 and 2024 (`c-dream-sync-lucid-result-diverges`).

## Gaps / Пробелы

Ideas asserted often with no source at all, or with a source that cannot be identified:
- Health powers of lucid dreams (`c-lucid-dream-body-health-claims`) — 3 documents, no source.
- The team's own studies (`c-own-team-studies-unnamed`) — cited, not identifiable.
- Finland diet evidence (`c-finland-diet-story-unreferenced`).
- The RAS joint study (`c-ras-joint-experiment-announced-only`) — announced, no outcome in the corpus.
- Corpus-wide: "scientists say" (`c-implicit-science-catch-all`).

<!-- run-press-1001:start -->
## Source reading, batches src-27..30 / Чтение источников, партии src-27..30

On 2026-12-11 the press sources of these batches were opened for the first time (37 sources; before that they were appraised from metadata only). Reached: full text 5, abstract only 1, metadata only 4, not found 27. 104 attributions were checked; the verifier passed 98 and failed 6 (kept open, run `run-press-1001`).

| Verdict (passed) | Count |
|---|---|
| supported | 8 |
| partly | 8 |
| not-in-text-read | 0 |
| contradicted | 0 |
| not-checkable | 82 |

Contradicted: none. Partly (8), most material first:
- WHO figures: 56.9 million and 54% are for the top 10 causes, the article says seven; year (2016) omitted. (`f-cc-geneticfood-who-death-figures`)
- cold study: '2.9 times' is an odds ratio (CI 1.18-7.30) from an observational design, given as a risk without the authors' no-causation caveat. (`f-cc-pn-sleep-cold-study-2`)
- cold study: sleep was self-reported in a diary, not observed. (`f-cc-pn-sleep-cold-study`)
- sync preprint: 'synchronisation is real' drops the authors' own caveat (recall training not ruled out; 8 people, no control). (`f-cc-sync-dream-sync-real-says-authors`)
- MoD magazine 2019: magazine name and 26 February date not confirmed; the electromagnetic/subconscious mechanism not in the reports. (`f-cc-nrev-metacontact-article-2019`)
- Hayflick limit: backs a cell-division limit in culture only; telomeres, muscle contractions and 'immortality impossible' are the article's. (`f-cc-geneticfood-limits-hayflick`)
- nutrigenetics: the linked page says 'early stage', nothing on 'fierce disputes'. (`f-cc-geneticfood-nutrigenetics-disputed`)
- 'Stanford': probable source is an opinion essay on mutation load (identification unconfirmed), retold as a university finding. (`f-cc-iqdrop-banchenko-stanford-selection`)

Most claims (82) could not be checked: the article names no work ("scientists say"), or the work could not be found. Supported claims come from two sources only: the ASRP synchronisation preprint (an uncontrolled 8-person pilot, so 'supported' means the piece retells it correctly, not that the result holds) and the WHO fact sheet. No record status was raised by this reading (a retold source stays `stated`). The two interviews the verifier found on asrp.media (`tnh-interview`, `tvl-interview`) still need a reading.

Кратко: 37 источников открыты впервые; из 98 принятых проверок — подтверждено 8, частично 8, противоречит 0, проверить нельзя 82; 6 проверок не прошли верификацию и остаются открытыми. Самые существенные расхождения: цифры ВОЗ (десять причин, а не семь), исследование простуды (отношение шансов подано как риск, сон не наблюдали), препринт о синхронизации (опущена оговорка авторов). Статусы записей не повышались.
<!-- run-press-1001:end -->

## Presentation over time / Подача во времени

- **2021-08 to 2022-09** (8 documents): Banchenko appears as psychokinetic, mystic, robotics executive, inventor; ASRP's name is
  in the article text of 2 of the 9 documents of 2021-2022. Teaching on lucid dreams, psi and neurointerfaces; the RAS joint
  study and an NFT token announced in January 2022.
- **2022-12 to 2023-05**: sleep and light teaching under Banchenko's authorship (red lamps, daylight, melatonin).
- **2023-06 to 2023-10**: ASRP's own voice — four CTO-bylined tproger pieces (AI dream model, sync study, Banchenko Algorithm);
  agency pieces introduce Banchenko as head of ASRP; the lucid-dream market and BFS investor story appear.
- **2024-01 to 2024-06**: sync study retold with (news item) and without (interview) caveats; the market becomes the
  "Banchenko Market"; cocoa moves from hypothesis to confirmation; BFS is reframed for lucid-dream induction.
- The browser checks in `run/mentions/` (context only, not quoted) found 17 publications not yet in the archive, several dated
  2024-2025; the dated picture above covers only the 23 documents with records.

## Not expressible / Невыразимо в формате реестра

The `claims.schema.json` registry entry allows only `id, claim_en/ru, members, notes_en/ru, verification, as_of, origin,
same_as` (no additional properties). The brief also asked for these per-claim fields, which have no slot:
- `kind`, `strength`, `counter`, `record_status`, `evidence_level` — written as a fixed-order line in `notes_en/ru`
  ("kind · documents · strength · basis · counter · record_status · evidence_level").
- `documents` — derivable from the member findings (each finding file is one document); the count is in the notes.
- `links_research` with relation and note — research corners linked here are private studies, so under D8 a claim names
  them only in its notes as `<study>:(closed ASRP materials)`; the member slots themselves are kept in the closed module.
- `carried_by` vs `counter` — both are members; counter-members use `undermines` or `qualifies`.
- A run record for this hub run is not added to `runs/` (it would change the manifest's run count); provenance is the `origin`.
The standard was not extended.

## Not lifted / Не поднято

Claims were built only on findings with `record_status` proven or stated. Recurring ideas that rest only on `open`
findings were left out: the ultraviolet inconsistency (2 documents), "anyone can learn within two years", the 5D dream,
Dorokhov's "no harm" (carried only via the inconsistency record), the herb and diet lists of the 2023 market digest.

## Open questions / Открытые вопросы

- `sources.yaml`: `pr-preprint` has no `asrp_ref`; `banchenko-lucid-dream-market-review` is probably ASRP's market paper (same
  journal issue, same lists): not yet identified, so no `asrp_ref` is set. Whether to merge the five likely-shared pairs above is open.
- Same insomnia text recorded as own-text/proven in one document and study-text/stated in the other (`c-insomnia-explainer-reused`).
- Archive dates differ from live pages for 3 tproger and 2 1prime items and the postnews title/date (browser check); the
  dated claims use archive dates.
- Two OSF records for the sync study (`tp-osf-study`, `pr-preprint`); the 2023 column reports results before the January 2024
  preprint; the record dates are unchecked and need checking before any outside use.
- Health statements (pharmacy melatonin and cancer; lucid-dream health powers) and any `external: ok` use are not cleared for outside use; each needs a separate review first.
