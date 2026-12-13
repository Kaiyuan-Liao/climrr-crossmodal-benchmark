# CLAUDE.md --- operating rules for this repository

**[`docs/BLUEPRINT.md`](docs/BLUEPRINT.md) is the project charter.**
`docs/PROJECT_PLAN.md` must not diverge from it without a logged decision in
`docs/DECISION_LOG.md`; where the two disagree, the blueprint governs and the
plan is the defect.

Read this file, then `docs/PROJECT_STATE.md`, then the active milestone report
in `reports/milestones/`, **before doing any work.** `PROJECT_STATE.md` tells
you which milestone is active and what is blocked; the milestone report tells
you what has already been established as evidence. Work started without
reading both will duplicate or contradict prior decisions.

## Roles

| Role | Who | Authority |
| --- | --- | --- |
| **GUIDANCE** | Separate review chat | Reviews milestone gates. Judges scientific soundness. Does not write code. |
| **COORDINATOR** | Separate planning chat | Decomposes milestones into work packages, sets scope, drafts decisions. Does not write code. |
| **EXECUTOR** | Claude Code in this repo | Implements the work package as written, runs checks, produces evidence, commits and pushes. |
| **Kaiyuan Liao** | Project owner | Final authority on every scientific and scope decision. Runs anything that requires Sophia access. |

The EXECUTOR does **not** change scope, invent scientific definitions, or
resolve an open decision by picking a plausible answer. When a work package is
silent on something that changes the scientific meaning of the output: stop,
state the missing decision precisely, and escalate to the COORDINATOR and
Kaiyuan. Do not improvise and note it later.

## Raw data is immutable

`data/raw/` is write-once. Data files are byte-frozen and their SHA-256 values
are recorded in `data/manifest.json`.

`data/raw/FullData.csv` is **not tracked by Git** (decision D-005): at ~283 MiB
it exceeds GitHub's 100 MiB per-file limit, so it is transferred out of band and
pinned by its manifest hash instead of by a commit. A fresh clone will not have
it, and that is correct. Because the bytes no longer travel with the commit,
**verifying the hash before use is mandatory, not optional** --- `pytest` and
`scripts/smoke_test.py` fail rather than skip when the file is absent, unless
`CLIMRR_ALLOW_MISSING_RAW=1` is set deliberately for code-only work. Never set
that flag during a milestone gate run.

- Never modify a file under `data/raw/` in place.
- Never write a "cleaned", "fixed", or "normalised" copy back into `data/`.
  Derived data goes to `artifacts/` or to scratch space outside the repo.
- Open raw files read-only. If you use pandas, read with `dtype=str` so that
  nothing is silently coerced.
- If a recomputed hash ever differs from the manifest, that is a **defect to
  escalate**, not a manifest to update.

## Do not invent data semantics

No column may be renamed, grouped, filtered, unit-converted, or described in
prose until the milestone that authorises interpretation (M1) says so, and then
only with the data dictionary in `data/metadata/` as evidence. Column names go
into the inventory in `docs/DATA_NOTES.md` verbatim --- including truncations
and duplicates --- with no meaning attached.

### Three non-negotiable data cautions (they apply even before M1)

1. **Historical fields are modeled baselines, not observations.** Anything
   named `*_hist` is model output for a historical period. Never describe it as
   measured, observed, or recorded.
2. **`wildfire*` columns are a Fire Weather Index, never wildfire occurrence.**
   FWI is a meteorological fire-danger index. It does not mean a fire happened,
   burned area, ignition probability, or fire risk to a structure. Any question
   or claim that reads an FWI value as an actual fire is wrong.
3. **GEOID and other Census identifiers are strings with leading zeros.**
   Read them as text and keep them as text. Coercing them to integers destroys
   real identifiers and silently corrupts every join.

### Owner-authorized working assumptions (D-064; rule added 2026-11-17, flagged for GUIDANCE)

`owner_authorized_working_assumption` is a status of a **resolution record**, never of a column: the owner has directed
the project to proceed on the project's documented reading without confirming it. It is **not**
`verified_from_dictionary` and **not** `owner_confirmed`. A record carrying it has `effect: null` and names no columns,
so every column it concerns keeps its status (`inferred_candidate` stays `inferred_candidate`); the code refuses any other
combination. Every artifact relying on one says so --- `working_assumptions` / `working_assumptions_relied_on`, citing the
`WA-…` id and the record (R-004 -- R-008). Never describe a working assumption as confirmed, verified or answered.

## Required checks before every commit

Both must pass, every time, with no exceptions:

```bash
pytest
python scripts/verify_no_secrets_or_paths.py
```

The scan must report **zero hits**. Resolve any hit with a placeholder in the
tracked file and the real value in untracked `config/local_paths.yaml`.

## Commit prohibitions

Never commit:

- secrets or credentials of any kind (keys, `.pem`, `.env`);
- absolute machine paths in tracked files --- use `<PLACEHOLDER>` in
  `config/local_paths.example.yaml`, real values only in the gitignored
  `config/local_paths.yaml`;
- literature PDFs or any literature corpus (`literature/` is gitignored; the
  metadata data dictionary under `data/metadata/` is *not* literature);
- large or regenerable outputs (`*.npy`, `*.npz`, `*.parquet`, `*.pkl`,
  `outputs/`, `artifacts/**/large/`);
- `data/raw/*.csv` --- gitignored under D-005; the raw table moves out of band;
- environment directories (`.venv*`, `__pycache__`).

## Sync policy: local authoring, Sophia execution

Single-writer model. This local clone is the **only** clone that commits and
pushes.

- The Sophia clone at the configured Eagle path is **pull-only**, by policy and
  by a disabled push URL (`git remote set-url --push origin DISABLED`), even
  though its SSH key has write access.
- Sophia checks out **pinned commit SHAs**, never a moving branch.
- Large outputs stay on Eagle. Only small evidence --- run records, small
  reports --- is copied back and committed from the local clone.
- Sophia requires MFA and cannot be driven by an agent. Prepare scripts and a
  runbook; Kaiyuan executes them and pastes the output back.
  See `docs/SOPHIA_RUNBOOK.md`.

## Run records are mandatory

Every script in this repo calls `climrr.runrecord.write_run_record` and emits a
JSON + Markdown pair under `reports/runs/`. A result with no run record is not
evidence. The record captures the commit SHA, whether the tree was dirty, the
host and location label, the Python version, a `pip freeze` fingerprint, the
config snapshot, and the SHA-256 of the data actually read.

Two exemptions (M4-WP3): `scripts/stage_knowledge.py` produces no evidence and
writes no run record; and `scripts/litcollect/build_index.py`, `run_query.py`
and `run_v1_on_705k.sh` are the external collection tools, kept as they ran on
Polaris --- their own `summary.json` / `index_summary.json` are the run
evidence, frozen by `scripts/freeze_litcorpus.py`, which does write one.
Track B (D-026, COORDINATOR-confirmed) adds `scripts/litcollect/survey_driver.py`
and `probe_alcf_inference.py`, also run on Polaris and kept byte-identical to the
delivered files: their `survey.log`, per-concept `candidates.json` / `row.json`,
`survey_table.csv` and `probe_alcf_inference.json` are the run evidence.
Track C (D-033) adds `scripts/litcollect/softqa_agent.py`, run on Polaris and kept
byte-identical to the delivered file: its `agent.log`, per-paper `result.json` /
`prompt_user.txt` / `response.json`, `candidates.jsonl` and `summary.json` are the
run evidence.
Pilot P1 (D-041) adds `scripts/litcollect/litstatement_agent.py`, run on Polaris and
kept byte-identical to the file that runs (pinned in its test): its `agent.log`,
per-paper `result.json` / `prompt_user.txt` / `response.json`, `statements.jsonl` and
`summary.json` are the run evidence.
Pilot P2b (D-048) adds `scripts/litcollect/litgroup_agent.py` and `litsynth_agent.py`, run on
Polaris and kept byte-identical to the files that run (pinned in their tests): their
`agent.log`, per-partition / per-seed `result.json` or item file, `prompt_user.txt`,
`response.json`, `groups.jsonl` / `items.jsonl` and `summary.json` are the run evidence.
Pilot P3a (D-063) adds `scripts/litcollect/litpolish_agent.py`, run on Polaris and kept byte-identical to the file that
runs (pinned in its test): its `agent.log`, per-item files, `prompt_user.txt`, `response.json`, `polished.jsonl` and
`summary.json` are the run evidence. Since P3a `litsynth_agent.py` is v4; the v3.2 file that synthesis runs 2 and 3 used
is held by its bytes at their source commit (`litsynth_run2.agent_v32_source`). Since P3b `litsynth_agent.py` is v4.1 and
`litpolish_agent.py` v1.1; the v4 and v1 files that synthesis run 4 and polish run 1 used are held by their bytes at their
source commit (`litsynth_run4.materialize_agents`).
P5a (D-070) adds `scripts/litcollect/inventory_corpus.py`, run on Polaris: its output JSON is the run evidence. Since P5a
`run_query.py` is v4 (opt-in `--lexicon` mode, whose `summary.json`, `candidates.json` and `paper_hits.jsonl` are the run
evidence), `litstatement_agent.py` v4 and `litsynth_agent.py` v5; the superseded v3, v3 and v4.1 files are held by their
bytes at the P5a base commit (`climrr.p5a.materialize_tools`).
Since the P5a hotfix (D-069a, D-070a, D-073a) they are `run_query.py` v4.1 (`--rule DR-CAND-INFRA-2`, same run evidence),
`inventory_corpus.py` v1.1 (its JSON and its `--tags-out` file are the run evidence), `litstatement_agent.py` v4.1 and
`litsynth_agent.py` v5.1; inventory v1, which ran on Polaris, is held by its bytes at the hotfix base commit
(`climrr.p5a.held_bytes_hotfix`); the replaced run_query v4, litstatement v4 and litsynth v5 never ran.
Since P5a hotfix 2 (D-070b) `run_query.py` is v4.2 (`--rule DR-CAND-INFRA-3`; its `summary.json`, `candidates.json`,
`paper_hits.jsonl` and `basis_b_only.json` are the run evidence); v4.1, which ran on Polaris (the v2 query), is held by its
bytes at the hotfix-2 base commit (`climrr.p5a.held_bytes_hotfix2`).
Since P5b (D-075) `litgroup_agent.py` is v3.1 (the impact prompt variant; its `agent.log`, per-chunk `result.json`,
`groups.jsonl` and `summary.json` are the run evidence, as for v3) and `litsynth_agent.py` v5.2; v3, which grouping run 2
ran, and v5.1, which never ran, are held by their bytes at the P5b base commit (`climrr.p5b.held_bytes`).
Since the P5c hotfix (D-073c, D-077) `litsynth_agent.py` is v5.3 (two-hop wording, post-checks v3.4, schema-v2a rung-8 items;
same run evidence as v5); v5.2, which never ran, is held by its bytes at the hotfix base commit (`climrr.p5c.held_bytes`).
Since the litsynth v5.4 package (D-075a) `litsynth_agent.py` is v5.4 (rung-8 answer shape v2, post-checks v3.5; same run evidence
as v5); v5.3, which ran synthesis infra run 1, is held by its bytes at the package base commit (`climrr.p5c2.held_bytes`).
P7a (D-082) adds `scripts/litcollect/curate_kg_papers.py` v1.0, run on Polaris: each stage's `summary.json` is the run
evidence, with the judge's `agent.log`, per-paper `results/<id>.json`, `raw/<id>/prompt_user.txt` / `response.json`,
`judged.jsonl` and `judged.csv`.

## Knowledge-refresh staging

`scripts/stage_knowledge.py` copies the files the COORDINATOR and GUIDANCE
chats work from into the gitignored `refresh_knowledge/` (flat, original
basenames, overwriting), and prints the list and the current commit.
`--only a,b,c` stages a subset. It fails, staging nothing, if any file is
missing. **The COORDINATOR maintains the list** --- `KNOWLEDGE_FILES` at the top
of the script. The EXECUTOR changes it only when a work package says so.

## When to stop

Stop and escalate --- do not improvise --- if:

- a data hash changes between reads, or a copy does not match its source;
- observed row or column counts differ from the manifest (report the actual
  numbers; do not "fix" anything);
- a push is rejected;
- a tracked file trips the secrets/paths scan and no placeholder resolves it;
- you find yourself about to interpret, rename, or filter a column.
