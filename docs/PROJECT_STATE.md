# Project state

One screen. **Refresh this file at the end of every work package.** A stale
state file is worse than a thin one: the M0 cold-resume trial showed a fresh
session reasoning correctly from out-of-date facts and repeating them.

| | |
| --- | --- |
| **Current milestones** | **M1 --- data grounding and metadata audit: open.** Criterion 1 will be evaluated on **provisional statuses, explicitly declared** (D-014). **M4:** M4-WP0 PASS (D-016); M4-WP1 PASS WITH ACTIONS (D-017), merged `0053968`; **M4-WP1b PASS WITH ACTIONS** and **M4-WP2 retrieval PASS (sample 4)** (D-019), both merged at `e7da7cc`; **M4-WP2 reading complete** and merged into `main` at `ccd2d24` (pending GUIDANCE review at `2206c00`). **M5-WP2 positive-case run: 0 eligible pairs of 78.** **M4-WP3 --- PASS WITH ACTIONS (D-025)** on reviewed head `6b2b5a6` (pushed `origin/work/m4-wp3`, not merged); closeout done. **M4-WP4 + M5-WP4 (Track A) --- PASS WITH ACTIONS (D-027)**, reviewed `c0be540`: read twice and adjudicated; **0 eligible pairs of 354**, a bounded zero for these 20 papers only. **Track B Stage 2 run 1 --- PASS as diagnostic (D-027)**, reviewed `2331e19`; **run 2 (family level) --- PASS WITH ACTIONS, diagnostic only (D-028)**, reviewed `ea2f2ea`; merge authorized; **Track B paused** until mentor feedback. **M5:** **M5-WP1 closed --- PASS WITH ACTIONS, machinery validation only (D-018)**, merged `55decb3` |
| **Active task** | **P7a --- KG paper curation on `work/kg-paper-curation`** (2026-12-13; D-081, D-082): `scripts/litcollect/curate_kg_papers.py` v1.0, lexicon `data/metadata/kg_curation/topic_lexicon_v1.yaml`, tests, `docs/KG_PAPER_CURATION.md`; **Polaris run pending** (pool, quality, shortlist, judge, rank), then Kaiyuan selects at most 50 papers. **Own benchmark-generation pipeline paused (D-081)**; P2 -- P5 stay unmerged on `work/meeting-2026-10-22` pending GUIDANCE review. **Previous:** **P5d --- infra synthesis runs 1 -- 2 + polish ingested, D-079 display rule, COORDINATOR display edits, Alvi sample sheet (D-079, D-080) --- done on `work/meeting-2026-10-22`** (2026-11-25; **pushed**; **no model call**; build `2b2334f`, evidence run records at that clean tree, outputs byte-identical; tests 1,794 passed, 2 skipped; scanner 0): tarball `1ab28929…3f7` verified; **6 infra sample items in `human_review`** (BI-P5-0001, 0002, 0004, 0006, 0007, 0008), BI-P5-0003 and 0005 `rejected_pre_review` (`redraws: 2`); display: 0002 polished, the other five original (D-079); edits (after the P5d hotfix, closing clause as generated; rewording deferred to prompt v5.5, D-079): leakage v2.3 and post-checks v3.5 on all six display texts 0 failures. Sheet `ALVI_SAMPLE_ITEMS_2026-11-25.{xlsx,md}`. **Next: Alvi's review of the six impact samples. After both reviews (mentor sample 2026-11-19, Alvi sample 2026-11-25): GUIDANCE packet P2 -- P5 + merge, and the P6 scale-up plan.** P5d hotfix: closing clause as generated, wording deferred to prompt v5.5 (D-079); readings in report sections 72 -- 73. Previous: litsynth v5.4 (`ca6f56f`, records `bf69970`) |
| **Latest accepted commit** | **`e7da7cc`** --- the merge of M4-WP1b (reviewed `25a86e5`) and M4-WP2 retrieval (reviewed `7ddee2c`) into `main`, both accepted under D-019. Previous: **`55decb3`** (M5-WP1, D-018; scan fix `656044c`); **`0053968`** (M4-WP1, D-017); `6f24b78` (M4-WP0 chain, D-016); `62c9137` (M1-WP1, D-009). It does **not** pass M1 |
| **Tooling on `main`** | `d68ba15` --- merge of `work/knowledge-staging` (`c13a3d4`, `scripts/stage_knowledge.py`) on top of `6f24b78`. **No scientific content**; not a GUIDANCE-accepted package, and not an accepted scientific state |
| **Sophia-verified commit** | `2b7345f` --- the pinned commit the cross-host reproduction ran at. The literature corpus is **not** on Sophia (runbook §8b) |
| **Branch lineage** | M1-WP2 → M1-WP3 → M1-WP3b → M4-WP0 merged at `6f24b78`; M4-WP1 merged at `0053968`; M5-WP1 merged at `55decb3` (reviewed head `c1010f0`), scan fix `656044c`; M4-WP1b blind reading `87bce48` on `main`. **`work/m4-wp2-retrieval`** branches from `87bce48`: `8ee8857` (D-018 bookkeeping), `7ba2657` (P-STATE-1 v2), `f586d29` (concept map, C-2), `13c56fb` (eligibility), **`6080cc3` (terms frozen)**, **`7d0e128` (candidates frozen)**, then the report commit `7ddee2c`. **`work/m4-wp1b-adj`** branches from `7ddee2c`: **`0706679`** (Phases A--D), `25a86e5` (report). Both merged into `main` at **`e7da7cc`** (D-019). **`work/m4-wp2-read`** branches from `e7da7cc`: `410a7d0`, `258536a`. **`work/m4-wp2-blind`** (`939111e`) branches from `e7da7cc`. **`work/m4-wp2-adj`** branches from `258536a`: merge of the blind branch `ab80335`, `59880d7` (adjudication, M5-WP2 freeze), then the matrix/report commit `2206c00`; merged into `main` at **`ccd2d24`**. **`work/m4-wp3`** branches from `ccd2d24`. **`work/m4-wp4-read`** from `38116a0` (`e0857aa`, `72617da`); **`work/m4-wp4-blind`** (`c452d7d`) from `38116a0`; **`work/m4-wp4-adj`** from `72617da`: `d90595c` (blind merge), `90d55fc` (scan fix), `6c856e2` (adjudication), `220ca84` (M5-WP4 freeze), `8436c25` (matrix), then the report commit. **Not pushed, not merged** |
| **M4-WP0 commits** | `52a994a` (Phases A–E); **`1e2fd9f`** (report and state --- **the reviewed head**); then `e4a9de0`, the D-016 pre-merge bookkeeping |
| **M4-WP1 sample** | `LIT-000001, 000191, 000381, 000571, 000761, 000951, 001141, 001331, 001521, 001711` --- every 190th id; no duplicate skip; `wp1_sample.json` SHA-256 `5cb81f95…`, committed before any file was opened |
| **Prototypes built from** | `56eb10d` --- v1 records unchanged since M1-WP3b. **P-STATE-1 v2** (`P-STATE-1.v2.json`, D-018) adds explicit year windows only; V/D/M identical to v1; the frozen M5-WP1 input still names v1 |
| **M0 gate** | **PASSED --- PASS WITH ACTIONS**, GUIDANCE, at commit `b87564b` (D-006) |
| **Rulings in force** | **D-079, D-080** (COORDINATOR 2026-11-24, P5d: display text polished only if post-checks v3.5 pass on it; infra run 2 accepted as the impact sample set), **D-075a** (COORDINATOR 2026-11-24, litsynth v5.4: rung-8 answer shape v2; synthesis run 1 superseded), **D-073c, D-077, D-078** (COORDINATOR 2026-11-24, P5c hotfix: two-hop fire wording; item schema v2a with statement type `impact`; infra impact-group dispositions v1, Kaiyuan-confirmed), **D-076** (COORDINATOR 2026-11-24, P5c: infra grouping run 1 accepted; impact groups to COORDINATOR dispositions before synthesis), **D-073b, D-074, D-075** (COORDINATOR 2026-11-23, P5b: "wildfire" only inside "conditions that favour wildfire"; infra run 1 accepted as the impact-statement evidence; DR-SEED-INFRA-1, impact grouping partitions, rung-8 wording), **D-070b** (COORDINATOR 2026-11-23, P5a hotfix 2: DR-CAND-INFRA-3 --- conditional "high temperatures", basis a only, impact first), **D-069a, D-070a, D-072a, D-073a** (COORDINATOR 2026-11-23, recorded in the P5a hotfix: scope by the majority of cited members, ties general, optional "including work on <Place>"; sector tags and DR-CAND-INFRA-2; the KG note to the mentors as is, nothing built until they answer; hazard-proxy lexicon, our reading, GUIDANCE to be notified), **D-069 -- D-073** (COORDINATOR 2026-11-23, recorded in P5a: scope marking; LITCORPUS-03; rung 8; knowledge graph survey first; statement type `impact`), **D-068** (COORDINATOR 2026-11-18, recorded in P3c: synthesis run 5 is the sample set; display text = polished where the polish passed), **D-066, D-067** (COORDINATOR work package P3b, 2026-11-18: DR-DESC-1 v4 --- descriptor forms, the rare rule, the tercile as a comparison; context groups never written as drivers, no explained regional contrast without a cited group naming the regions), **D-059 -- D-065** (mentor 2026-11-13 via Kaiyuan, work package P3a: both sources, rung 1 dropped; generality of graded text; scenario provenance only, rung 7 retired; hedge wording; readability polish step; owner-authorized working assumptions R-004 -- R-008, no status moved; NCA5 map as the project grouping), **D-058** (COORDINATOR 2026-11-03: group label overrides are reviewer overlays; agent label kept), **D-057** (COORDINATOR 2026-11-03, **closed** 2026-11-03 with the Polaris re-slice and a corrected statement, corrections v1a: reviewer-verified provenance corrections as a pinned overlay; LS-199098498-04 corrected; pre-check verifies passage existence, not entailment --- a reviewer entailment step is part of item review), **D-055c** (COORDINATOR 2026-11-03: DR-DESC-1 v2, "rising from rare to common", negligible regions; packets stay v1), **D-056** (COORDINATOR 2026-11-02: synthesis run 2 is the pilot item set; ten items to human review; rubric edits human, in `final_frozen`; agent frozen at v3.2 until mentor feedback), **D-054a** (COORDINATOR 2026-11-02: DR-SEED-RANK-3a, rung-7 caveat slots take scenario-naming groups of any type first; rung instruction in the packet), **D-055b** (COORDINATOR 2026-11-02 after synthesis run 1: post-checks v2.2, format-class corrective turn), **D-053a, D-055a** (COORDINATOR 2026-11-02 hotfix: dispositions v1a and the no-disposition rule; literature-number rule, post-checks v2.1), **D-053--D-055** (2026-11-02: group dispositions v1, Kaiyuan-confirmed; DR-SEED-RANK-3 + rung-7 caveat filter; pattern-level grading, DR-DESC-1, exact values provenance-only), **D-052** (COORDINATOR 2026-11-02: grouping run 2 is the pilot's literature grouping; three chunks passed on a second attempt with identical configuration; cross-chunk merging deferred to human review), **D-051** (budget and chunking), **D-047a, D-049, D-050** (COORDINATOR 2026-11-01, second set: U.S. names regardless of scope, `us_subregion`; claim type a human-checked agent tag, DR-SEED-RANK-2; owner: pilot selection v1), **D-046--D-048** (COORDINATOR 2026-11-01: DR-LIT-IND-1 v2 --- same SHA-256 one paper, same normalized title counted as one; DR-SEED-1 v2 geography --- scope alone only for global, U.S. gazetteer for national / continental, whole-phrase state / NCA5 names with exclusions for subnational / local; clusters v1 a diagnostic baseline, grouping agent-proposed and human-checked, eligibility = any-strength relevant mechanism / driver statement, strength ranks; D-045 choices confirmed), **D-045** (COORDINATOR 2026-11-01: DR-LIT-IND-1, DR-LIT-AGG-1 v2 at cosine 0.30, DR-SEED-1, evidence-strength definitions; GUIDANCE to be notified in the P2 packet), **D-044** (COORDINATOR: run 2 is the pilot's literature-statement evidence; run 1 superseded; 21 parse errors, no second pass; evidence roles), **D-041** (GUIDANCE 2026-10-29, benchmark objective re-anchored, PASS WITH ACTIONS: conditions A--F; single-source, NCA-region and tercile rules; ~10-item pilot authorized; supersedes the soft-QA objective), **D-042** (owner: per-cell percent-change columns not averaged; for confirmation), **D-035--D-040** (mentor 2026-10-29: closed-book use case; pattern-level QA, C/G/T/S/D audit-only; D-037 item schema; D-038 ladder **proposed**; track re-purposing; xlsx reference), **D-034** (Track D v1 owner decisions: state/county answers computed and tagged provisional; four heat-index thresholds; conflict escalated), **D-033** (Track C/D soft-QA guardrails, PASS WITH ACTIONS: deterministic pre-checks then one human reviewer, second for high-risk, adjudication; definitions only to the agent; no unverified column even query-only; C/G/T/S/D audit, not gate), **D-029** (mentor direction: soft-constrained QA, `llm_candidate`; governs Tracks C and D), **D-028** (Track B run 2 PASS WITH ACTIONS, diagnostic; three-level coverage reporting standing; Track A-next at the governed concept-map family level; Track B paused), **D-027** (Track A + Track B PASS WITH ACTIONS; G-R; prospective C-2 mask and G-2; unit-granularity diagnostic next; family-level run 2; narrow orthographic normalization), **D-025** (M4-WP3 PASS WITH ACTIONS; LITCORPUS-02 working corpus; five terms governed; WP4 10+10 sample; Stage 2a--2c diagnostics), **D-021** (concept-first collection), **D-022** (source yield; LITCORPUS-01 a pilot; **R-FWI-1**; no reading), D-009, D-011, D-012, D-013 + D-013-A1, D-015, D-016, D-017, D-018, **D-019 (M4-WP1b PASS WITH ACTIONS; rule-3 trimming and J-1 approved; `LIT-000381-C3` tie and `LIT-000571` contest kept; evidence tiers A/B/C; C-2 revised; WP2 retrieval PASS with 4; reading of the four authorized, two readers + adjudication, then compatibility with P-STATE-1 v2)** |
| **Owner decisions since** | **D-026** (Kaiyuan, 2026-10-20): Stage 2a inventory at measure level --- one concept per output quantity the dictionary narrative describes; assigns no column meaning. **D-014** (Kaiyuan, 2026-09-28): proceed on the "our reading" basis to test what QA could be generated; every `inferred_candidate` and `derived_from_inferred` status carried through; **promotes nothing, and does not authorise QA generation** |
| **Meetings since the last refresh** | **Group meeting 2026-11-23** (mentor, Alvi, JL): concern that combined QAs make general mechanisms look place-specific (D-069); workflow judged helpful; next = hazard impact on infrastructure with Alvi's papers (D-070, D-071, D-073); knowledge graph only after a survey (D-072); deliverable: sample QAs for Alvi. **Mentor 2026-11-13** (review of the five-item sheet sent 2026-11-04): "no need to care about details"; seven points -> D-059 -- D-065; she will check polished samples, if good proceed. **Mentor 2026-11-05:** the five-item sheet and the pipeline slides presented; review taken away. **GUIDANCE ruling 2026-10-29** (re-anchor, D-041). **Mentor 2026-10-29:** the four 2026-10-28 soft-QA examples "not the type of question we want" (too specific); use case = closed-book (D-035); pivot to pattern-level QA (D-036); ENSURE use-case sheet supplied (D-040). **Mentor 2026-10-22:** Q1--Q3 "good", Q4 open; direction = soft-constrained QA (D-029), Tracks C and D (D-030, D-031); reference zip pinned (D-032). **Mentor 2026-10-09:** direction D-020 --- concepts from the table units first, then collect papers for them; keep the three units. **Mentor 2026-10-13:** shard yields reported, a larger source asked for; outcome = JL's Drive link (D-023). *Earlier:* **Group 2026-09-14:** "No material objection to the prototype-unit design was raised." --- not validation, no semantic confirmed. **Mentor 2026-09-17 and 2026-09-24:** **no review of the answer sheet occurred** (R-003); nothing promoted |
| **Blockers** | **M1** promotion of any column: blocked on the mentor, who has not reviewed the sheet. **M1 remains open.** **Next relevance-guided step:** waits on the mentor (family-level usefulness; widen places or change the unit) and GUIDANCE; any WP2b must be predeclared. **Metric-level concept terms** (`fwi_seasonal_value`, `heatindex_days_above_105F`): `proposed`, need GUIDANCE or the mentor. **QA generation: not authorised by any ruling.** **Reading of any LITCORPUS-01/02 paper: not authorised** (D-022) |

## P7a (2026-12-13; D-081, D-082)

- **Direction (D-081):** own pipeline paused after the 2026-12-14 group meeting; final target a hazard -> infrastructure
  benchmark with Alvi's group (knowledge-graph based); near-term role: paper curation, possibly testing published
  KG-construction methods later. Branch `work/kg-paper-curation` from `dcd884e`.
- **Tool:** `scripts/litcollect/curate_kg_papers.py` v1.0 (`pool`, `quality`, `shortlist`, `judge`, `rank`, `package`);
  lexicon `topic_lexicon_v1.yaml` (four subtopics; proximity 300 characters for pump + power outage); tests
  `tests/test_curate_kg_papers.py`; design and Polaris commands `docs/KG_PAPER_CURATION.md`.
- **Next:** Kaiyuan runs `pool` -> `rank` on Polaris and ships back the summaries, shortlists, `judged.csv`, final ranks and
  `REVIEW_SHEET.md`; selects at most 50 papers into `data/metadata/kg_curation/selection_v1.yaml`; then `package`.
- **For the COORDINATOR:** implementation readings (a) -- (f) (`KG_PAPER_CURATION.md` §5); D-081's date vs the meeting date.

## P5d (2026-11-25; D-079, D-080)

- **Ingest (A):** `scripts/ingest_litsynth_infra_run2.py`, `src/climrr/litsynth_infra_run2.py` (every stated fact re-derived; synthesis
  and polish reproduced); `artifacts/benchmark/items/infra_run2/` (6 human_review, 2 rejected_pre_review with `redraws: 2`, three
  superseded attempts), `artifacts/benchmark/polish/infra_run2/`; superseded `items/infra_run1/`, `polish/infra_run1/`. Run-1 passing
  items = regression fixture (pass v3.5 on v1a, budget reported).
- **D-079:** `display_source` / `display_recheck` / `display_text` in each `human_review` event; 0002 polished, the rest original.
- **Display edits (B):** `artifacts/benchmark/review/P5_display_edits_v1.yaml`; checks `P5_display_edits_v1_checks.json`. **Hotfix
  (2026-11-25):** closing-clause rewording removed (generated clause stays; wording deferred to prompt v5.5, D-079); leakage v2.3
  and post-checks v3.5 on all six display texts: 0 failures; sheet `.md` `abf1adc5…4465`; build `d27392e`, evidence run record
  `reports/runs/20261125T002405Z_local_build_mentor_sheet_alvi` at that clean tree (`git_dirty: false`), outputs byte-identical.
- **Hotfix 2 (2026-11-25):** `Original passages` capped at 4 per group (passage type, place-named, statement id; "(N more in
  provenance)"); README line on claim groups; sheet `.md` `454ba2cb…6d46`; display texts unchanged; build `5df121e`,
  evidence run record `reports/runs/20261125T003016Z_local_build_mentor_sheet_alvi` (clean tree, outputs byte-identical); tests 1,796 passed, 2 skipped.
- **Alvi sheet (C):** `scripts/build_mentor_sheet.py --audience alvi` (`src/climrr/mentor_sheet_alvi.py`, rewritten for P5d);
  `artifacts/benchmark/review/ALVI_SAMPLE_ITEMS_2026-11-25.xlsx` (gitignored), `.md`, `_notes.md`.
- **Docs (D):** `P5_INFRA_IMPACT_DESIGN.md` §25 -- §28; `DECISION_LOG.md` D-079, D-080; `MENTOR_BRIEF.md`; report sections 71 -- 72.
  Tests `tests/test_p5d.py`; `tests/test_p5c.py` (sheet tests replaced).
- **Build / evidence:** build `2b2334f`; evidence run records at that clean tree (`git_dirty: false`), tracked outputs
  byte-identical: `reports/runs/20261125T001736Z_local_ingest_litsynth_infra_run2`, `20261125T001737Z_local_build_mentor_sheet_alvi`
  (sheet `.md` `0bf132b4…b2fe`; the gitignored `.xlsx` is not byte-stable across builds).
- **Next:** Alvi reviews the six; Thursday: the mentor's reaction to the 7 heat / fire samples, Alvi's to the 6 impact samples, the
  KG note decisions. After both reviews: GUIDANCE packet P2 -- P5 + merge; P6 scale-up plan.
- **For the COORDINATOR:** D-079 (a), (b); the source commit `bf69970` vs the command's `ca6f56f` (the closing-clause escalation is
  closed by the hotfix).

## litsynth v5.4 (2026-11-24; D-075a)

- **Run 1 recorded (superseded):** Polaris `litsynth/infra_run1` (v5.3, packets v1a): 2 deterministic_pass (BI-P5-0001, 0003), 6
  rejected_pre_review, all template conformance; facts as relayed, files not in the repository (`P5_INFRA_IMPACT_DESIGN.md` §22).
- **Agent:** `litsynth_agent.py` v5.4 (answer shape v2; v5.3, which ran, held at `b860658`, `climrr.p5c2`).
- **Checks:** post-checks v3.5 (`benchmark_items.SYNTH_CHECK_VERSION_V35`, `phrase_norm` / `phrase_key`, `DOUBLE_THAT_RE`, `rung8_budget`,
  `ANSWER_SHAPE_V2`); shape-v2 rules only for `answer_shape: rung8_v2`, the budget a report otherwise.
- **Short forms:** `data/metadata/benchmark/asset_short_forms_v1.yaml` (manifest); `synthpackets_infra.load_short_forms`.
- **Packets v1b:** `scripts/build_synth_packets_infra.py --variant v1b` (from the pinned v1a packets; `synthpackets_infra.to_v1b`);
  `artifacts/benchmark/synth_packets_infra_v1b/`. v1a kept.
- **Docs:** `P5_INFRA_IMPACT_DESIGN.md` §22 -- §24; `DECISION_LOG.md` D-075a; `CLAUDE.md` (run-evidence line); report sections 69 -- 70.
  Tests `tests/test_litsynth_v54.py`; `tests/test_p5c_hotfix.py` reads v5.3 from the held bytes.
- **Polaris (next):** synthesis `--packets artifacts/benchmark/synth_packets_infra_v1b --out litsynth/infra_run2`, polish
  `--items litsynth/infra_run2 --out litpolish/infra_run2`, at the build commit (report section 70); ship back run 1's directory too
  if it is still on Eagle.
- **For the COORDINATOR:** D-075a (a) -- (j); in particular (g) the bridge is still required only in a fire-weather item citing a
  two-hop group (BI-P5-0005, 0006), not in BI-P5-0007 / 0008; (e) the exposure sentence is a failure under shape v2.

## P5c hotfix (2026-11-24; D-073c, D-077, D-078)

- **Schema (A):** `data/metadata/benchmark/item_schema_v2a.json` (manifest); `benchmark_items.schema_for`, `SCHEMA_V2A_PATH`;
  `softqa._check` evaluates `if` / `then`.
- **Dispositions (B):** `data/metadata/benchmark/group_dispositions_infra_v1.csv` (manifest), `src/climrr/dispositions_infra.py`;
  `artifacts/litgroups/infra_run1/groups_dispositioned_v1.jsonl`, `dispositions_v1_applied.json`.
- **Two-hop wording (B):** `litsynth_agent.py` v5.3 (v5.2 held at `a549ea9`, `climrr.p5c`); post-checks v3.4
  (`benchmark_items.SYNTH_CHECK_VERSION_V34`, `TWO_HOP_RE`, `bridge_count`, `mask_two_hop_phrases`).
- **Seeds, selection, packets v1a (C):** `scripts/build_seeds_infra.py --dispositions …`, `scripts/build_synth_packets_infra.py --variant v1a`;
  `artifacts/benchmark/item_seeds_infra_v1a*`, `pilot_selection_infra_v1a.yaml`, `synth_packets_infra_v1a/`. v1 kept.
- **Docs:** `P5_INFRA_IMPACT_DESIGN.md` §17 -- §21; `DECISION_LOG.md` D-073c, D-077, D-078; `CLAUDE.md` (run-evidence line); report
  sections 67 -- 68. Tests `tests/test_p5c_hotfix.py`; `tests/test_p5b.py` reads v5.2 from the held bytes.
- **Polaris (next):** synthesis `--packets artifacts/benchmark/synth_packets_infra_v1a --out litsynth/infra_run1`, polish
  `--items litsynth/infra_run1 --out litpolish/infra_run1`, at the build commit (report section 68).
- **For the COORDINATOR:** polish checks v2 do not protect the bridge clause / two-hop phrases; BI-P5-0005 moved Arizona -> California
  (candidate states read through the dispositions, D-078 (a)); bridge clause only in fire-weather items (D-073c (a)).

## P5c (2026-11-24; D-076)

- **Ingest (A):** `scripts/ingest_litgroups_infra1.py`, `src/climrr/litgroups_infra_run1.py` (every stated fact re-derived);
  `artifacts/litgroups/infra_run1/` (run files, 12 chunk results, `groups_enriched.jsonl` + summary, manifest). Breakdowns:
  `P5_INFRA_IMPACT_DESIGN.md` §11.
- **Review list (B):** `artifacts/benchmark/review/P5_impact_groups_review_v1.csv` (written by the ingest script; label screens
  `litgroups_infra_run1.LABEL_SCREENS`, markers only). Flagged label list: report section 65.
- **Seeds, selection, packets (C, provisional):** `src/climrr/seeds_infra.py` (P5c: YAML selection, item ids by cell,
  `place_named_impact_evidence`, `review_state`), `scripts/build_seeds_infra.py`; `src/climrr/synthpackets_infra.py`,
  `scripts/build_synth_packets_infra.py`; `artifacts/benchmark/item_seeds_infra_v1*`, `pilot_selection_infra_v1.yaml`,
  `synth_packets_infra_v1/`.
- **Alvi sheet (D, not run):** `src/climrr/mentor_sheet_alvi.py`, `scripts/build_mentor_sheet.py --audience alvi --items <run>`.
- **Docs:** `P5_INFRA_IMPACT_DESIGN.md` §11 -- §16; `DECISION_LOG.md` D-076; report sections 65 -- 66. Tests `tests/test_p5c.py`.
- **For the COORDINATOR:** dispositions on the CSV; the schema blocker (a schema v2a with `impact`, or an agent-side mapping);
  BI-P5-0007 (re-tag one of its four statements, or drop the cell); D-076 readings (a) -- (g).

## P5b (2026-11-23; D-073b, D-074, D-075)

- **Ingest (A):** `scripts/ingest_litstatements_infra1.py`, `src/climrr/litstatements_infra1.py` (every stated fact re-derived;
  `verify_candidates_3` on the delivered `paper_hits.jsonl`); `artifacts/litstatements/infra_run1/` (papers, statements
  ingested, independence v2, breakdowns, manifest); `artifacts/literature/litcorpus03/` (inventories v1 / v1.1, index summary,
  query summaries v2 and v3, `basis_b_only.json`, logs; four files redacted, `redactions.json`);
  `data/metadata/softqa/infra_candidates_v1.json` (manifest). Breakdowns: `P5_INFRA_IMPACT_DESIGN.md` §7.
- **Partitions (B):** `scripts/build_group_partitions_infra.py`, `src/climrr/litgroups_infra.py`,
  `artifacts/litgroups/partitions_infra_v1.jsonl` (+ summary); `litgroup_agent.py` v3.1; held v3 / v5.1 bytes `climrr.p5b`
  (`litgroups_run2.verify_source`, `test_litgroup_agent.py`, `test_litgroups_run2.py`, `test_p5a.py`, `test_p5a_hotfix.py`
  now read the held bytes).
- **Rung 8 (C, implemented, not run):** `src/climrr/seeds_infra.py`, `scripts/build_seeds_infra.py`; `litsynth_agent.py` v5.2;
  `benchmark_items` post-checks v3.3 (`rung8_reasons`, `mask_wildfire_phrase`); `question_forms_v2.yaml` (manifest).
- **Docs:** `P5_INFRA_IMPACT_DESIGN.md` §7 -- §10; `DECISION_LOG.md` D-073b, D-074, D-075; `CLAUDE.md` (run-evidence line);
  report sections 63 -- 64. Tests `tests/test_p5b.py`.
- **For the COORDINATOR:** `seeds_infra.TABLE_SETTING` ("largest table change": metric, statistic, horizon) is an EXECUTOR
  default to confirm before P5c; three pilot cells (heat x water, fire x emergency services, fire x communications) have no
  place-named statement (California fallback) and draw on the merged `other_assets` groups; the work package's system-prompt
  abbreviation "945b487c…9095" is a typo for `…e095` (the full hash is the agent's, tested).

## P5a hotfix 2 (2026-11-23; D-070b)

- **Vocabulary:** `data/metadata/litstatements/hazard_proxy_lexicon_v1a.yaml` (v1 + `conditional: true` on "high
  temperatures", `coterm_lists.climate_coterms_v1`; `climrr.infra_lexicon.validate_proxy_v1a`); in `data/manifest.json`.
- **Tool (Polaris):** `run_query.py` v4.2 (`--rule DR-CAND-INFRA-3`; outputs `summary.json`, `candidates.json`,
  `paper_hits.jsonl`, `basis_b_only.json`); held: v4.1 at `9890a00` (`climrr.p5a.held_bytes_hotfix2`). Tests
  `tests/test_p5a_hotfix2.py`; `test_p5a.py`, `test_litcollect_tools.py` repinned.
- **Docs:** `P5_INFRA_IMPACT_DESIGN.md` §3b (v2 diagnostic, the rule), §6 (commands); `DECISION_LOG.md` D-070b; `CLAUDE.md`
  (run-evidence line); report section 62.
- **For the COORDINATOR:** the extraction command reads `candidates.json` on Eagle directly (the design had planned a pinned
  copy in the repository first); the D-073a "wildfire" phrase escalation (section 61) is still open.

## P5a hotfix (2026-11-23; D-069a, D-070a, D-072a, D-073a)

- **Vocabulary:** `data/metadata/litstatements/hazard_proxy_lexicon_v1.yaml` (`climrr.infra_lexicon.validate_proxy`),
  `data/metadata/benchmark/plain_language_v1b.yaml` (v1a + `broader_hazard_phrase`; the WP said v1a, which is pinned and
  embedded in packets v4a / v4b / v5); both in `data/manifest.json`.
- **Tools (Polaris):** `run_query.py` v4.1 (DR-CAND-INFRA-2), `inventory_corpus.py` v1.1 (sector tags, mapping by name,
  `--tags-out`), `litstatement_agent.py` v4.1 (proxy hazard terms, `hazard_relation` / `hazard_family`); held: inventory v1
  at `600c888` (`climrr.p5a.held_bytes_hotfix`).
- **Generation (no run):** packets v5a (`synthpackets_v5.build(variant="v5a")`, `scripts/build_synth_packets_v5a.py`,
  `artifacts/benchmark/synth_packets_v5a/`; v5 kept and rebuilt byte-identically), post-checks v3.2 (optional clause,
  `mixed`), `litsynth_agent.py` v5.1 (SCOPE, BROADER HAZARD). Tests `tests/test_p5a_hotfix.py`; `tests/test_p5a.py` repinned.
- **Docs:** `KG_SURVEY_AND_DESIGN_NOTE.md` (verbatim) + `REFERENCES.md`; `DECISION_LOG.md` D-069a, D-070a, D-072a, D-073a;
  `LITCORPUS03_PROVENANCE.md` §4 -- §5 (inventory facts as relayed; sector tags); `P5_INFRA_IMPACT_DESIGN.md` §3a, §5, §6;
  `MENTOR_BRIEF.md` (decisions, KG-1 -- KG-3); `CLAUDE.md` (run-evidence line); report sections 60 -- 61.
- **For the COORDINATOR:** the fire-weather broader-hazard phrase ("conditions that favour wildfire, ...") contains
  "wildfire", which plain language `never_write` and post-checks v3+ forbid in a fire-weather item's graded text (a failure;
  nothing trips yet); under DR-CAND-INFRA-2 basis (b) admits nearly every hazard paper if nearly every paper is tagged; an
  integrated sentence opening with a place phrase may still carry general groups' mechanisms (v3.2 checks the opening only);
  the tarball SHA-256 check on Eagle is not among the relayed facts.

## P5a (2026-11-23; group meeting 2026-11-23; D-069 -- D-073)

- **Docs:** `MENTOR_BRIEF.md` (2026-11-23 entry, status, next questions), `DECISION_LOG.md` D-069 -- D-073,
  `LITCORPUS03_PROVENANCE.md` (as supplied; not yet verified), `P5_INFRA_IMPACT_DESIGN.md` (pipeline, DR-CAND-INFRA-1,
  rung 8, scope rule, question forms, Polaris plan §6), `CLAUDE.md` (run-evidence line for the P5a tools; held bytes),
  report sections 57--59.
- **Vocabulary:** `data/metadata/litstatements/infrastructure_lexicon_v1.yaml` (`climrr.infra_lexicon`: validate, counts,
  `verify_candidates`); `data/metadata/benchmark/question_forms_v1.yaml`; both in `data/manifest.json`.
- **Tools (Polaris):** `run_query.py` v4 (lexicon mode), `inventory_corpus.py` v1, `litstatement_agent.py` v4 (infra arm,
  `--reasoning-effort`); held v3 / v3 / v4.1 bytes at `986232c` (`climrr.p5a`; the earlier tests run on them).
- **Generation (no run):** post-checks v3.2 (`benchmark_items.scope_checks`, `question_form_reasons`,
  `opening_trigram_report`), `src/climrr/synthpackets_v5.py`, `scripts/build_synth_packets_v5.py`,
  `artifacts/benchmark/synth_packets_v5/`, `litsynth_agent.py` v5. Tests `tests/test_p5a.py`.
- **For the COORDINATOR:** 5 group attachments are place-specific on a minority of cited members (D-069 escalation);
  hazard terms of D-073 are the governed terms only (yield risk on infrastructure papers); polish checks v2 do not protect
  the scope phrases (a v2.1 rule before the next polish run); the integrated paragraph can merge scopes in one sentence
  (not detectable without tags).

## Pilot P3b (2026-11-18; synthesis run 4, polish run 1)

- **Ingest:** `scripts/ingest_litsynth_run4.py`, `src/climrr/litsynth_run4.py` (verification, reproduction of post-checks v3
  and polish checks v1a, the checks-v2 replay, `materialize_agents` for the v4 / v1 bytes at `2601920`);
  `artifacts/benchmark/items/run4/`, `artifacts/benchmark/polish/run1/`. No P3 items index: the P2b `index.json` is unchanged.
- **Rules and agents:** `descriptor_rules_v4.yaml` (`pattern_descriptors.descriptors_v4`), packets v4b
  (`scripts/build_synth_packets_v4b.py`, `synthpackets_v4` `variant="v4b"`), `litsynth_agent.py` v4.1, post-checks v3.1
  (`benchmark_items.readability_reasons` / `readability_reports`), `litpolish_agent.py` v1.1, `polish_checks` v2,
  `polish_synonyms_v2.yaml`. Tests `tests/test_p3b.py`; the v4 / v1 agent tests now load the run bytes.
- **Docs:** `PILOT_P2B_DESIGN.md` §18 (outcome, fixes, Polaris commands), `DECISION_LOG.md` D-066, D-067, report sections
  51--53, `CLAUDE.md` (where the v4 / v1 agent bytes are held).

## Pilot P3a (2026-11-17; mentor feedback 2026-11-13)

- **Docs:** `MENTOR_BRIEF.md` (2026-11-05 and 2026-11-13 entries, status, next ask), `DECISION_LOG.md` D-059 -- D-065,
  `METADATA_QUESTIONS.md` (FWI-summer, `State` / `NAME`, FWI percent-change scenario `closed_by_owner_direction (D-064)`),
  `PILOT_P2B_DESIGN.md` §16, `CLAUDE.md` (status definition; polish agent exemption), report sections 44--49.
- **Working assumptions** (`resolutions.yaml` R-004 -- R-008; `dictionary.validate_working_assumption`): coverage report and
  status diff regenerated (columns identical), table patterns re-extracted (byte-identical; doc hash line updated).
- **Seeds v3** `scripts/build_item_seeds_v3.py` (+ FWI shortlist `pilot_shortlist_fwi_v1.csv`); **selection v2**
  (`pilot_selection.check_v2`, `threshold_conflicts`); **packets v4** `scripts/build_synth_packets_v4.py`
  (`synthpackets_v4.build_selection`, rebuilt byte-identically in the tests).
- **Agents:** `litsynth_agent.py` v4 (the v3.2 tests and the run-2 / run-3 reproduction load v3.2 from the runs' source
  commit); `litpolish_agent.py` v1. **Mentor sheet v2:** `scripts/build_mentor_sheet.py`, `src/climrr/mentor_sheet_v2.py`.
- **Polaris commands:** `PILOT_P2B_DESIGN.md` §16 (synthesis run 4, polish run 1), at the pinned pushed commit.

## Mentor sheet v3 (2026-11-03; final for 2026-11-05)

- **Corrections v1a** (`scripts/apply_provenance_corrections.py`, `litstatements.recorded_reslice`,
  `apply_group_label_overrides`, `src/climrr/p2b_mentor_v3.py`): overlay record
  `artifacts/litstatements/corrections/provenance_corrections_v1a_applied.json` (`uses`: where each overlay is applied and
  where the original stays unchanged); the v1 record kept as built.
- **Texts v3** `P2b_coordinator_edits_2026-11-03_v3.yaml` (pinned); **support map v3** `P2b_mentor_support_map_v3.yaml`;
  checks `MENTOR_PILOT_ITEMS_2026-11-05_v3_checks.json` (v2 checks kept). Workbook v3 and the mentor sheet rebuilt in place;
  their v2-text builds are the files at `7825fcf` (tests compare against them).
- **Mentor brief** updated: the two README questions, the FWI and `State` / `NAME` confirmation requests, one-line status.

## Mentor sheet v2 (2026-11-03)

- **D-057 overlay** (`scripts/apply_provenance_corrections.py`, `litstatements.apply_provenance_corrections`,
  `src/climrr/p2b_mentor_v2.py`): `artifacts/litstatements/corrections/provenance_corrections_v1_applied.json`. Re-slice
  `pending_polaris`; Polaris line in `PILOT_P2B_DESIGN.md` §15 (expect `exact`, 1 occurrence, `original_reslices: true`).
- **DR-DESC-1 v2** for the edited texts and the mentor sheet only; v1 rules still reproduce every packet.
- **Workbook v3** `P2b_items_review_v3.xlsx` (gitignored) / `.csv`; v1, v2 kept. **Support map v2** (EXECUTOR reading);
  partial clauses: 0003 "Warming is the main driver", 0003 "... in the Southwest", 0010 "Warming is the main driver",
  0010 "The change is scenario-dependent", 0010 "one study of the eastern United States ...".
- **Mentor `.md` v2**: corrected passage with the D-057 note; no continuation note; 0007 table side names the U.S.
  Caribbean and Hawai'i / U.S.-Affiliated Pacific Islands as not covered; README + "citing earlier work" line.

## Mentor export (2026-11-03)

- **Run 3 ingested** (`scripts/ingest_litsynth_run3.py`, `src/climrr/litsynth_run3.py`): BI-P2B-0010 on packets v3b
  (`PK-SD2-TP1-00075.json` `9ec338d6…79ee`); post-checks v2.2 reproduced against the v3b packet at `157c96c`. Items index
  `artifacts/benchmark/items/index.json`: run 2 current for 0001--0009, run 3 for 0010; run-2 0010 `superseded_by_run3`.
- **Workbook v2** `P2b_items_review_v2.xlsx` (gitignored) / `.csv` (tracked): row 0010 = run 3; COORDINATOR notes column
  unchanged; `edited_prompt` / `edited_reference_integrated` = COORDINATOR texts (`P2b_coordinator_edits_2026-11-03.yaml`,
  pinned) with `edit_origin = coordinator_proposed`. v1 kept as built (it was open in Excel when v2 was written).
- **Post-checks v2.3** (`MODEL_SOURCE_RES`, opt-in; v2.2 stays the default the frozen agent runs). Report
  `artifacts/benchmark/items/post_checks_v2_3_report.json`. Of the COORDINATOR texts only 0010 trips a check: "in the
  table" (the v1 source-phrase rule, every version).
- **Lint v1a** (`rubric_lint_v1a.json`, over the current items): 31 flags; v1 rebuilds byte-identical.
- **Mentor sheet** (`scripts/build_mentor_pilot_items.py`, `src/climrr/p2b_mentor_export.py`); paper side from the EXECUTOR
  support map `P2b_mentor_support_map_v1.yaml`. **Support findings** (report section 29): "large-scale warming rather than
  changes in regional atmospheric circulation" / "main driver" rest on `LS-199098498-04`, whose recorded passage (prefix
  anchor) does not contain the claim; "stronger factor … at southern latitudes" is verbatim in one paper (a forecast-skill
  finding); "about one day longer" is verbatim ("almost 1 day") in one eastern-U.S. study; "every NCA5 climate region"
  covers 8 of 10 regions, Alaska +0.0 days.

## Pilot P2b-ingest-items (2026-11-02)

- **Run 2 ingested (D-056)** (`scripts/ingest_litsynth.py`, `src/climrr/litsynth_run2.py`). The ten items are the pilot
  set, all `human_review`; per-item files = the delivered records + the lifecycle step; `items.jsonl` byte-identical.
  Post-checks v2.2 reproduced (re-assembly from raw responses; final and first-turn checks). Two HTTP retries, not one.
- **Lint v1** (`rubric_lint_v1.json`): generation_constraint 16, hedge_strength_mismatch 6 (multi-source groups written
  "One study ..."), required_single_source_only 1, rung1_prompt_mechanism 1, required_tercile 1. The literal pattern
  misses two 0007 lines the COORDINATOR notes name.
- **Workbook** `P2b_items_review_v1.xlsx` / `.csv` (ITEMS in GUIDANCE order, COORDINATOR notes, reviewer columns;
  PROVENANCE, GROUPS_CITED, LINT). Reviewer vocabulary differs from the schema's disposition enum: mapped next package.
- **Packets v3b (D-054a)**: rung-7 scenario caveats first; `rung_instruction` in the packet; scenario-slot groups carried
  as `statement_type: caveat` (schema v2 has no `pattern`; EXECUTOR reading). Nine packets byte-identical.
- **Run 3** (0010 only): `litsynth_agent.py --packets artifacts/benchmark/synth_packets --only SD2-TP1-00075 --out
  "$LITCOLLECT_ROOT_POLARIS/litsynth/run3"`, budget as run 2, pinned at the pushed head (`PILOT_P2B_DESIGN.md` §14).

## Synthesis agent v3.2 (2026-11-02)

- **Run 1** (agent v3.1, `litsynth/run1`): 10 packets, 10 `rejected_pre_review`; 0 leakage, schema, untraced-fact
  failures; one HTTP 502 recovered. Superseded; not ingested. Post-checks **v2.2** and agent **v3.2** with one
  format-class corrective turn (D-055b); EXECUTOR reading of "another form" for confirmation (`PILOT_P2B_DESIGN.md` §13).

## Pilot P2b hotfix (2026-11-02)

- **Dispositions v1a (D-053a)** --- the three flagged singletons disposed; v1 unchanged. Packets exclude any undisposed
  would-be-attached group (`no_disposition`); v3a lists none.
- **Post-checks v2.1 (D-055a)** --- literature numbers trace to the cited groups (`checks_input.group_texts`); "80 °F"
  passes with `…-caveat-c1-024` cited, fails otherwise and in table sentences. Agent v3.1: rubric `source_ids`.
- **Packets v3a** --- drivers 8 in every packet with groups (v3: California 10, others 9). Doc:
  `PILOT_P2B_DESIGN.md` §12.

## Pilot P2b-final-prep (2026-11-02)

- **Run 0** (synthesis agent v2, Polaris `litsynth/run0_rung1`, 18:13 UTC): 2 rung-1 items, both `rejected_pre_review` on
  `numbers_untraced` only (rounded values; number-words undetected by v1). Superseded by agent v3; not ingested.
- **Dispositions (D-053)** applied at packet build (`litgroups.apply_dispositions`); groups file unchanged. 44 heat groups
  and all singletons have no row; no unlisted group reaches a packet; three singletons do.
- **Rank v3 + caveat filter (D-054)**; **descriptors DR-DESC-1 (D-055)** in every packet (`allowed_descriptors`,
  `checks_input.exact_values`); agent v3 + post-checks v2. EXECUTOR readings for confirmation: `PILOT_P2B_DESIGN.md` §11.
- **Packets v3:** rung 3 California 14 groups (10 / 4 / 0); New York, Washington, Alabama, NCA5 x 3: 12 (9 / 3 / 0);
  Florida rung 7: 14 (9 / 3 / 2 caveats). Top driver now "Observed increase in heat‑wave and drought frequency" (v2:
  "Prolonged heat increases fire or wildfire risk", now `not_about_family`).

## Pilot P2b-ingest (2026-11-02)

- **Run 2 verified and ingested** (`scripts/ingest_litgroups.py`, `src/climrr/litgroups_run2.py`; D-052). Every stated
  fact reproduced; `second_attempt_chunks` = `extreme_heat_v1.driver.c1`, `.driver.c2`, `fire_weather_v1.mechanism.c2`
  (each first failed `ids_exactly_once_pass`). `groups_enriched.jsonl` (`924a7b0d…a70a`): members with `LS-` ids,
  papers, canonical papers, geography v2 class; strengths recomputed, equal to the agent's for all 394 records.
- **Packets** (`build_synth_packets.py`, unchanged rules; index renamed `manifest.json`). Rung 1: no group; rungs 3/4/7:
  10 driver + 4 context (+ 4 caveat at rung 7); 4--5 multi-source each.
- **Workbook** `P2b_groups_v1.xlsx` (gitignored) / `P2b_groups_v1.csv` (tracked); `scripts/build_p2b_groups_review.py`.
- **Flagged:** heat-arm fire statements tagged `hazard_change_mechanism` lead the heat packets; `us_subregion`
  single-source statements outrank national multi-source groups (8d); packets 0004--0010 share nearly one driver set;
  105 one-member labelled groups; packet file names `PK-*` not `BI-P2B-*` (the pinned synthesis agent reads `PK-*`).

## Pilot P2b-fix (2026-11-01)

- **Rulings (D-047a, D-049, D-050)** logged and coded. No model call.
- **Geography v2 (D-047a).** `litgeo` v2 is the default; v1 is kept, and the P2b-prep builders pin it, so
  `region_strings_v1.csv`, `item_seeds_v2.jsonl`, `partitions_v1.jsonl` reproduce byte-identically.
  `scripts/build_region_strings_v2.py` -> `region_strings_v2.csv` + summary: 46 `us_subregion` (western 18,
  southeastern 16, eastern 5, ...), 81 `us_national`; 50 of 50 drops recovered (13 national, 37 subregion); 9
  us_national -> us_subregion. D-047's "148 rows" is 147 in the CSV and its summary.
- **Grouping agent v2 (D-049)** `litgroup_agent.py` `09edaa4e…f961`; template `ac135f00…2ae7`; filled heat
  `2c4a1dd0…f311`, fire `1134a308…b7c7`. `litsynth_agent.py` docstring paths only (`3b6c7ca9…f65f`; prompt unchanged).
  Both docstrings: run from `$CLIMRR_REPO_ROOT` at the pinned commit, `--out "$LITCOLLECT_ROOT_POLARIS/..."`.
- **Packets v2 (DR-SEED-RANK-2)** `synthpackets` v2; `build_synth_packets.py --selection` (no `--select`).
- **Selection (D-050)** `pilot_selection_v1.yaml` + `src/climrr/pilot_selection.py`; manifest amendment.
- **Partitions** `partitions_v1.jsonl` tracked, unchanged (`e8d2bb45…0f8b`): 11 partitions, 747 statements with ids
  and sentences --- the grouping run needs only the repo at the pinned commit.
- **Flagged:** SD2-TP1-00017 neither selected nor excluded with a reason; level-1 packets carry no group; rung-7
  caveats not filtered by claim type; `us_subregion` "western" statements rank above national ones for Southeast
  states; "Houston, TX, USA" -> us_national; "North America" scope-gated as in D-047.

## Pilot P2b-prep (2026-11-01)

- **Rulings (D-046, D-047, D-048)** logged and coded: `src/climrr/litindependence.py`,
  `litgeo.py`, `itemseeds_v2.py`.
- **Independence v2.** `scripts/build_independence_v2.py` reads the titles from the pinned
  run-2 tarball (hashes only) → `independence_v2.json`: 243 → 239 canonical papers (one
  same-SHA-256 pair, three same-title pairs; one of these "titles" is an institutional
  line). `clusters_v1b.jsonl`: multi-source 2, review 24, single 456, background 249.
- **Geography v2.** `region_strings_v1.csv`: 148 region x scope rows (133 strings).
  Exclusions: the ruling's five phrases + "Southeast Asia" (data) + "West Virginia"
  (collision); "Georgia" matched and flagged ambiguous. 50 statements with U.S.-wide
  strings under a subnational scope are `other` (observed, not changed).
- **Seeds v2.** `scripts/build_item_seeds_v2.py` → `item_seeds_v2.jsonl` (gitignored,
  pinned): 2,368 eligible (heat 1,316: level 3 1,300, level 4 16; FWI 1,052). 312 statements
  relevant to >= 1 pattern; 124 name a state or region.
- **Grouping agent** `litgroup_agent.py` v1 (`52bdc46e…a73e`; template `ca7fec4c…bfc9`) over
  `artifacts/litgroups/partitions_v1.jsonl` (11 partitions; ids and sentences only).
  **Synthesis agent** `litsynth_agent.py` v1 (`38edf074…134b`; prompt `87501540…ccd9`);
  packets `synthpackets.py` / `build_synth_packets.py`; post-checks
  `benchmark_items.synthesis_post_checks`. Both agents pinned in their tests, **not run**.
- **Shortlist.** `scripts/pilot_shortlist.py` → `pilot_shortlist_v1.csv`: 20 seeds (levels 1 x 3,
  3 x 9, 4 x 6, 7 x 2), at most 2 per state, no shortfall.
- **Escalated / flagged:** `deterministic_fail` is not a schema-v2 review status (failed items
  are `rejected_pre_review` with `deterministic_fail` in the history); the EXECUTOR choices in
  D-048 and `PILOT_P2B_DESIGN.md` §7; the named-place heat statements are mostly
  health / exposure findings.
- **Commits:** build `c1bb5e3`; evidence runs at `c1bb5e3` (`git_dirty: false`), outputs
  byte-identical. Pushed. Not merged.

## Pilot P2a (2026-11-01)

- **Run 2 ingested (D-044).** `litstatements_run2_evidence.tar.gz` (`7d907739…c414`)
  verified against every stated fact and ingested by `scripts/ingest_litstatements.py`
  into `artifacts/litstatements/run2/` (`manifest.json`; per-paper `result.json` as
  `papers/<id>.json`; `prompt_user.txt` / `response.json` hashed, not copied). Ids
  `LS-<item_id>-<nn>`; evidence roles core 379 / cited 106 / background-consensus 262 /
  unusable 271. Run 1 recorded as superseded. **All 21 parse errors stopped at
  `finish_reason: length` (3,500 tokens)**; the raw text exists in the delivered
  `response.json` (read for counts only). The corpus index has **no author, year or
  venue**: DR-LIT-IND-1 runs as `assumed_independent_distinct_ids`. Diagnostics: one
  byte-identical paper under two ids (239052352 = 257056592) and three more equal-title pairs.
- **Aggregation (D-045).** The work package's rule degenerated (one cluster per
  partition at every threshold, largest 114) --- escalated; **COORDINATOR ruling
  2026-11-01: DR-LIT-AGG-1 v2** (unigrams + bigrams, per-arm 15 % DF filter, IDF cosine,
  union-find at 0.30, no lexicon merge). 747 statements → **731 clusters, 721
  singletons**; 3 multi-source (one rests on the duplicate pair), 24 review-supported,
  455 single-source, 249 background-only; no cluster > 25 at any grid threshold.
  `scripts/aggregate_litstatements.py` → `clusters_v1.jsonl`; lexicons in
  `data/metadata/litstatements/`.
- **Seeds (DR-SEED-1).** `scripts/build_item_seeds.py` → `item_seeds_v1.jsonl`
  (gitignored, 58 MB, pinned in `item_seeds_v1_summary.json`): 2,812 seeds; **1,316
  eligible as written, 1,292 only through `LC-extreme_heat_v1-driver-071`** (the
  duplicate pair, relevant everywhere via a "national" Malaysia scope); **24 without
  it** (Florida heat index, via a heat-index / kidney-injury cluster); FWI 1,404 seeds,
  352 blocked, 0 eligible. **Escalated to the COORDINATOR** (D-045): duplicate ids as
  independent sources; non-U.S. national scope as U.S.-relevant.
- **Review.** `scripts/build_p2a_review.py` → workbook
  `artifacts/benchmark/review/P2a_clusters_and_seeds_v1.xlsx` (gitignored; stdlib writer,
  no new dependency) and the tracked SEEDS sheet `P2a_seeds_v1.csv`; generated doc
  [`LITSTATEMENTS_RUN2.md`](LITSTATEMENTS_RUN2.md).
- **Agent v3** (`litstatement_agent.py`, not run): `raw_response` / `raw_reasoning` /
  `finish_reason` in every `result.json`; system prompt unchanged (`fbedadd2…`). A
  re-run of the 21 papers would need a larger `--max-tokens` (not authorized, D-044).
- **Commits:** build `feac646`; evidence runs at `feac646` (`git_dirty: false`), every
  output byte-identical; report fields 10--15 in `PILOT_BENCHMARK_REPORT.md`.
- **Not done here:** no model call; no item generated; no column status, concept-map or
  compatibility change. Not merged, not pushed.

## Pilot P1 (2026-10-29)

- **GUIDANCE re-anchor ruling (D-041), PASS WITH ACTIONS** --- tracked as
  [`BENCHMARK_REANCHOR_GUIDANCE_RULING.md`](BENCHMARK_REANCHOR_GUIDANCE_RULING.md):
  validity = source-independent answerability + deterministic table facts +
  provenance-backed literature + explicit evidence strength + decomposed
  reference answer + Kaiyuan **and** mentor acceptance (A--F); ~10-item pilot
  authorized; the soft-QA objective is superseded.
- **Item schema v2** `data/metadata/benchmark/item_schema_v2.json` (pinned) +
  `src/climrr/benchmark_items.py` (leakage check; evidence-strength rules;
  `validity` A--F). *What ENSURE Is Doing* → `system_task`.
- **NCA5 regions** `data/metadata/geography/nca_regions_v1.yaml` (50 states + DC;
  pinned). **Source verification pending Kaiyuan** (NCA5 site unreachable from
  the EXECUTOR's machine; the artifact to check is named in the file). Table:
  49 State labels; DC and Hawaii absent; Hawai'i and U.S. Caribbean regions have
  no coverage.
- **Table patterns** `scripts/extract_table_patterns.py` → 2,812 patterns at
  state / NCA-region / control-cell level (rules DR-PT-001..008), evidence run at
  `8f06d2b` (clean tree). Doc [`TABLE_PATTERNS_V1.md`](TABLE_PATTERNS_V1.md)
  (generated). Reproduces P-STATE-1 and all 1,094 computable state-level Track D
  answers exactly. FWI summer value patterns `acceptance_blocked` (IC-006..010);
  state / region patterns provisional (IC-012). **D-042:** per-cell percent-change
  columns get no central value (no rank, tercile or largest-change season).
- **Literature-statement agent** `scripts/litcollect/litstatement_agent.py` (v1,
  pinned in its test; system prompt `998640ac…38cc8`); **not run**. Polaris
  invocation in `src/climrr/litstatements.py`.
- litstatement run 1 interrupted by Metis gateway timeouts (3/5 papers); agent
  v2 adds Sophia vLLM host, retries; rerun pending (D-043).
- **Flagged to the COORDINATOR:** rejected-example ids `C-199098498-03` and
  `C-53050065-03` are not in `softqa_run1`; D-042 needs confirmation; the
  NCA map needs Kaiyuan's source check before any region pattern is used in an
  accepted item.
- **Not done here:** no item generated; no model call; no column status,
  concept-map or compatibility change. Not merged, not pushed.

## Redesign 2026-10-29

- **Mentor meeting 2026-10-29** (owner-relayed; `docs/MENTOR_BRIEF.md`): the
  four 2026-10-28 soft-QA examples are "not the type of question we want to
  build" --- too specific to concrete numbers and details of the table and the
  papers; recorded `rejected_by_mentor: too specific` (ids not supplied).
- **Use case (D-035):** closed-book --- the model gets only the question; no
  question names the table, a cell, a paper, or "according to". The sources
  supply the answer key and its provenance.
- **Pivot (D-036):** items built from general patterns --- table-side patterns
  derived deterministically at state / multi-state / climate-region level;
  literature statements extracted by an agent and aggregated across papers
  (one paper = a citation, not a pattern). **C/G/T/S/D retired as a gate**,
  audit metadata only (`BRIDGE_ELIGIBILITY.md` §11).
- **Item schema (D-037)** from `ENSURE_Prompt Use Cases_v3.xlsx` (D-040,
  `d3471bfc…dee2`, not stored); **ladder v1 (D-038): proposed**, eight rungs,
  for mentor confirmation.
- **Tracks (D-039):** **Track D → table-pattern extractor; Track C →
  literature-statement extractor** (prompt to be rewritten); **Track A-next and
  Track B closed as superseded** (outputs remain evidence). Corpus: the 243
  place candidates and LITCORPUS-02 (1,308); prototypes kept as controls.
  GUIDANCE notified of the pattern-level bridge.
- **Design document:** [`BENCHMARK_REDESIGN_2026-10-29.md`](BENCHMARK_REDESIGN_2026-10-29.md)
  (one illustrative item, not generated).
- **Active task (next package): pilot of ~10 items.** Not started. Needs first:
  a magnitude-class rule; a D-037 machine schema; the rewritten Track C prompt.
- **Still blocking acceptance:** FWI columns (IC-006..IC-010), `State` / `NAME`
  (IC-011, IC-012) --- question 0 of the mentor brief.
- **Not done here:** no generation; no model call; no column status or
  `concept_map.yaml` change. Not merged, not pushed.

## Mentor-directed tracks (2026-10-22)

- **Mentor one-on-one 2026-10-22** (owner-relayed, recorded 2026-10-27 on
  `work/meeting-2026-10-22`): Q1--Q3 answered "good" (family-level table-side
  object with metric/scenario as provenance; state / multi-state /
  climate-region geography; cross-location comparison as a question type);
  **Q4 open**. Meeting log in `docs/MENTOR_BRIEF.md`.
- **Governing principle D-029 (soft-constrained QA):** LLM semantic matching
  permitted for linking and for drafting example QA pairs; exact table-side and
  paper-side provenance on every candidate; status `llm_candidate` until a
  deterministic consistency check and a human review; no LLM output enters the
  concept map, column statuses or compatibility rules. For Tracks C and D only,
  C/G/T/S/D is a recorded attribute, not the gate (`docs/BRIDGE_ELIGIBILITY.md`
  §10).
- **Track C run 1 --- ingested (2026-10-28):** diagnostic `softqa_run1`
  (`artifacts/softqa/run1/`, `manifest.csv` `c0c19369…b3d9`); every record maps
  onto schema v1. 243 papers, 193 proposals (68 papers with none), 103 pass /
  90 rejected (re-slice 76, place 10, concept 9 incl. combinations). v2-locator
  replay (`scripts/softqa_replay_locator.py`): of 76 re-slice failures 8
  normalized, 34 prefix_anchor, 34 not found. Triage → **review batch 01, 11
  candidates** (`artifacts/softqa/review_batch_01.json`), two of them FWI-held.
  Doc `docs/SOFTQA_TRACKC_RUN1.md`. Three work-package figures differ from the
  data (68 not 50; place 10 not 9; 34 prefix-anchor, 42 = total recoverable);
  5 passages over 700 chars --- flagged to the COORDINATOR. **Agent v2** tracked
  (system prompt `a44181ee…f319`, was `f2e493e1…54f5`); run 2 pending.
- **Track C --- schema v1 and protocol v1 frozen at `4fb887f`
  (D-030, D-033):** LLM-assisted grouping over the frozen 100 + 143
  LITCORPUS-02 place-candidate papers (`trackc_candidates_v1.json`, the 20
  M4-WP4 papers included); definitions only to the agent
  (`units_definitions_v1.json`: P-CELL-1, P-COUNTY-1, P-STATE-1 v2, F-FWI,
  F-HEAT), six candidate QA types; `scripts/litcollect/softqa_agent.py`
  (`159e2c5c…397c`, byte-identical); records in `candidate_schema_v1.json`;
  review by `docs/SOFTQA_REVIEW_PROTOCOL.md`. ALCF Metis `gpt-oss-120b`;
  Polaris, restartable. **COORDINATOR follow-up (D-033 addendum):** paper-wide
  term location accepted as a pre-check; **P-CELL-1 / P-COUNTY-1 candidates
  cannot reach `accepted` until the FWI columns are owner-confirmed** (mentor
  brief, question 0); P-STATE-1 definition names its metric (105 °F; units file
  re-pinned `0cf496a1…282e`).
- **Track D v1 --- designed; dry run done (2026-10-28; D-031, D-033, D-034):**
  `data/metadata/templates/slots_v1.yaml` (every value with `source` and
  `authorization`, tested) and `templates_v1.yaml` (18 templates); generator
  `src/climrr/templates.py` + `scripts/generate_template_questions.py`, run at
  `7995cc3`. Exhaustive enumeration over the two governed families (FWI summer
  value; heat-index days above 95/105/115/125 F), the P-CELL-1 cell, the
  P-COUNTY-1 county and 49 states, three period pairs, RCP8.5. **5,217
  questions: 3,186 computed, 498 not computable, 1,533 blocked.** FWI blocked
  (value columns `inferred_candidate`); RCP4.5 realized by no governed column, so
  the scenario-comparison template is not computable; `State` is
  `inferred_candidate` (IC-012) --- state answers computed and tagged provisional
  by owner decision (D-034), escalated. Prototypes P-CELL-1, P-COUNTY-1, P-STATE-1
  reproduced exactly (FWI in audit mode, never in the questions). Doc
  `docs/TEMPLATE_QUESTIONS_V1.md` (generated). **Retrieval not yet run; no model
  call; no QA accepted.** Report `reports/milestones/TRACKD_TEMPLATES_REPORT.md`.
- **Deprioritized:** Track A-next (unit-granularity diagnostic) and Track B
  remain GUIDANCE-authorized items but sit **behind** Tracks C and D.
- **GUIDANCE notice sent:** 2026-10-27 --- informed and asked for guardrails,
  not approval (the tracks are mentor-directed). **Guardrail ruling received:
  2026-10-27** --- PASS WITH ACTIONS, guardrail update only (D-033).
- **GUIDANCE guardrails (D-033, 2026-10-27):** PASS WITH ACTIONS ---
  candidate generation → deterministic checks → human review → accepted QA;
  one reviewer by default, second for ten high-risk cases, adjudication on
  disagreement; agent sees definitions only; no unverified column even as a
  query term; C/G/T/S/D audit, not gate.
- **Not done here:** no model call; no QA generated; no column status changed;
  index 117 unlabeled; `concept_map.yaml` unchanged. Not merged, not pushed.

## Where things stand --- GUIDANCE ruling D-028, Track B run 2 (2026-10-21)

- **PASS WITH ACTIONS, diagnostic only**, reviewed head `ea2f2ea`; ruling
  tracked as `docs/TRACKB_STAGE2_RUN2_GUIDANCE_RULING.md` (on `KNOWLEDGE_FILES`).
  Run 2 is **"TRACKB-SURVEY-RUN2 — family-level diagnostic coverage survey"**,
  never ontology generation. **Merge authorized** (Kaiyuan merges); not pushed.
- **Three-level coverage reporting is standing** (Level 1 dictionary-measure
  diagnostic coverage; Level 2 governed concept-map family coverage; Level 3
  model-proposed candidate-family diagnostic coverage): never ranked or combined;
  Level 2/3 never attributed to a Level-1 threshold measure
  (`docs/CONCEPT_COVERAGE_SURVEY.md` finding 5).
- **Track A-next** at the governed concept-map family level: `fire_weather_index`,
  `heat_index`; metric and scenario as provenance; geography a deterministic
  supported aggregate (`docs/BRIDGE_ELIGIBILITY.md` §9). `fire_risk`,
  `fire_danger`, `hydrology`, temperature-for-degree-days, `extreme_heat_days`,
  `heat_wave_days` are **not** approved unit families; the five ungoverned
  families get no units until a separate governance decision. **No concept-map
  change.** Normalization machinery accepted (0 firings acceptable).
- Run-2 host/environment recorded as **`owner_confirmed`** (polaris-login-01;
  conda/2026-10-01 + globus_env); **Python patch version `unknown`** (run 1's not
  copied); `data/manifest.json` amended, no hash changed.
- **Track B paused** after merge until mentor feedback (2026-10-22); **no run
  3**; reopens only via a governance package. Mentor brief: GUIDANCE's key
  question is question 1. **QA not authorized.**

## Where things stand --- Track B run 2 executed and ingested (2026-10-21)

- **Run 2 executed on Polaris** by Kaiyuan (20:02--20:18 Z, `--mode family`,
  `gpt-oss-120b`); log pins verified (driver `f929ab6a…`, prompt F `7097c86c…`,
  table `80a5e0e3…`, inventory, clause, index; 120,050 context documents).
  Ingested as **`TRACKB-SURVEY-RUN2`**: 132 files, `manifest.csv` **`1182deea…c363`**,
  under `diagnostics`; **run 1 untouched** (`74ba7d7c…125d`, test). Login node,
  environment and Python not recorded in the run outputs.
- **14 rows `ok`; every family `status: candidate_family`** (hypotheses, not
  approved). 112 forms, 112 searched, 0 over cap; **no normalization rule fired**.
- **Finding --- three coverage levels:** measure phrases **0--2** (heat-index
  measures); concept-map family terms **548** (FWI group) / **1,080** (`heat
  index`); model-proposed families **2,681--143,266**, often broader than the
  measure (`hydrology` with `moisture`; `temperature` with `heat`, `cold`;
  FWI families from non-concept-map terms; thresholds on `hot days`). No family
  count attributed to a measure. Doc: `docs/CONCEPT_COVERAGE_SURVEY.md`.
- Mentor brief (2026-10-22): the three-level sentence; concept-map counts for
  FWI and heat index only (the other five families have no concept-map entry).
- **Next:** GUIDANCE review of run 2. **QA not authorized.**

## Where things stand --- Track B run 2 driver (2026-10-21)

- **`survey_driver.py` v4** (`f929ab6a…af9f`): `--mode measure` (default) is v3,
  byte-identical outputs (test); `--mode family` = prompt F (`7097c86c…7931`),
  `family.json` `status: candidate_family`, frozen table applied before the
  sanitizer (originals kept, rule ids; 10 words for a normalized form, 6
  otherwise), family counts beside run-1 measure counts, never conflated.
  `run_query.py` v3 unchanged. Context-cache and run-1 checks fail closed.
- **Disclosed choices for the COORDINATOR:** measure-mode normalization opt-in
  (`--normalize`) to keep v3 byte-identity; Polaris invocation from
  `$LITCOLLECT_ROOT_POLARIS` with `PYTHONPATH="$CLIMRR_REPO/src"` (relative paths,
  as run 1). Knowledge list gains `LITERATURE_WP4_READING.md`,
  `DICTIONARY_CONCEPTS.md`. **Run 1 unchanged; nothing executed; QA not authorized.**

## Where things stand --- GUIDANCE ruling D-027, pre-merge bookkeeping (2026-10-20)

- **D-027: PASS WITH ACTIONS** for Track A (M4-WP4 / M5-WP4, reviewed `c0be540`;
  bounded zero of 354 accepted) and Track B (Stage 2 run 1 **PASS as diagnostic**,
  reviewed `2331e19`). Ruling: [M4_WP4_TRACKB_GUIDANCE_RULING.md](M4_WP4_TRACKB_GUIDANCE_RULING.md).
  Both merges authorized after bookkeeping; **Kaiyuan performs them**.
- **Track B bookkeeping (this branch):** D-027 logged; orthographic table
  `normalization_table_v1.yaml` (N-1 … N-7) frozen and pinned, driver unchanged;
  survey doc carries the B3 sentence and the run-2 side-by-side note; Polaris
  Python patch `unknown`; mentor brief for 2026-10-22 (seven discussion families,
  questions a--c). **Track A bookkeeping** is on `work/m4-wp4-adj` (`a7479bb`), now merged into this branch.
- **Next (not started):** Track A-next unit-granularity diagnostic; Stage 2
  run 2 at family level after a driver update. **QA not authorized.**

## Where things stand --- Track B survey run 1 (2026-10-20)

- **Run 1 executed on Polaris** (`polaris-login-01`, 21:54--22:09 Z; `gpt-oss-120b`
  on Metis) from untracked copies whose SHA-256 equal the tracked **v3** tools,
  after an aborted first attempt (offsets stage, >3 h; no outputs kept). v3 = an
  opt-in `--no-hits` in `run_query.py`, passed by the driver; logged in D-026.
- **Ingested as diagnostic `TRACKB-SURVEY-RUN1`**: 122 files, `manifest.csv`
  `74ba7d7c…125d`, pinned under `diagnostics` (not `external_corpora`); the 12
  header-only `topical/hits.csv` not copied. Every row's counts re-derive from its id
  files (test). **12 `ok`, 2 `error`** (DC-011, DC-013: every proposed phrase had
  `°`/`>`, so no searchable phrase; the model answered).
- **Facts** (diagnostic coverage counts, not prevalence): DC-007 topical set =
  the LITCORPUS-02 fire diagnostic, **548 = 548, same ids**; DC-001/002/003 are
  99.6--100 % bare `temperature` / `precipitation`; heat-index measures DC-009--014
  reach **0--2** vs **1,082** for the family group (`heat index` alone 1,080).
- **Open for GUIDANCE:** Q-a (family-level run 2), Q-b (thresholds family-level
  only), Q-c (sanitizer normalization). Nothing moved in `concept_map.yaml`, no
  column status, index 117 unlabeled.

## Where things stand --- Track B Stage 2a (2026-10-20)

- **Stage 2a inventory built** (diagnostic, D-025): `data/metadata/dictionary_concepts.yaml`,
  **14** concepts at measure level (D-026, Kaiyuan's answer to an EXECUTOR escalation),
  **0** `listed_only`; every name and passage an exact slice of one page's pypdf 6.18.0
  text; `family_hint` all null; `verified_columns` all empty (no verified column has a
  resolution record). **No column status moved; index 117 unlabeled.**
- **Survey context clause v1** (diagnostic) tracked and pinned; **revised
  `survey_driver.py` (`877fec47…7155`)** and `probe_alcf_inference.py` tracked
  byte-identical to the delivered files, tested against a mock server. Candidates are
  inert (`docs/BRIDGE_ELIGIBILITY.md` §7). **D-026 confirmed by the COORDINATOR.**
- **Driver behaviour to know before the Polaris run:** 7 of 14 stored dictionary names
  are not searchable; DC-001/002/006 get parenthetical-stripped variants (DC-001/002
  both search bare `temperature`); the four threshold concepts (shared passage) rely on
  model terms only. A failing concept gives a `status: "error"` row and the run
  continues; error rows are not retried on restart.
- **Next:** Kaiyuan runs 2b/2c on Polaris with the pinned driver; GUIDANCE reviews.

## Where things stand --- M4-WP4 adjudication and M5-WP4 (2026-10-20)

- **Branch `work/m4-wp4-adj`** (not pushed, not merged): merge of the blind reading
  `d90595c`; scan fix `90d55fc`; **adjudication `6c856e2`**; **M5-WP4 freeze `220ca84`**
  (before the matrix); matrix `8436c25`; reports and state in the head commit.
- **Scan fix:** `72617da` failed the secrets/paths scan (2 hits, a credential-class word
  in the `wp4_claim_screens.py` docstring, embedded in its JSON) although its report said
  0. Reworded; `wp4_claim_screens.json` `4fec0b51…` → `125a566d…`, counts unchanged.
- **Adjudication (D-019 rules; adjudicator = reader 1):** both readings pinned and tested
  against their commits; 300 + 377 spans re-slice, 0 failures. Scope **20/20**.
  **50 aligned, 33 reader-1-only, 35 reader-2-only.** Tiers **A 3, B 47, C 68**; no
  override; 1 `unresolved_tie` (`LIT2-000203-C2`, claim_type). New **rule 3-role**
  (geography role by class, more conservative adopted); new class `cited_study_area`.
  `LIT2-001075` prior exposure recorded. Hit precision carried: blind role vs reader-1
  place-hit class --- 5 agree, 1 disagree, 17 not comparable (of 23).
- **M5-WP4** (118 claims × P-CELL-1, P-COUNTY-1, P-STATE-1 v2 = 354): **0 eligible**.
  Concept family-level 12 (8 claims); geography compatible 2 (bare `California` vs
  P-STATE-1, concepts not in a pilot family), role-gated 2 (contextual); incompatible 57
  (T-2 48, G-2 9); scenario `not_evaluable` 354/354, **named scenario 0**. **G-R** (role
  gate) and the granularity reason live in `m5wp4.py`; `compat.py` unchanged.
  **SHI:** `LIT2-001160-C4` × 3 flagged `possible_collision`, no mask.
- **Open for GUIDANCE:** criterion 16 (blind base held hits + prototypes; put to
  Kaiyuan); rule 3-role order and `cited_study_area`; SHI; background-citation
  eligibility; G-2 on a continent list naming North America (`LIT2-000786-C1`).
- Documents: [LITERATURE_WP4_ADJUDICATION.md](LITERATURE_WP4_ADJUDICATION.md),
  [M5_WP4_COMPATIBILITY.md](M5_WP4_COMPATIBILITY.md),
  [../reports/milestones/M4_WP4_REPORT.md](../reports/milestones/M4_WP4_REPORT.md),
  [../reports/milestones/M5_WP4_REPORT.md](../reports/milestones/M5_WP4_REPORT.md).

## Where things stand --- M4-WP4 reader-1 reading (2026-10-19)

- **On `work/m4-wp4-read` only** (from `38116a0`; not pushed, not merged). The blind
  reader must work from `main` without this branch, the hit files or the prototypes.
- **Phase A:** sample = manifest; 20/20 source files matched before any decode.
  `LIT2-001075` = `LIT-001536` (read in M4-WP2) carries `prior_exposure`; no WP2
  artifact or bridge file opened.
- **Phase B (frozen `e0857aa`):** 19 `in_scope_hazard`, 1 `ambiguous` (`LIT2-000803`);
  **83 claims** (59 finding, 19 background citation); 300 spans exact.
- **Phase C (after reading):** concept hits substantive in **6** items (fire 2, heat 4),
  incidental 13, collision 1 (`001160`, "standardized heat index"); every bare `fwi`
  is the fire index. Place hits study-area in **8** items; `california` is an
  affiliation in 2 items (UC Irvine; Palmdale flight base); `stephens` is a citation
  surname (1 item); `oklahoma` study-area in both its items.
- **Screens (not compatibility):** US geography 42 claims; pilot family term in
  `concept` 8 (1 = the SHI collision); named scenario **0**.
- Documents: [LITERATURE_WP4_READING.md](LITERATURE_WP4_READING.md),
  [../reports/milestones/M4_WP4_REPORT.md](../reports/milestones/M4_WP4_REPORT.md)
  (fields 1--9; 10--15 pending).

## Where things stand --- M4-WP3 closeout and M4-WP4 sample (2026-10-19)

- **D-025: M4-WP3 PASS WITH ACTIONS** on `6b2b5a6`. LITCORPUS-02 is the working
  concept-first **candidate** corpus (not representative); LITCORPUS-01 stays the
  pilot, sectionization closed; Q22 open, not a blocker; matcher difference a
  disclosed limitation (no source-effect estimate).
- **Concept map:** `fire-weather index`, `canadian forest fire weather index`,
  `canadian fwi`, `heat-index` are `approved_lexical` (C-2 participates);
  `extended heat index` is `approved_family_term` (collection / retrieval only,
  masks the `heat index` inside it, never C-2, never metric). Frozen WP2 terms
  and M5-WP2 inputs keep their pre-D-025 hashes; the M5-WP2 matrix reproduces.
- **M4-WP4 sample frozen before reading** (`58e0fd6`): fire `LIT2-000185`,
  `000366`, `000499`, `000560`, `000673`, `000786`, `001063`, `001157`, `001236`,
  `001308`; heat `LIT2-000084`, `000203`, `000315`, `000470`, `000662`, `000803`,
  `000927`, `001075`, `001160`, `001293`. **`LIT2-001075` = `272852900` =
  LITCORPUS-00 `LIT-001536`**, already read twice in M4-WP2 --- kept (no manual
  replacement); for the reading package to handle.

## Where things stand --- M4-WP3 concept-first provenance (2026-10-19)

- **Mentor direction (D-020) and two GUIDANCE rulings (D-021, D-022) logged.**
  Concepts first, then collection; no US place in collection; year / venue /
  authors `unknown`; diagnostics are never a corpus; **R-FWI-1**: bare `FWI`
  admits only with a same-document fire-weather disambiguator, `FWI` stays in
  `concept_map.yaml` (hash unchanged, tested).
- **LITCORPUS-01-conceptfirst-v1** (S2ORC shard, 54,081 records *as reported by
  the tool team*): **4** fire, **10** heat; diagnostics 13 / 11; 2 of the 4 fire
  papers are FWI collisions. **R-FWI-1 retroactively (Polaris, `968e7ba`): 2 of 4
  admitted** (`134165809`, `188013273`); the two excluded are the two collisions.
  Sectionization deferred for GUIDANCE.
- **LITCORPUS-02-conceptfirst-705k-v1** (D-023 source, `full_705k_v2_filtered.zip`
  from JL, 186,346 files; filter unknown, Q22): same queries byte for byte;
  fire raw 495 → **448**, heat **861**, overlap 1 (`270275181`), union
  **1,308** with frozen `LIT2-000001…001308`; 10 redundant exact-byte copies,
  kept. LITCORPUS-00 is wholly inside the source (1,918/1,918); 4 + 10 of it in
  the arms, byte-identical. **100 directories, not 101** (no `63`).
- **Geography preflight frozen, unread:** `( oklahoma OR stephens OR california )`
  → 16,457 source docs; candidates **fire 100** (CA 96, Stephens 10, OK 3),
  **heat 143** (CA 136, OK 13, Stephens 3), first-hit locations recorded. Role
  of each place term unknown until reading.
- Documents: [LITCORPUS01_SHARD_PILOT.md](LITCORPUS01_SHARD_PILOT.md),
  [LITCORPUS02_PROVENANCE.md](LITCORPUS02_PROVENANCE.md),
  [BRIDGE_ELIGIBILITY.md](BRIDGE_ELIGIBILITY.md) §5,
  [../reports/milestones/M4_WP3_REPORT.md](../reports/milestones/M4_WP3_REPORT.md).

## Where things stand --- M4-WP2 adjudication and M5-WP2 (2026-10-08)

- **Two readings of the four, adjudicated** by the WP1b rules: scope agrees
  4/4; 13 aligned pairs (6 `independently_confirmed`, 7 `adjudicated_modified`),
  7 reader-1-only, 6 blind-only; **tiers A 6, B 7, C 13**; no override. The
  adjudicator is reader 1. The one pilot-term claim (`LIT-000519-C5`, "FWI"
  background) was **not** found by the blind reader --- tier C.
- **M5-WP2 positive-case run** (inputs frozen at `59880d7` before the matrix):
  26 claims × P-CELL-1, P-COUNTY-1, **P-STATE-1 v2** = 78 pairs. **0 eligible.**
  Concept positive 2 (family-level "FWI", no geography → `related_insufficient`);
  geography compatible **0** (closest: "Dewey County, NW Oklahoma"; "California,
  Arizona and Nevada"; inferred "Oklahoma and Texas panhandles"); scenario
  `not_evaluable` 78/78; 3 `incompatible` (T-2, a 2020-2023 prison-heat finding).
- **Criterion 6 not verifiable from artifacts**: the blind branch never held
  reader 1's outputs, but its base holds the hit list and prototypes and its
  summary has no protocol disclosure --- put to Kaiyuan.
- **For the mentor (2026-10-09)**: [MENTOR_REPORT_2026-10-09.md](MENTOR_REPORT_2026-10-09.md)
  --- plain language, three questions.
- Documents: [LITERATURE_WP2_ADJUDICATION.md](LITERATURE_WP2_ADJUDICATION.md),
  [M5_WP2_COMPATIBILITY.md](M5_WP2_COMPATIBILITY.md),
  [../reports/milestones/M4_WP2_REPORT.md](../reports/milestones/M4_WP2_REPORT.md),
  [../reports/milestones/M5_WP2_REPORT.md](../reports/milestones/M5_WP2_REPORT.md).

## Where things stand --- M4-WP2 reading, Phase 1, and D-019 (2026-10-08)

- **D-019 recorded** (GUIDANCE, placed by Kaiyuan): WP1b PASS WITH ACTIONS; WP2
  retrieval PASS with a sample of **4**; evidence tiers; C-2 revised; reading of
  the four authorized. Open cleanup: P-CELL-1/P-COUNTY-1 baseline citations.
- **Evidence tiers** on the WP1 adjudicated set: **A 1, B 18, C 10** (C = the
  five scope-contested `LIT-000571` claims, three reader-1-only, two
  blind-only). A test proves the records changed only by `evidence_tier`.
- **C-2 revised**: an approved family term occurring, boundary-aware, inside the
  claim's concept value → `compatible_at_family_level`, with term, span and
  decision id; same matcher as retrieval. `"heat index trends"` matches;
  `"urban heat island"`, `"wildfire smoke exposure"`, `"FWIs"` do not. Internal
  whitespace is now matched exactly (a double space no longer matches).
- **Reader 1 read the four** (all `in_scope_hazard`, 5 claims each, 20 total),
  claims built before the hit list was opened. **Hits after reading: 26
  substantive, 35 incidental.** `Stephens` is an author surname; `California`
  is never an affiliation; **all 11 `FWI` hits in `LIT-001501` are a
  fractional water index (soil moisture)**; only `LIT-000519`'s FWI hits are
  substantive (a literature review).
- **Screens:** 11 claims name a US place (5 explicit); **1** has an approved
  pilot term in its concept field (`LIT-000519-C5`, "FWI", background,
  geography `unknown`); **0** name a scenario. No compatibility run.
- Documents: [LITERATURE_WP2_READING.md](LITERATURE_WP2_READING.md),
  [../reports/milestones/M4_WP2_REPORT.md](../reports/milestones/M4_WP2_REPORT.md)
  (fields 1--9; 10--15 pending).

## Where things stand --- M4-WP1b comparison and adjudication (2026-10-08)

- **Both readings frozen and pinned.** The blind records equal their `87bce48`
  blobs (test); every span of both readings --- 96 + 85 --- re-slices from the
  hash-verified sources, **0 failures**. Neither reading was edited.
- **Scope agreement 6/10.** Agreement on the five papers both read as in scope
  and on `LIT-000761` (both `ambiguous`). All four disagreements are reader 1
  `off_topic`/`in_scope` vs reader 2 `ambiguous`: three become `ambiguous`
  (R1c; no first-pass claims there), and **`LIT-000571` becomes `in_scope_hazard
  (contested)`** --- its five claims are `adjudicated_modified`, "scope
  contested by blind reader"; the blind reader had rejected the passages under
  two of them.
- **Claims: 19 aligned, 8 reader-1-only, 2 reader-2-only.** Geography agrees
  least (5/19 exact), almost entirely on the tag (explicit vs inferred for the
  same place); scenario agrees 19/19 (all `unknown`).
- **Statuses (29 claims): 1 `independently_confirmed`** (`LIT-001141-C1`),
  **23 `adjudicated_modified`**, **5 `single_reader_provisional`** (3 first-pass,
  2 new `blind_reader_only`), **0 `rejected_on_review`**. One unresolved tie
  (`LIT-000381-C3`, claim_type); one post-rule override (J-1, smoke-exposure
  regimen kept in `experimental_condition`). Originals untouched; adjudicated
  set in `artifacts/literature/wp1_claims_adjudicated/`.
- **Rule 3 was operationalised as span-limited trimming** (report field 12):
  adopted values hold only what both readers support and the cited span states.
- **Field 13: the premise stands.** A lexical screen of all 48 recorded claims
  finds no pilot concept term, no US place term and no non-`unknown` scenario in
  either reading; the blind reader found nothing of that kind reader 1 missed.
- **The adjudicator is reader 1** (prototype-exposed). GUIDANCE may require a
  third party for the contested items.
- Documents: [LITERATURE_WP1B_ADJUDICATION.md](LITERATURE_WP1B_ADJUDICATION.md),
  [../reports/milestones/M4_WP1B_REPORT.md](../reports/milestones/M4_WP1B_REPORT.md).

## Where things stand --- M4-WP2 retrieval and D-018 closure (2026-10-08)

- **M5-WP1 closed: PASS WITH ACTIONS, machinery validation only (D-018).** Its
  inputs and matrix are pinned by test at their reviewed hashes.
- **P-STATE-1 v2** adds baseline 1995-2004 and future 2085-2094, citing
  dictionary lines 101-102 with P-CELL-1's status for the same labels; no
  ClimRR value changed. Found on the way: **P-CELL-1's own baseline window
  cites no year span** (IC-006 lists none) --- the years are not in doubt,
  but the citation chain is thinner than the record suggests.
- **`data/metadata/concept_map.yaml`**: `fire_weather_index` ("fire weather
  index", "FWI") and `heat_index` ("heat index") as **families**,
  `approved_lexical` by COORDINATOR; `fwi_seasonal_value` and
  `heatindex_days_above_105F` as **metrics**, `proposed`, **no terms**. Rule
  **C-2** gives `compatible_at_family_level` --- never `compatible` --- by exact
  membership, and only when a concept map is passed.
- **`bridge.py`**: candidate eligibility and a closed relation vocabulary;
  unknown scenario or a family-level concept can never be `supporting`.
  Defined, tested, applied to nothing.
- **WP2 retrieval**: 6 frozen terms; 1,918 items scanned; 18 with a concept
  hit, 172 with a place hit, **4 with both**. **Pool 4 < cap 12**; all four are
  candidates: `LIT-000166`, `LIT-000519`, `LIT-001501`, `LIT-001536`. Terms
  not loosened. **No candidate read.**
- Documents: [LITERATURE_WP2_CANDIDATES.md](LITERATURE_WP2_CANDIDATES.md),
  [BRIDGE_ELIGIBILITY.md](BRIDGE_ELIGIBILITY.md),
  [../reports/milestones/M4_WP2_RETRIEVAL_REPORT.md](../reports/milestones/M4_WP2_RETRIEVAL_REPORT.md).

## Where things stand --- M5-WP1 (2026-10-08)

- **All 81 pairs (27 claims × 3 prototypes) evaluated once each, by rule.** Each
  pair has five judgments --- concept, geography, time, scenario, direction ---
  each `compatible` / `incompatible` / `not_evaluable` with a rule ID, both
  compared values (raw and derived, each with its derivation rule) and a reason.
  No embedding, no similarity, no model judgement. Inputs frozen by file and
  record hash (`m5wp1_inputs.json`, `bc22b4fa…`) before any comparison code.
- **Counts:** concept 0/0/81, geography 0/39/42, time 0/14/67, scenario
  0/0/81, direction 0/0/81 (compatible / incompatible / not_evaluable).
  **0 pairs all-compatible.** 39 pairs carry ≥1 `incompatible`: **G-2** (a named
  country outside the US --- China, India, Tajikistan, Australia) ×39 and
  **T-2** (a `finding` whose explicit year range ends before 2045) ×14; every
  T-2 falls on a pair G-2 already marks. **42 pairs fail only by being
  `not_evaluable`.**
- **The positive path works on fixtures:** a synthetic claim against the real
  P-COUNTY-1 and P-CELL-1 records is `compatible` on all five (tested).
- **Zero is structural under these rules.** No concept mapping is approved, so
  C-1 can match only a claim concept that *is* a canonical ID; and `scenario` is
  `unknown` 27/27. No real claim could have been all-compatible. **A
  relevance-guided M4-WP2 under the same rules would also give zero** --- a
  concept-mapping decision is needed first; put to GUIDANCE in the report.
- **P-STATE-1's record carries no year window** ("Historical" / "End-Century"
  only), so its time judgment is always `not_evaluable`; windows were taken from
  the record, not imported.
- Only the bounded conclusion is drawn: *"No fully compatible pair was found
  under the current deterministic rules in this fixed provisional pilot set."*
- Documents: [M5_WP1_COMPATIBILITY.md](M5_WP1_COMPATIBILITY.md),
  [../reports/milestones/M5_WP1_REPORT.md](../reports/milestones/M5_WP1_REPORT.md).

## Where things stand --- M4-WP1 (2026-09-29; closure 2026-10-08)

- **GUIDANCE: PASS WITH ACTIONS (D-017)**, on `7ded08e`. The 27 claims are
  **single-reader provisional** --- usable to test compatibility machinery,
  not accepted literature evidence. Excerpts stay, as **minimal evidence
  windows** with hash + offsets authoritative. The scope rule and both
  borderline calls are accepted. **A blind second reader over all ten papers
  is required** before any claim is accepted M5 evidence (planned as
  **M4-WP1b**). A relevance-guided M4-WP2 needs the ruling's five conditions,
  and its retrieval rule returns to GUIDANCE after M5-WP1.
- **Closure, done:** laboratory treatment levels moved from `scenario` to a new
  `experimental_condition` dimension; **`scenario` is `unknown` in 27 of 27
  claims**. Every claim carries `claim_validation_status:
  single_reader_provisional`. All 96 span locators and hashes are unchanged.

- **Ten corpus items were sampled by rule, frozen, and then read in full.** The
  sample reads only ids and duplicate groups from the frozen manifest; it was
  committed (`6f9006c`, 05:17:40Z) before the first file was opened (05:18:25Z).
  **Ten items, deterministically sampled, for workflow validation; not
  representative of the corpus.**
- **The JSON has no shared schema.** Every file is a flat object of strings
  whose keys are section headings; all ten key sequences differ. `title` is
  missing once and holds a non-title twice (a journal name; a page header).
- **Outcome:** 6 `in_scope_hazard` → `claims_extracted` (27 claims), 3
  `off_topic`, 1 `ambiguous_only`. 3 claims carry an `inferred` dimension, each
  with its support span. 22 rejected or ambiguous passages are kept. No claim
  states an emissions scenario (at `7ded08e` the two `LIT-000191` treatment
  levels sat under `scenario`; D-017 moved them).
- **Every one of 96 evidence spans re-slices exactly** from the decoded source:
  zero-based, half-open `[start, end)` code-point offsets on the unnormalized
  string, computed by exact search, never typed. A combining macron in a place
  name stopped the build once --- the check working.
- **The reading is the EXECUTOR's, once**, and the EXECUTOR is a language model
  that had built the prototypes. The code reads no prototype, family or query
  (tested); the reader's prior exposure is disclosed, not claimed away. For
  GUIDANCE: whether a second, independent reader is needed before M5, and
  whether tracked verbatim excerpts (96 short quotations) are acceptable ---
  both answered in D-017.
- Documents: [LITERATURE_WP1_PILOT.md](LITERATURE_WP1_PILOT.md),
  [../reports/milestones/M4_WP1_REPORT.md](../reports/milestones/M4_WP1_REPORT.md).

## Where things stand --- M4-WP0 (2026-09-28)

- **The literature corpus has arrived and is pinned, unopened.** JL supplied a
  folder (`00`) of **1,918 `.json` files, 78,798,270 bytes**, and the Boolean
  query it was collected with. The folder stays external, at
  `literature_corpus_root` in the untracked config. Every file was read as raw
  bytes for SHA-256 and size and **for nothing else** --- one `rb`-only reader,
  with runtime and AST tests that nothing decodes or parses. **0 zero-byte files;
  1 exact-duplicate pair** (`LIT-001483`, `LIT-001484`), identified, not removed.
  Ids `LIT-000001`… are frozen; a re-run verifies and fails on any change.
- **The corpus identity for later packages** is the SHA-256 of
  `artifacts/literature/corpus_manifest.json`,
  **`3281aa724f9fd8e01975b8031861d7b2f30179f3d1ef1f9e3bf369006dd5f04a`**,
  recorded in `data/manifest.json` under `external_corpora` with a
  timestamp-free content identity beside it.
- **The query is pinned**: `data/metadata/literature_query.txt`, SHA-256
  **`5a7ddf53…e1e5`**, 2,292 bytes, byte for byte as received. Platform,
  execution date, export date and completeness are **`unknown`** --- Q19–Q21,
  for JL, not the mentor.
- **The query has eleven hazard groups, not ten** as the work package said ---
  reported as found. 80 hazard terms, 22 context terms. **It carries no
  scenario, horizon, US state, postal code, county, tract or USA term** (three
  absence rules, 0 hits) --- verified only against those lists, and a finding
  about the query, not about any paper.
- **Query-scope coverage, not corpus coverage.** Each prototype's concept terms:
  **1 exact, 0 normalized, 3 absent** (`fire weather`, `fire weather`,
  `heat index`). All four family names absent. **9 of 11 query hazard groups
  have no pilot counterpart.** `inferred_conceptual_relationship` is defined and
  cannot be emitted.
- **Kaiyuan opened one file before the inventory**; it appeared off-topic (urban
  surface water, Wuhan). An observation from one file, not a corpus property ---
  M4-WP1's sample should expect off-topic items.
- **`!artifacts/literature/` was added to `.gitignore`**, because the corpus
  rule `literature/` caught the path the work package names. The corpus rule is
  unchanged.

## Where things stand --- M1 (carried forward; unchanged by M4-WP0 except as marked)

- **The M1 problem changed shape and the project followed it.** R-001 (2026-09-10)
  established that **no further documentation exists** --- no newer dictionary,
  no assembly document, no release note --- and R-002 gave a direction rather
  than any per-column answer. D-010, now decided, is the response: interpret a
  small subset, name the inference as inference, and let the data owner confirm
  it on worked examples.
- **A fifth status exists and twenty columns hold it.** `inferred_candidate` is
  **strictly below** `owner_confirmed` and `verified_from_dictionary` and is
  settable **only** by a column-specific record in the new tracked
  `data/metadata/inferred_candidates.yaml`. The dictionary rules never emit it,
  the EXECUTOR candidate maps cannot produce it, and `validate_resolution`
  refuses it by name --- **a resolution record can never assign it**, and it can
  never overwrite a stronger status. A record with no dictionary spans, or with
  no reasoning, is refused.
- **Status counts are now 21 / 0 / 20 / 130 / 28 / 76** --- verified,
  owner-confirmed, inferred, partially resolved, unresolved, structurally
  observed only. `status_diff.py` attributes all 20 changes to an IC-record and
  D-011, with 0 invariant violations. **Nothing reached `owner_confirmed`; the
  count there is still zero and stays there until the mentor answers.**
- **The pilot subset is 41 of 275 columns** in four families --- heat index (Q14),
  summer fire weather (Q13), a location anchor (Q10), and three `tempmaxann`
  columns that make the Q1 stem assumption concrete. It contains **every**
  `verified_from_dictionary` column in the file and then the minimum needed to
  make those readable. **The other 234 columns are untouched**, at their WP1
  baseline. See `docs/PILOT_SUBSET.md` for the rationale and the exclusions.
- **Three example records are built and ready for the mentor**, from rows 0, 13
  and 147, picked by rules that look only at whether cells are populated ---
  never at how large a value is. Each keeps raw bytes, recorded semantics and
  generated prose in three layers; the prose is produced **by template** from the
  semantics, and every clause resting on an inference is wrapped
  `[provisional: ...]`, with the build failing if one is not.
- **The answer sheet was not reviewed** at the one-on-ones of 2026-09-17 or
  2026-09-24 (R-003, *new*). It remains outstanding. **`docs/MENTOR_EXAMPLES.md`
  is what goes to the mentor, and to nothing else.** Sixteen numbered
  lines --- fifteen answerable confirm / correct / don't know in ten minutes, and
  line 13 a stated observation with nothing to confirm --- behind a printable
  answer sheet. `MENTOR_BRIEF.md` leads with it and demotes the Q1--Q18 table
  beneath.
- **The pre-meeting review (D-012) found one real defect and it is fixed.** Some
  **inferred location semantics were stated as fact outside the confirmation
  surface**: headings read `Stephens County, Oklahoma` and framing read
  `Where it is:`, while `NAME`, `State` and `State_Abbr` are themselves
  `inferred_candidate`. The generated prose was correct throughout --- the
  **hand-authored framing around it was not**. Titles are now neutral, the
  location line quotes the stored strings under a label that claims nothing, and
  the location checklist item is **split three ways** so one tick cannot confirm
  a character count and a semantic claim together. A bounded guard,
  `test_no_unwrapped_location_semantic_in_the_hand_authored_framing`, now checks
  the hand-authored surface and a second test feeds the rejected heading back
  through it. **The standing rule this establishes: a labelling discipline
  enforced only where output is generated is not enforced.**
- **M1-WP3b built three prototype phenomenon units, and the ruling admitted them
  as validation objects and nothing more.** Every record carries
  `validation_only` and opens with **"Prototype for scientific-object
  validation. Not an accepted phenomenon record."** Schema version
  `p0-prototype`, not `v1`. One grid cell (`R106C361`), one
  county-shaped row set (`Oklahoma` / `Stephens`, 10 rows), one state-shaped row
  set (`California`, 2,831 rows of which 2,827 carry a value). Every derived
  field takes the **weakest** status of its inputs, with the consequence that
  **no field in any of the three reaches `derived_from_verified`**. Every
  operation, assumption and provisional rule is named in the record that uses
  it. Nothing is merged, nothing is pushed, nothing is milestone evidence.
- **Phase A measured two things that decide what "county-level" can mean.**
  `Crossmodel` is **unique** --- 62,834 distinct over 62,834 rows. And **`GEOID`
  does not determine `(State, NAME)`**: 3,234 of 12,941 values appear against
  more than one pair. The consequence is procedural and is now a repository
  rule: **no row set in this project may be keyed on `GEOID`**, and none is. A
  county here is the set of rows sharing a `(State, NAME)` label (A-G3,
  computed), and nothing else.
- **A column's dictionary type decides what arithmetic it admits.** The ruling
  found that `P-COUNTY-1` was reporting an **unweighted mean of
  `wildfire_summer_Pend`**, a column the dictionary itself labels "Percent
  Change". The mean is gone; the ten per-cell values are kept; the corroboration
  is now a count --- *positive on 10 of 10 member cells*. The fix is general:
  `aggregate_column` **refuses** any column typed `Percent Change` or `Text ID`
  and any location column, with tests in both directions. **The standing rule:
  whether the characters parse as a number is not the question.**
- **The magnitude field is a placeholder and says so everywhere it appears.**
  `provisional_rule PR-1` ranks a unit's change value against every unit at the
  same level and reports a tercile. It is not a threshold, rests on no
  literature, and is wrapped in its own distinct mark --- `[provisional rule
  PR-1: ...]` --- so a reader can tell a provisional *value* from a placeholder
  *rule*. It ranks on the **signed** change value, not on absolute magnitude ---
  a unit in the lower third may be one with a large **decrease** --- and every
  `M` field now says so and carries the exact reference-population definition.
  **Wherever a percentile is reported, the population's composition is stated
  with it** --- "of 50 `State`-label groups: 49 named labels plus one
  empty-label group (7 rows with a value)", "of 3,019 `(State, NAME)` label
  groups: 3,018 named labels plus one empty-label group", "of 62,834
  `Crossmodel`-key groups: all named, no empty-label group". **"Group", not
  "county" or "state"**: at those levels a unit is a set of rows sharing a
  label, and calling it a county would assert the reading A-G1 is still asking
  the mentor to confirm.
- **Every unweighted mean carries the ruling's own label for it.**
  **"Provisional aggregation rule for representation validation"** --- the
  ruling's words, quoted, not paraphrased --- travels beside the number in the
  record, in the generated sentence, in both generated documents and in the
  handout, with a test that a cell-level record, which averages nothing, does
  **not** carry it. The mean is acceptable for these three prototypes on that
  condition and is **not** the project's aggregation method.
- **The assumptions register says what breaks.** Every one of the **thirteen**
  assumptions carries a **rationale** and a **failure mode** --- what goes
  wrong downstream if it is false --- as columns separate from the statement.
  The sharpest: if cells are not equal in area, every aggregate is biased by an
  unknown amount in an unknown direction, **and none of the numbers would look
  wrong**. Ten are flagged as worth putting to the mentor on 2026-09-17.
- **A-M2 is the newest, and it is a choice nobody has made.** PR-1's reference
  population **includes empty-label groups**: the 7 rows with no `State` form
  one group of the 50 ranked at state level and one of the 3,019 at county
  level. Counting them asserts nothing; excluding them would assert that those
  rows are not a place, and what they are is Q16, open. At state level one group
  is 2% of the population --- enough to move a tercile boundary.
- **Two conventions for the schema letters exist and neither is settled.** The
  mentor and Kaiyuan use S = season, T = horizon, C = scenario; the WP3b ruling
  uses S = scenario, T = temporal horizon, C = compared quantity. **The code
  emits the mentor's**, because they are what she has already seen. `P`, the
  per-field provenance map, is now an explicit field and both conventions agree
  on it. D-013 records the pair for the next GUIDANCE packet. **No number
  depends on the choice.**
- **The literature probe is a design stub and nothing was retrieved.** It
  already yields one finding: **at cell level there is no usable place term.**
  A grid-cell id is not a phrase any paper contains.
- **One M1-WP3 sentence stopped being true and was not carried across.** The
  location caution there ends "no part of this pilot groups rows by any of
  them". WP3b groups rows by `State` and `NAME` deliberately, so its records
  carry their own caution saying so, and a test refuses the old sentence in a
  WP3b record. **The M1-WP3 records are unchanged and their caution remains
  true of them.**
- **"Each row = one event" is still an assumption.** It is line 1 of every
  checklist and A1 of every record. Nothing treats it as settled.
- **Four GUIDANCE rulings from D-009 remain in force**, none of them reopened:
  the strict `verified_from_dictionary` bar; candidate maps for navigation only;
  index 117 kept with `-9` unlabelled; D-008 stated, not verified.
- **`pypdfium2==5.13.0` is in the D-007 pin set.** **Sophia must re-run
  `pip install -r requirements.txt`** before its next pinned checkout.
- **D-005/D-006/D-007 hold.** Every run verified the manifest SHA-256 before
  reading, fail-closed. `CLIMRR_ALLOW_MISSING_RAW=1` was never set. WP3 added
  one more guard: `build_examples.py` refuses to run if the coverage report it
  reads was built from different CSV bytes than the ones it just verified.

## Outstanding

- **For COORDINATOR:** the M4-WP4 reading package (reader 1, then a blind
  reader in a fresh session); how to treat `LIT2-001075` (= `LIT-001536`, read in
  M4-WP2); the Stage 2a--2c package; `.gitattributes` housekeeping (D-025).
- **For JL:** Q22 (the 705k → 186,346 filter).
- **For the mentor (Thursday 2026-10-22):** in `MENTOR_BRIEF.md` order ---
  (1) exact ClimRR metric vs governed family-level quantity with measure and
  scenario as provenance (GUIDANCE's key question, D-028); (2) state- or
  region-level geography; (3) the cross-location comparison idea; (4) which of
  the five ungoverned families, if any, to govern; plus the FWI-rule confirmation.
- **For GUIDANCE:** review **M4-WP2** (two readings + adjudication) and
  **M5-WP2** (0 eligible of 78); whether G-1 may accept a state within a list;
  whether the G-2 list may be extended.
- **For Kaiyuan:** what the WP2 blind session was given and opened (criterion 6).
- **For the mentor (2026-10-09):** the three questions in
  `MENTOR_REPORT_2026-10-09.md`.
- **For GUIDANCE / mentor:** metric-level terms for `fwi_seasonal_value` and
  `heatindex_days_above_105F` are still `proposed`; the D-019 mentor question
  (family-level bridge with disclosed mismatch vs exact metric/scenario).
- **Cleanup (D-019):** P-CELL-1/P-COUNTY-1 baseline-window citation chain.
- **For GUIDANCE, still open from WP3b:** the S/T/C letter convention (D-013, D-013-A1), and --- at the
  M1 gate --- whether criterion 1 may pass on declared provisional statuses
  (D-014).
- **For JL, the collection scientist:** Q19 (platform / database, fields
  searched), Q20 (execution and export dates), Q21 (is the folder the complete
  result set).
- **For the mentor, through the examples --- still unanswered:** is one row one
  "event"; does the stem `tempmaxann` denote "Temperature Maximum - Annual"
  (**101 columns** turn on it); which Census vintage are `GEOID` and `TRACTCE`;
  and is this the shape of record to connect to literature.
- **Pending choice: exclude empty-label groups from PR-1 populations (A-M2).**
  It was to be decided after a mentor answer on Q16; **no answer came**. PR-1
  still counts them and every record says so.
- **For Kaiyuan:** the Sophia `pip install -r requirements.txt` reinstall (`pypdfium2` pin).
- **Q7, Q8, Q9, Q11, Q12, Q15, Q17, Q18** still block downstream use of the
  columns they name. **Export date** of the ClimRR file remains unknown (Q18).

## Next

**P5a done (2026-11-23; D-069 -- D-073).** Next: **Polaris** (Kaiyuan; `P5_INFRA_IMPACT_DESIGN.md` §6 at the pushed head):
transfer and verify LITCORPUS-03 -> inventory -> index -> lexicon query (DR-CAND-INFRA-1, cap 300) -> ship back; ingest
(pin `infra_candidates_v1.json`) -> **extraction run** (infra arm) -> grouping -> rung-8 packets -> synthesis -> **sample QAs
for Alvi**. In parallel: regenerate the seven samples on packets v5 (synthesis agent v5) when the COORDINATOR wants it;
**KG survey in progress** (satellite, D-072). For confirmation: D-069 / D-073 "Recorded" items; the agent numbered v4 (WP:
v5); the `CLAUDE.md` line; the pipeline forms under transportation.

**P3b done (2026-11-18; D-066, D-067).** Next: **Polaris synthesis run 5** (7 packets v4b, agent v4.1, `litsynth/run5`) and
**polish run 2** (agent v1.1, `litpolish/run2`) --- commands in `PILOT_P2B_DESIGN.md` §18 at the pushed head; ingest;
**sample sheet v2** (its builder reads packets v4 today: point it at v4b in the ingest package) -> mentor. For confirmation:
D-066 / D-067 "Recorded" items, the new file `polish_synonyms_v2.yaml` (the work package named v1, which is pinned run-1
evidence), the descriptor-phrase check of polish checks v2, the extra v3.1 failures; **escalated:** no decrease class
(no threshold ruled).

**P3a hotfix done (2026-11-18; D-053b).** Next: **Polaris synthesis run 4** (7 packets v4a, agent v4, `litsynth/run4`) and
**polish run 1** (`litpolish/run1`) --- commands in `PILOT_P2B_DESIGN.md` §17 at the pushed head; ingest; **sample sheet v2**
-> mentor. For confirmation (D-053b "Recorded"): `plain_language_v1a.yaml` as a new file; FWI words reported, not failed,
in the rubric's disallowed claims / fatal errors; the accepted context group `…-driver-c1-005` labelled "... predict burned
area". 8 undisposed fire candidates wait for the next review round.

**Pilot P3a done (2026-11-17).** Next: the **COORDINATOR reviews the fire-arm groups** attached to BI-P3-0007 / 0008 (claim
tags never human-reviewed; report section 46) and the BI-P3-0005 / 0006 threshold pair; **Kaiyuan confirms the two FWI
seeds**; then **Polaris synthesis run 4** (8 packets v4, agent v4, `litsynth/run4`) and **polish run 1** (`litpolish/run1`)
--- commands in `PILOT_P2B_DESIGN.md` §16; ingest; **sample sheet v2** (`scripts/build_mentor_sheet.py`) -> mentor. GUIDANCE
packet: the new status `owner_authorized_working_assumption` (CLAUDE.md) and FWI items resting on working assumptions.

**Pilot P2b-prep done (2026-11-01).** Next: **Kaiyuan selects 10 of the 20 shortlisted
seeds**; **Polaris grouping run** (`litgroup_agent.py`, invocation in its docstring and
`PILOT_P2B_DESIGN.md` §6); ingest and human check of the groups; packets for the 10; the
**synthesis run** (`litsynth_agent.py`); ingest and review workbook; Kaiyuan + mentor
review. The COORDINATOR to confirm the flagged choices (design §7).

**Pilot P2a done (2026-11-01).** Next: the COORDINATOR answers the two P2a
escalations (duplicate ids as independent sources; non-U.S. national scope); then
**P2b** --- agent synthesis of the ~10 pilot items from the seeds, with
agent-proposed semantic cluster merges (recorded rationale, human-checked) --- a
Polaris run by Kaiyuan; then Kaiyuan + mentor review. GUIDANCE is notified of
D-045 in the P2 packet. Kaiyuan's NCA5 source check is still pending.

**Pilot P1 done (2026-10-29).** Next: **Kaiyuan runs the literature-statement
agent on Polaris** over the 243 place candidates (invocation in
`src/climrr/litstatements.py`), optionally then the 1,308 of LITCORPUS-02 (a new
frozen candidates file first); Kaiyuan checks the NCA5 map against the source;
then **P2** --- cross-paper aggregation with evidence strength, item synthesis
(~10 items) and Kaiyuan + mentor review.

**Redesign (2026-10-29):** pilot of ~10 pattern-level items (next package);
mentor to confirm the D-037 schema and the D-038 ladder and review the pilot;
GUIDANCE notified of the gate and bridge redefinition. *The paragraph below is
the pre-redesign plan, kept for the record; its Track A-next and Track B items
are closed as superseded (D-039).*

**Kaiyuan:** merge `work/trackb-run2` (D-028 authorized). **Mentor one-on-one
Thursday 2026-10-22** (questions 1--4 in `MENTOR_BRIEF.md`). **Track A-next:**
unit-granularity diagnostic at the governed concept-map family level
(`fire_weather_index`, `heat_index`; current prototypes stay controls), package
to be issued. **Track B: paused** --- no run 3; reopens only via a governance
package. GUIDANCE review of M4-WP2 / M5-WP2 still pending.

Still not authorised by any ruling: **QA generation**; semantic bridges beyond
what D-019 authorizes; widening the WP2 sample (a WP2b must be predeclared); embeddings; corpus-wide search; hazard labels
for papers outside the sample; any interpretation of a ClimRR column outside the
41 in the pilot subset. **D-014 changes none of that.**

## Knowledge files

The files staged for the COORDINATOR and GUIDANCE chats --- the same list as
`KNOWLEDGE_FILES` in `scripts/stage_knowledge.py` (the COORDINATOR maintains it;
`tests/test_stage_knowledge.py` checks that every file linked here is on it):
[BLUEPRINT.md](BLUEPRINT.md) · [CLAUDE.md](../CLAUDE.md) · [PROJECT_STATE.md](PROJECT_STATE.md) · [DECISION_LOG.md](DECISION_LOG.md) · [MENTOR_BRIEF.md](MENTOR_BRIEF.md) · [METADATA_QUESTIONS.md](METADATA_QUESTIONS.md) · [PILOT_SUBSET.md](PILOT_SUBSET.md) · [MENTOR_EXAMPLES.md](MENTOR_EXAMPLES.md) · [PHENOMENON_PROTOTYPES.md](PHENOMENON_PROTOTYPES.md) · [PHENOMENON_ASSUMPTIONS.md](PHENOMENON_ASSUMPTIONS.md) · [GROUP_MEETING_2026-09-14.md](GROUP_MEETING_2026-09-14.md) · [hierarchy_checks.md](../artifacts/profiles/hierarchy_checks.md) · [LITERATURE_QUERY_SCOPE.md](LITERATURE_QUERY_SCOPE.md) · [LITERATURE_CORPUS_INVENTORY.md](LITERATURE_CORPUS_INVENTORY.md) · [M1_WP3B_GUIDANCE_RULING.md](M1_WP3B_GUIDANCE_RULING.md) · [M4_WP0_GUIDANCE_RULING.md](M4_WP0_GUIDANCE_RULING.md) · [M4_WP0_REVIEW_MERGE_WP1_GUIDANCE_RULING.md](M4_WP0_REVIEW_MERGE_WP1_GUIDANCE_RULING.md) · [LITERATURE_WP1_PILOT.md](LITERATURE_WP1_PILOT.md) · [M4_WP1_REVIEW_M5_WP1_GUIDANCE_RULING.md](M4_WP1_REVIEW_M5_WP1_GUIDANCE_RULING.md) · [M5_WP1_REVIEW_FOLLOWON_GUIDANCE_RULING.md](M5_WP1_REVIEW_FOLLOWON_GUIDANCE_RULING.md) · [BRIDGE_ELIGIBILITY.md](BRIDGE_ELIGIBILITY.md) · [LITERATURE_WP2_CANDIDATES.md](LITERATURE_WP2_CANDIDATES.md) · [LITERATURE_WP1B_ADJUDICATION.md](LITERATURE_WP1B_ADJUDICATION.md) · [M4_WP1B_WP2_CANDIDATE_READING_GUIDANCE_RULING.md](M4_WP1B_WP2_CANDIDATE_READING_GUIDANCE_RULING.md) · [MENTOR_REPORT_2026-10-09.md](MENTOR_REPORT_2026-10-09.md) · [M5_WP2_COMPATIBILITY.md](M5_WP2_COMPATIBILITY.md) · [M4_WP3_CONCEPT_FIRST_GUIDANCE_RULING.md](M4_WP3_CONCEPT_FIRST_GUIDANCE_RULING.md) · [M4_WP3_SOURCE_YIELD_GUIDANCE_RULING.md](M4_WP3_SOURCE_YIELD_GUIDANCE_RULING.md) · [LITCORPUS01_SHARD_PILOT.md](LITCORPUS01_SHARD_PILOT.md) · [LITCORPUS02_PROVENANCE.md](LITCORPUS02_PROVENANCE.md) · [M4_WP3_REPORT.md](../reports/milestones/M4_WP3_REPORT.md) · [M4_WP3_WORKING_CORPUS_STAGE2_GUIDANCE_RULING.md](M4_WP3_WORKING_CORPUS_STAGE2_GUIDANCE_RULING.md) · [CONCEPT_COVERAGE_SURVEY.md](CONCEPT_COVERAGE_SURVEY.md) · [M4_WP4_TRACKB_GUIDANCE_RULING.md](M4_WP4_TRACKB_GUIDANCE_RULING.md) · [LITERATURE_WP4_ADJUDICATION.md](LITERATURE_WP4_ADJUDICATION.md) · [M5_WP4_COMPATIBILITY.md](M5_WP4_COMPATIBILITY.md) · [LITERATURE_WP4_READING.md](LITERATURE_WP4_READING.md) · [DICTIONARY_CONCEPTS.md](DICTIONARY_CONCEPTS.md) · [TRACKB_STAGE2_RUN2_GUIDANCE_RULING.md](TRACKB_STAGE2_RUN2_GUIDANCE_RULING.md) · [REFERENCES.md](REFERENCES.md) · [TRACKC_TRACKD_SOFT_QA_GUARDRAILS_RULING.md](TRACKC_TRACKD_SOFT_QA_GUARDRAILS_RULING.md) · [BENCHMARK_REDESIGN_2026-10-29.md](BENCHMARK_REDESIGN_2026-10-29.md) · [BENCHMARK_REANCHOR_GUIDANCE_RULING.md](BENCHMARK_REANCHOR_GUIDANCE_RULING.md) · [LITSTATEMENTS_RUN2.md](LITSTATEMENTS_RUN2.md) · [PILOT_P2B_DESIGN.md](PILOT_P2B_DESIGN.md) · [pilot_shortlist_v1.csv](../artifacts/benchmark/pilot_shortlist_v1.csv)

## Links

- Charter: [BLUEPRINT.md](BLUEPRINT.md)
- Plan and gate criteria: [PROJECT_PLAN.md](PROJECT_PLAN.md)
- Decisions, including D-010 to D-013-A1 and **D-014, D-015, D-016, D-017**: [DECISION_LOG.md](DECISION_LOG.md)
- The ruling that authorised WP3: [M1_D010_GUIDANCE_RULING.md](M1_D010_GUIDANCE_RULING.md)
- The pre-meeting review of WP3 (**REVISE**, framing only): [M1_WP3_PREMEETING_GUIDANCE_REVIEW.md](M1_WP3_PREMEETING_GUIDANCE_REVIEW.md)
- The pilot subset, its rationale and its exclusions: [PILOT_SUBSET.md](PILOT_SUBSET.md)
- **What goes to the mentor one-on-one, 2026-09-17:** [MENTOR_EXAMPLES.md](MENTOR_EXAMPLES.md)
- **What goes to the group, 2026-09-14:** [GROUP_MEETING_2026-09-14.md](GROUP_MEETING_2026-09-14.md)
- **The ruling on M1-WP3b (PASS WITH ACTIONS):** [M1_WP3B_GUIDANCE_RULING.md](M1_WP3B_GUIDANCE_RULING.md)
- **M1-WP3b, prototype and unmerged:** [PHENOMENON_PROTOTYPES.md](PHENOMENON_PROTOTYPES.md),
  [PHENOMENON_ASSUMPTIONS.md](PHENOMENON_ASSUMPTIONS.md),
  [GROUP_MEETING_2026-09-14.md](GROUP_MEETING_2026-09-14.md),
  [../reports/milestones/M1_WP3b_PROTOTYPE_REPORT.md](../reports/milestones/M1_WP3b_PROTOTYPE_REPORT.md)
- Structural facts the prototypes rest on: [../artifacts/profiles/hierarchy_checks.md](../artifacts/profiles/hierarchy_checks.md)
- Data facts, dictionary-verified semantics, open questions: [DATA_NOTES.md](DATA_NOTES.md)
- Mentor-facing question inventory: [METADATA_QUESTIONS.md](METADATA_QUESTIONS.md)
- Per-column reasoning for every inferred candidate: [../data/metadata/inferred_candidates.yaml](../data/metadata/inferred_candidates.yaml)
- Sophia procedure, including M1-WP1 reproduction: [SOPHIA_RUNBOOK.md](SOPHIA_RUNBOOK.md)
- M0 report (accepted): [../reports/milestones/M0_SETUP_REPORT.md](../reports/milestones/M0_SETUP_REPORT.md)
- M1-WP1 report, frozen at the WP1 stage: [../reports/milestones/M1_DATA_GROUNDING_REPORT.md](../reports/milestones/M1_DATA_GROUNDING_REPORT.md)
- M1-WP2 report: [../reports/milestones/M1_WP2_REPORT.md](../reports/milestones/M1_WP2_REPORT.md)
- **M1-WP3 report, current M1 status:** [../reports/milestones/M1_WP3_REPORT.md](../reports/milestones/M1_WP3_REPORT.md)
- M1-WP1 GUIDANCE review: [M1_WP1_GUIDANCE_REVIEW.md](M1_WP1_GUIDANCE_REVIEW.md)
- Mentor meeting document: [MENTOR_BRIEF.md](MENTOR_BRIEF.md)
- **M4-WP0 ruling (PASS WITH ACTIONS):** [M4_WP0_GUIDANCE_RULING.md](M4_WP0_GUIDANCE_RULING.md)
- **M4-WP0 review, merge authorization and M4-WP1 ruling (WP0 PASS):** [M4_WP0_REVIEW_MERGE_WP1_GUIDANCE_RULING.md](M4_WP0_REVIEW_MERGE_WP1_GUIDANCE_RULING.md)
- **M4-WP0 report:** [../reports/milestones/M4_WP0_REPORT.md](../reports/milestones/M4_WP0_REPORT.md)
- **M4-WP1 review and M5-WP1 ruling (PASS WITH ACTIONS):** [M4_WP1_REVIEW_M5_WP1_GUIDANCE_RULING.md](M4_WP1_REVIEW_M5_WP1_GUIDANCE_RULING.md)
- **M5-WP2 report:** [../reports/milestones/M5_WP2_REPORT.md](../reports/milestones/M5_WP2_REPORT.md); **matrix:** [M5_WP2_COMPATIBILITY.md](M5_WP2_COMPATIBILITY.md); **adjudication:** [LITERATURE_WP2_ADJUDICATION.md](LITERATURE_WP2_ADJUDICATION.md); **mentor report:** [MENTOR_REPORT_2026-10-09.md](MENTOR_REPORT_2026-10-09.md)
- **M4-WP2 report:** [../reports/milestones/M4_WP2_REPORT.md](../reports/milestones/M4_WP2_REPORT.md); **reader-1 reading:** [LITERATURE_WP2_READING.md](LITERATURE_WP2_READING.md); **ruling:** [M4_WP1B_WP2_CANDIDATE_READING_GUIDANCE_RULING.md](M4_WP1B_WP2_CANDIDATE_READING_GUIDANCE_RULING.md)
- **M4-WP1b report:** [../reports/milestones/M4_WP1B_REPORT.md](../reports/milestones/M4_WP1B_REPORT.md); **adjudication:** [LITERATURE_WP1B_ADJUDICATION.md](LITERATURE_WP1B_ADJUDICATION.md)
- **M4-WP2 retrieval report:** [../reports/milestones/M4_WP2_RETRIEVAL_REPORT.md](../reports/milestones/M4_WP2_RETRIEVAL_REPORT.md); **candidates:** [LITERATURE_WP2_CANDIDATES.md](LITERATURE_WP2_CANDIDATES.md); **eligibility:** [BRIDGE_ELIGIBILITY.md](BRIDGE_ELIGIBILITY.md); **ruling:** [M5_WP1_REVIEW_FOLLOWON_GUIDANCE_RULING.md](M5_WP1_REVIEW_FOLLOWON_GUIDANCE_RULING.md)
- **M5-WP1 report:** [../reports/milestones/M5_WP1_REPORT.md](../reports/milestones/M5_WP1_REPORT.md); **matrix:** [M5_WP1_COMPATIBILITY.md](M5_WP1_COMPATIBILITY.md)
- **M4-WP1 report:** [../reports/milestones/M4_WP1_REPORT.md](../reports/milestones/M4_WP1_REPORT.md); **pilot claims:** [LITERATURE_WP1_PILOT.md](LITERATURE_WP1_PILOT.md)
- **Query scope:** [LITERATURE_QUERY_SCOPE.md](LITERATURE_QUERY_SCOPE.md); **corpus inventory:** [LITERATURE_CORPUS_INVENTORY.md](LITERATURE_CORPUS_INVENTORY.md)
- The pinned query and the corpus identity: [../data/MANIFEST.md](../data/MANIFEST.md)
- **M4-WP3 ruling (PASS WITH ACTIONS, D-025):** [M4_WP3_WORKING_CORPUS_STAGE2_GUIDANCE_RULING.md](M4_WP3_WORKING_CORPUS_STAGE2_GUIDANCE_RULING.md); **WP4 sample:** [../artifacts/literature/wp4_sample.json](../artifacts/literature/wp4_sample.json)
- **M4-WP3 report:** [../reports/milestones/M4_WP3_REPORT.md](../reports/milestones/M4_WP3_REPORT.md); **rulings:** [M4_WP3_CONCEPT_FIRST_GUIDANCE_RULING.md](M4_WP3_CONCEPT_FIRST_GUIDANCE_RULING.md), [M4_WP3_SOURCE_YIELD_GUIDANCE_RULING.md](M4_WP3_SOURCE_YIELD_GUIDANCE_RULING.md); **corpora:** [LITCORPUS01_SHARD_PILOT.md](LITCORPUS01_SHARD_PILOT.md), [LITCORPUS02_PROVENANCE.md](LITCORPUS02_PROVENANCE.md)
- Operating rules: [../CLAUDE.md](../CLAUDE.md)
