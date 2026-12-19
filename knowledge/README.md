[ASRP press archive](../README.md) › **Knowledge corner (records)** · readable views: [Knowledge views](../guide/knowledge/README.md) · [Виды знаний](../guide/knowledge/README.ru.md) <!-- nav: tools/showcase/build_pages.py -->

# Knowledge corner — press

**Records checked by agents, not by humans (ADR-0007 D10). The D6 spot check by an independent strong model was run on 2026-12-19: 25 core findings, 3 corrected (`runs/run-press-spot-1219.yaml`). / Записи проверены агентами, не людьми (ADR-0007 D10). Выборочная проверка сильной моделью по D6 проведена 2026-12-19: 25 выводов ядра, 3 исправлены (`runs/run-press-spot-1219.yaml`).**

Machine-readable knowledge of this repository under the ASRP knowledge standard 1.2 (content hub; `rules/knowledge-standard.md` §13 in asrp.memory). It covers press pieces about ASRP or quoting its people (outside outlets), under `press-mentions/`. The texts stay the canon; this folder records what each text says, what it rests on and how it links to other texts and to ASRP research.

## Contents

| | |
|---|---|
| Document records (`documents/`) | 55 |
| Findings (`findings/`) | 875 — core 161, raw 714 |
| Record status | proven 411 · stated 287 · open 177 |
| Basis | own-text 549 · study-text 326 |
| Sources (`sources.yaml`) | 188 (from 194 before merging duplicates) — resolved 84 · probable 31 · unresolved 73 |
| Runs (`runs/`) | extract 11 · semantic 10 · sources 1 · spot-check 1 |

`manifest.yaml` holds the counts, the map of merged source ids (`source_aliases`) and documents not extracted.
Check: `python3 tools/check_knowledge.py <this repo>` from asrp.memory (0 errors at assembly).

## How it was made

1. **Writers** (agents, one batch per group of documents) read each text and recorded findings with verbatim quotes and line locators, the sources each finding rests on, and one document record (thesis, source base, links).
2. **Independent verifiers** (another agent run, never the writer) checked every finding against its quote with a default-reject rule: a finding passes only if the quote says it, as stated. Failed findings became `open` and `raw`; the strongest passed findings of a document were promoted to `core`.
3. **Identification** runs matched cited works to public records (DOI, PMID, catalogues); unresolved sources carry no guessed identifier.
4. **Assembly** (deterministic script): merged parts, merged duplicate sources, applied mechanical fixes (closed lists, evidence-level caps, `proven`→`stated` for retellings), wrote runs and the manifest, then a privacy sweep.

## What `proven` means here

Two axes. `record_status` says whether the **record** is right; `evidence_level` (E0–E4) says how strong the **claim** is. For `basis: own-text` (the document speaking in its own voice) `proven` means only: the document really says this, as confirmed by a verifier who is not the writer. It does not mean the claim is true: such findings stay at E0–E1, and teachings, opinions and hypotheses stay at E0. A retelling (`study-text`) is never `proven`.

## Known limits

- Sources used by core findings are mostly not appraised (checker warning K15): a content hub retells; appraisal of the named works belongs to the research corners.
- Visibility (D8): `.asrp/knowledge-views.yaml` → `hub_public: true`. All research corners these texts link to are private studies, so links to them appear only as `<study>:(private finding)` in `links_other_hubs` and in claim notes, without claim text or ids; `links_research` is empty.
- `stated` means the record is checked but the claim rests on a retelling; `open` means the verifier rejected the record — it stays raw, is kept for audit and no document rests on it. Records and hub claims that failed verification are not shown in `hub.md` (ADR-0007 O4); they stay in the YAML files for audit only.
- Personal data, funding, valuation and legal-entity content were removed in a privacy sweep (ids only in the assembly log, outside this repository). Patent records are applications, never granted patents.
- Six press items have no text of record and are listed in `manifest.yaml` `not_extracted`.
- Three `links_internal` point to a press item that has no document record yet (checker warning K18).
