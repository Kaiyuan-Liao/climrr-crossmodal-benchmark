# Decision log

Append-only. Every entry carries: date, decision, rationale, alternatives,
consequences, owner, affected files, status. A decision marked **proposed** is
not yet in force and must not be relied on by downstream work.

---

## D-001 --- Raw CSV storage policy: ordinary Git, single immutable commit

- **Date:** 2026-09-08
- **Decision:** Commit `data/raw/FullData.csv` as an ordinary Git object in a
  single dedicated commit. Do **not** use Git LFS.
- **Rationale:** git-lfs is not available on Sophia (confirmed by pre-check).
  An LFS pointer file would clone as a text stub rather than the real bytes, so
  the execution clone could not reproduce the SHA-256 and the M0 byte-identity
  gate would fail. Ordinary Git guarantees the bytes travel with the commit.
- **Alternatives considered:** (a) Git LFS --- rejected, unavailable on the
  execution host. (b) Keep the CSV outside Git and sync it out of band ---
  rejected, breaks single-commit reproducibility and the pinned-SHA model.
- **Consequences:** Repository size grows permanently by the file size; the
  blob can never be rewritten without rewriting history. `.gitattributes` must
  mark `*.csv` as `-text` so no line-ending normalisation can alter the bytes.
- **Owner:** COORDINATOR, approved by Kaiyuan Liao.
- **Affected files:** `data/raw/FullData.csv`, `.gitattributes`,
  `data/manifest.json`, `data/README.md`, `tests/test_manifest.py`.
- **Status:** **superseded by D-005.** The no-LFS half of this decision stands
  and its rationale is unchanged. The "ordinary Git, single immutable commit"
  half was not executable against GitHub: the file exceeds the 100 MiB
  per-file limit. D-005 replaces it with an out-of-band transfer pinned by the
  same SHA-256.

---

## D-002 --- Track the ClimRR data dictionary as authoritative metadata

- **Date:** 2026-09-08
- **Decision:** Track `ClimRR Metadata and Data Dictionary.pdf` in the
  repository under `data/metadata/` (filesystem-safe name
  `ClimRR_Metadata_and_Data_Dictionary.pdf`) as **authoritative metadata**, not
  as part of the literature corpus.
- **Rationale:** It is the definitive description of the columns in
  `FullData.csv` and is required evidence for M1 interpretation. The blanket
  prohibition on committing literature PDFs targets the independently collected
  scientific corpus; a data dictionary that ships with the data is provenance,
  not literature. Versioning it with the data keeps interpretation auditable.
- **Alternatives considered:** (a) Keep it outside the repo and reference it by
  path --- rejected, the reference would break and M1 evidence would not be
  reproducible. (b) Treat it as literature under the gitignored `literature/`
  --- rejected, conflates provenance with corpus and hides the evidence M1
  depends on.
- **Consequences:** ~651 KiB tracked permanently. The literature-PDF
  prohibition must be stated in `CLAUDE.md` with this explicit exception, or a
  future session will delete the file for policy reasons.
- **Owner:** Kaiyuan Liao (proposed by COORDINATOR, approved by Kaiyuan
  2026-09-08).
- **Affected files:** `data/metadata/ClimRR_Metadata_and_Data_Dictionary.pdf`,
  `data/manifest.json`, `data/README.md`, `CLAUDE.md`.
- **Status:** **decided.** M1 may treat this PDF as authoritative evidence for
  column semantics.

---

## D-003 --- Single-writer sync model

- **Date:** 2026-09-08
- **Decision:** The local authoring clone is the only clone that commits and
  pushes. The Sophia clone pulls **pinned commit SHAs** only and has its push
  URL disabled. Large outputs stay on Eagle; only small evidence (run records,
  short reports) is copied back and committed locally.
- **Rationale:** Two writers against one branch produces divergent history and
  makes "which commit produced this evidence?" unanswerable. Sophia's SSH key
  has write access, so policy alone is not enough --- the push URL is disabled
  mechanically so an accidental push cannot succeed.
- **Alternatives considered:** (a) Bidirectional push with branch discipline
  --- rejected, relies on human care under MFA-gated interactive sessions.
  (b) Sophia pushes evidence to its own branch --- rejected, adds merge burden
  for a few kilobytes of run records.
- **Consequences:** Every Sophia result must be transported back by hand and
  committed locally. The runbook must name exactly which files to copy.
- **Owner:** COORDINATOR, approved by Kaiyuan Liao.
- **Affected files:** `scripts/sophia_bootstrap.sh`,
  `scripts/sophia_pull_pinned.sh`, `docs/SOPHIA_RUNBOOK.md`, `CLAUDE.md`,
  `config/project.yaml`.
- **Status:** decided.

---

## D-004 --- Environment policy

- **Date:** 2026-09-08
- **Decision:** `requirements.txt` is the single source of truth for Python
  dependencies. Locally, a conda env named `climrr` (Python 3.11) with
  `pip install -r requirements.txt`. On Sophia, a `venv` created with
  `--system-site-packages` over the ALCF `conda` base module, at
  `$REPO/.venv-sophia`, with the same `pip install -r requirements.txt`.
- **Rationale:** One dependency list keeps the two environments comparable, and
  the `pip freeze` SHA-256 in each run record makes any drift visible. A venv
  over the ALCF base module inherits the site's optimised builds rather than
  fighting them, while keeping project packages isolated and writable.
- **Alternatives considered:** (a) conda env on Sophia too --- rejected, slower
  to build on a shared filesystem and discards the site's tuned base.
  (b) A pinned lockfile --- deferred; premature at three dependencies, and the
  `pip freeze` fingerprint already detects drift.
- **Consequences:** Dependencies are unpinned, so environments can drift over
  time; the run-record fingerprint is the detector. Pin later if drift bites.
- **Owner:** COORDINATOR, approved by Kaiyuan Liao.
- **Affected files:** `requirements.txt`, `pyproject.toml`,
  `scripts/sophia_bootstrap.sh`, `src/climrr/runrecord.py`,
  `config/project.yaml`.
- **Status:** decided, **amended by D-007** (parsing and profiling libraries are
  pinned during M1-WP1; the Python minor version stays free). The rest stands.

---

## D-005 --- Raw CSV is untracked and transferred out of band (supersedes D-001)

- **Date:** 2026-09-08
- **Decision:** `data/raw/FullData.csv` is **not tracked in Git**. It is
  transferred to Sophia manually by `scp` and pinned by its SHA-256 in
  `data/manifest.json`. `data/raw/*.csv` is gitignored; `data/raw/.gitkeep` and
  `data/raw/README.md` are tracked in its place. The data-dictionary PDF remains
  tracked (D-002).
- **Rationale:** the file is **296,407,423 bytes (~282.7 MiB)**. GitHub
  hard-rejects any single file over **100 MiB (104,857,600 bytes)** on push,
  independent of repository size, so D-001's "ordinary Git, single immutable
  commit" could never have been pushed. Git LFS was rejected for the reason
  D-001 already gave: git-lfs is unavailable on Sophia, so the execution clone
  would receive a pointer stub and could not reproduce the hash. An out-of-band
  transfer keeps the byte-identity guarantee --- it simply moves the pin from
  the commit SHA to the manifest hash --- while keeping the repository small
  and clonable.
- **Size discrepancy (resolved):** the blueprint stated the CSV was **~48 MB**;
  the actual file is **296,407,423 bytes (~282.7 MiB)**. Kaiyuan's explanation:
  the blueprint figure came from a compressed chat upload of the file. Verified
  fact: row and column counts match the blueprint exactly (62,834 x 275).
  Treated as resolved on that basis; the original acquisition date remains
  unknown.
- **Alternatives considered:** (a) **Git LFS with a user-local git-lfs binary on
  Sophia** --- rejected, reintroduces the dependency D-001 removed and blocks
  M0 on a second host-configuration task. (b) **Split into <100 MiB parts and
  reassemble on read** --- rejected, keeps the bytes pinned to the commit but
  puts ~283 MiB in history permanently and adds a reassembly step to every
  read. (c) **Commit a subset or column-pruned extract** --- rejected outright:
  it would mean filtering columns, which M0 forbids.
- **Consequences:** the bytes no longer travel with the commit, so a pinned
  commit SHA alone no longer determines the data. **Every host must verify the
  hash before the data is used** --- this is why `scripts/smoke_test.py` and
  `tests/test_manifest.py` now *fail* rather than skip when the file is absent,
  unless `CLIMRR_ALLOW_MISSING_RAW=1` is set deliberately. Adding a host to the
  project now requires a manual transfer step, documented in the runbook.
  **Plan correction (2026-09-08):** while assessing this decision against the
  M0 gate it emerged that `docs/PROJECT_PLAN.md` did not carry the blueprint's
  M0 gate criteria; its M0 criteria were corrected to the blueprint text on
  this date. The M1--M5 criteria could not be corrected --- the blueprint's
  text for them was never supplied to the EXECUTOR --- and are now flagged in
  the plan as EXECUTOR-drafted and not authoritative.
- **Owner:** COORDINATOR, approved by Kaiyuan Liao.
- **Affected files:** `.gitignore`, `data/raw/README.md`, `data/README.md`,
  `data/MANIFEST.md`, `data/manifest.json`, `tests/test_manifest.py`,
  `scripts/sophia_bootstrap.sh`, `docs/SOPHIA_RUNBOOK.md`, D-001.
- **Status:** **decided.**

---

## D-006 --- M0 gate accepted by GUIDANCE

- **Date:** 2026-09-08
- **Decision:** GUIDANCE reviewed the M0 gate at commit `b87564b` and accepted
  it as **PASS WITH ACTIONS**. D-005 is accepted as the **permanent** mechanism
  for handling the raw data --- untracked, transferred out of band, pinned by
  SHA-256 --- not as a temporary workaround. **Fail-closed SHA-256 verification
  remains mandatory before any use of the data.**
- **Rationale:** all five charter gate criteria were met on evidence, including
  criterion 5, which an independent cold session tested rather than the
  EXECUTOR asserting. The open question at the gate was whether moving the data
  pin from the commit SHA to the manifest hash was an acceptable mechanism or
  merely an expedient; GUIDANCE settled it as acceptable and permanent. The
  guarantee the criterion protects --- that every host provably holds the same
  bytes --- was demonstrated across two architectures.
- **Alternatives considered:** (a) accept M0 conditionally and revisit the data
  mechanism at M1 --- rejected, it would leave the project's foundational
  storage decision unsettled while work built on top of it. (b) require the
  data back into Git by some route before passing --- rejected, no route
  exists that both fits GitHub's per-file limit and reproduces on Sophia.
- **Consequences:** the fail-closed checks are now a permanent contract, not an
  implementation detail: `scripts/smoke_test.py` and `tests/test_manifest.py`
  must continue to **fail** rather than skip when the file is absent, and
  `CLIMRR_ALLOW_MISSING_RAW=1` must never be set during a gate run. Weakening
  either would void the basis on which this gate passed. Closure actions from
  the review are recorded in `docs/M0_GUIDANCE_GATE_REVIEW.md`.
- **Incidental fix during closure (not a data-handling change).** The
  secrets/paths scanner matched bare substrings, which produced two false
  positives in the charter: the phrase "Task-specific" contains the
  OpenAI-style key prefix, and the charter's own prohibition line listing API
  keys and credentials contains the first credential word as a plural. That
  left the mandatory pre-commit gate red for three consecutive commits.
  Credential patterns now match with boundaries --- a key prefix must begin a
  word and be followed by key material, and a credential word must stand alone
  rather than sit inside a longer one --- case-insensitively. Absolute-path
  patterns are unchanged. The scan passes on the full tracked tree with
  **0 hits and no exemption for `docs/BLUEPRINT.md`**, and the behaviour is
  covered by tests in `tests/test_secrets_scan.py`.

  Fixing this exposed a genuine hole. Each line was lowercased before
  comparison, while the macOS user-path pattern kept its capitalised spelling
  --- so **that pattern could never match**, and the guard's most relevant path
  check for the authoring machine had been dead since it was written. Paths
  are now matched case-sensitively, as they are spelled on disk, and a
  regression test covers it. Re-scanning the full tree after the fix found no
  tracked file that had ever carried such a path, so nothing leaked; the guard
  was simply not guarding.

  Worth recording for whoever maintains this: writing the fix into this log
  tripped the repaired scanner three times, once on the very pattern that had
  been dead. That is the guard behaving correctly, and the prose was reworded
  rather than the guard loosened.

  Per the gate review, this is a scanner change rather than an execution,
  manifest, or data-handling change, so **no Sophia re-run is required**.
- **Owner:** GUIDANCE, approved by Kaiyuan Liao.
- **Affected files:** `docs/M0_GUIDANCE_GATE_REVIEW.md`,
  `reports/milestones/M0_SETUP_REPORT.md`, `docs/PROJECT_STATE.md`,
  `scripts/smoke_test.py`, `tests/test_manifest.py`,
  `scripts/verify_no_secrets_or_paths.py`, `tests/test_secrets_scan.py`, D-005.
- **Status:** **decided.**

---

## D-007 --- Amendment to D-004: pin parsing and profiling libraries during M1-WP1

- **Date:** 2026-09-08
- **Decision:** the library versions that govern CSV parsing and profiling are
  **pinned in `requirements.txt` and recorded in run records during M1-WP1**,
  before the schema/profile artifact is frozen. **The two hosts need not share
  a Python minor version.**
- **Rationale:** D-004 deferred pinning as premature at three dependencies, and
  that held for M0, where every check was a checksum or a count and the two
  hosts agreed exactly despite running Python 3.11 and 3.13. M1 changes the
  stakes: a schema and quality profile depends on how a parser infers types,
  handles nulls and sentinels, and orders distinct values, and those behaviours
  do move between library versions. Pinning the parsing layer before the
  artifact is frozen keeps the profile reproducible. The Python minor version
  is deliberately left free --- forcing it would mean fighting the ALCF base
  module for no demonstrated benefit, and the run-record fingerprint already
  makes any divergence visible.
- **Alternatives considered:** (a) pin nothing until a discrepancy appears ---
  rejected, the discrepancy would surface as an unreproducible artifact after
  it had been built on. (b) force both hosts onto the same Python minor version
  --- rejected, costly on the shared filesystem, discards the site's tuned
  base, and addresses a risk that has not materialised. (c) pin everything
  including transitive dependencies via a lockfile --- deferred, heavier than
  the risk warrants; revisit if the pinned set proves insufficient.
- **Consequences:** M1-WP1 must pin before it freezes its artifact, not after.
  Run records must carry the pinned versions, so `pip freeze` fingerprinting
  stays load-bearing. The known Python skew recorded in the M0 report is
  formally accepted rather than merely tolerated.
- **Owner:** GUIDANCE, approved by Kaiyuan Liao. His written approval is
  recorded in `docs/M0_GUIDANCE_GATE_REVIEW.md`, which confirms that
  environment stabilisation moves into M1-WP1, must be completed before the
  schema/quality profile is frozen as authoritative, and does not require the
  two hosts to share an environment manager --- only that parsing and profiling
  behaviour and the relevant dependency versions be controlled and
  reproducible.
- **Affected files:** `requirements.txt`, `src/climrr/runrecord.py`,
  `pyproject.toml`, `docs/M0_GUIDANCE_GATE_REVIEW.md`, M1-WP1.

  **Pin set applied 2026-09-08 (M1-WP1 Phase A).** Not a new decision --- this
  is the execution of the one above, recorded here so the frozen profile can be
  traced to an exact stack:

  | Distribution | Pinned version | Why it is in the pin set |
  | --- | --- | --- |
  | `pandas` | `3.0.5` | cross-check reader (Phase C) |
  | `numpy` | `2.4.6` | pandas' array layer; pinned so pandas' behaviour is determined |
  | `pypdf` | `6.18.0` | data-dictionary text extraction (Phase D) |
  | `pyyaml` | `6.0.3` | config loading in `climrr.paths` |
  | `pytest` | `9.1.1` | the check that gates every commit |

  `pypdf` was chosen over `pdfplumber` because it is pure Python with no
  compiled or system dependencies (`pdfplumber` pulls in `pdfminer.six` and
  Pillow), so the same wheel installs on both hosts. Every pinned version
  publishes cp311 and cp313 wheels for macOS arm64 and manylinux_2_28 x86_64;
  Sophia is glibc 2.34, above that floor. Run records now carry a
  `pinned_libraries` field --- name, pinned version, imported `__version__`,
  and a `matches_pin` flag --- and `tests/test_runrecord.py` fails when the
  running environment drifts from this file.
- **Status:** **decided.** Amends D-004, which otherwise stands.

---

## D-008 --- Data provenance of `FullData.csv`, as stated by Kaiyuan

- **Date:** 2026-09-08
- **Decision:** the provenance of `data/raw/FullData.csv` is recorded as
  Kaiyuan's statement below. It is **stated by Kaiyuan, not independently
  verified**, and every use of it downstream must carry that qualification.

  Statement, verbatim as given:

  > For how I get the .csv file, it is shared by my mentor from ALCF through
  > Box, I downloaded it directly as one file. I downloaded it one week ago but
  > it is definitely not the time it was created. I did not do any extra
  > operation over the .csv file, what you see is what it is to me at the first
  > time

- **What this settles.** Three things, all about *handling* rather than about
  content:
  1. **The chain of custody is short and unbroken on this side.** One file, one
     download, no intermediate tooling on Kaiyuan's part. The bytes pinned in
     `data/manifest.json` are the bytes as delivered.
  2. **No transformation was applied downstream of ALCF.** Whatever produced the
     275-column layout --- the join of the eleven dictionary layers, the stem
     prefixes, the truncated names, the duplicated identifier columns --- was
     done **before** the file reached this project. It is therefore a question
     for the mentor and the ClimRR authors, not something recoverable from
     Kaiyuan's steps. This is the standing answer to the *"did you do this?"*
     half of `METADATA_QUESTIONS.md` Q1, Q10 and Q11; the *"who did, and how?"*
     half remains open.
  3. **The download date is not the creation date**, stated explicitly. The
     acquisition date is now approximately known; the export date is not.
- **EXECUTOR annotation, derived and not stated:** "one week ago" relative to
  2026-09-08 puts the download at approximately **2026-09-01**. That is an
  arithmetic reading of a relative phrase, not a date Kaiyuan gave; the exact
  day is still unknown, and `data/manifest.json` therefore keeps
  `acquisition_date: "unknown"` rather than recording a computed guess. If an
  exact date is wanted, Box records it.
- **What this does not settle, and why no column status changed.** The statement
  names no dictionary section for any CSV column-name stem, so it cannot promote
  any column to `verified_from_dictionary`. Metadata status counts are unchanged
  at 21 / 143 / 28 / 83. Establishing that nobody here modified the file is
  evidence about custody; it says nothing about what a column means. Q1's
  substance --- whether the CSV is the eleven dictionary layers joined side by
  side --- is now unambiguously a question for the mentor and the ClimRR authors.
- **Alternatives considered:** (a) treat the statement as verification of
  provenance --- rejected, an unverified recollection is evidence of a kind but
  not verification, and labelling it as such would let a downstream reader
  inherit more confidence than exists. (b) Write the derived date into the
  manifest --- rejected, D-005 and the M0 gate both record the acquisition date
  as unknown deliberately, and a computed approximation is exactly the kind of
  quiet filling-in the charter forbids.
- **Consequences:** Q18 is answered as far as Kaiyuan can answer it and now asks
  the mentor for the export date instead. Q1, Q10 and Q11 keep their substance
  but are re-aimed at the mentor. Any future claim about how this table was
  assembled must cite the mentor or the ClimRR authors, never this entry.
- **Owner:** Kaiyuan Liao (statement); recorded by the EXECUTOR.
- **Affected files:** `docs/DECISION_LOG.md`, `docs/METADATA_QUESTIONS.md`,
  `data/manifest.json` (unchanged, deliberately),
  `reports/milestones/M1_DATA_GROUNDING_REPORT.md`.
- **Status:** **recorded.** Not a decision that constrains implementation ---
  a provenance fact of stated, unverified standing.

---

## D-009 --- GUIDANCE accepts M1-WP1 and authorises M1-WP2

- **Date:** 2026-09-09
- **Decision:** GUIDANCE records **PASS** on work package M1-WP1 at reviewed
  head `fceee7f06883c18b45fccda7da350fd4c6966ee8`, merged to `main` as
  `62c9137`. This is a **work-package pass, not the M1 milestone gate**; M1
  stays open. The review is tracked at
  [`M1_WP1_GUIDANCE_REVIEW.md`](M1_WP1_GUIDANCE_REVIEW.md).

  Four rulings are in force from this date, each answering a question the WP1
  report raised in its field 13:

  1. **The strict `verified_from_dictionary` bar is confirmed and must not be
     loosened.** A column may not reach that status because a stem/suffix
     pattern looks convincing. Only three kinds of evidence can promote a
     stem-to-section mapping: explicit confirmation from the mentor, the data
     owner or the ClimRR authors; an authoritative export/source-generation
     specification; or another authoritative ClimRR artifact that maps full CSV
     names to dictionary sections. GUIDANCE states its preference plainly:
     retain 21 conservative verified columns rather than inflate the set on an
     unconfirmed inference about how the export was built.
  2. **The two EXECUTOR-authored candidate maps are approved as navigation
     only** --- `STEM_SECTION_CANDIDATES` and `NARRATIVE_CANDIDATES` in
     `src/climrr/dictionary.py`. Their permitted role is to make questions
     specific and to guide inspection. They may not serve as evidence, may not
     promote a column, and may not propagate silently into later phenomenon
     extraction or bridge scoring.
  3. **Index 117 `Aggregate_Resilience_Indicator_` stays in the grounded
     inventory and its `-9` stays unlabelled.** The authorised structural
     conclusion is only that the field has zero variation and so cannot carry
     discriminative information in this file. Calling `-9` missing, no-data,
     invalid or suppressed is not authorised without source confirmation, and
     the column is not to be used in later pilot work until its meaning is
     clarified.
  4. **D-008 stays a user-provided provenance statement** and is not upgraded
     into independently verified source provenance.

  **M1-WP2 --- metadata resolution and citable column dictionary --- is
  authorised**, with the nine acceptance criteria quoted in
  `reports/milestones/M1_WP2_REPORT.md` field 14. M2 semantic-schema design and
  M3 phenomenon extraction remain prohibited, along with aggregation, thresholds,
  literature ingestion, retrieval, embeddings, bridges and QA.
- **Rationale:** the review judges the WP1 status distribution --- 21 / 143 / 28
  / 83 --- an honest measurement of the available evidence rather than a
  weakness of the method, and identifies the primary scientific risk as **false
  metadata closure**: promoting plausible structural correspondence into
  authoritative semantics. Every ruling above exists to keep that promotion
  gated behind a named external source.
- **Alternatives considered:** (a) loosen the verified bar so the nine stem
  families inherit their candidate sections --- rejected by GUIDANCE, this is
  exactly the false-closure risk. (b) Drop index 117 as a constant --- rejected,
  removing it would encode an unproven reading of `-9`.
- **Consequences:**
  - A **new status, `owner_confirmed`**, is introduced in WP2 for semantics
    confirmed by the mentor or the data owner. It is kept **distinct from**
    `verified_from_dictionary`, which remains reserved for what the tracked
    dictionary states in its own words. No resolution record can ever produce
    `verified_from_dictionary`; the machinery refuses it.
  - Every WP2 status change must cite a resolution record in
    `data/metadata/resolutions.yaml` and a decision number, and must be visible
    in `scripts/status_diff.py` output against the WP1 baseline.
  - `reports/milestones/M1_DATA_GROUNDING_REPORT.md` is **frozen as the WP1-stage
    record**; current M1 status moves to
    `reports/milestones/M1_WP2_REPORT.md`.
  - The review's risk 4 --- PDF extraction completeness --- is discharged in
    WP2 Phase B. **Finding: page 3 of the 19-page dictionary PDF is blank.**
    Rendered at 200 dpi from the manifest-verified PDF, its pixels are a single
    uniform value across all three channels, and read as an image it is a white
    page: no field table, no field names, no figure, no scanned content, nothing
    bearing on the 275 columns. Its extracted text is two space characters, which
    is the whole of its content. Pages 2 and 4 render fully at the same settings
    and are the control that the renderer is not at fault. No status changes from
    it, and no manual transcription file was needed.
  - The mentor-facing question inventory is restated for a non-specialist reader
    in `docs/MENTOR_BRIEF.md`, in the priority GUIDANCE set: Q1, Q7, Q8, the
    geographic/join-key questions Q10--Q12, the sentinel questions Q17 and Q9,
    export provenance Q18, then Q2--Q6 and Q13--Q16.
- **Owner:** GUIDANCE, approved by Kaiyuan Liao.
- **Affected files:** `docs/M1_WP1_GUIDANCE_REVIEW.md`,
  `docs/DECISION_LOG.md`, `docs/PROJECT_STATE.md`, `docs/DATA_NOTES.md`,
  `docs/MENTOR_BRIEF.md`, `data/metadata/resolutions.yaml`,
  `src/climrr/dictionary.py`, `scripts/dictionary_coverage.py`,
  `scripts/status_diff.py`, `scripts/rasterize_dictionary_pages.py`,
  `reports/milestones/M1_DATA_GROUNDING_REPORT.md`,
  `reports/milestones/M1_WP2_REPORT.md`.
- **Status:** **decided.**

---

## D-010 --- Pilot-subset path with mentor sign-off

- **Date:** 2026-09-12
- **Status:** **decided.** GUIDANCE ruled **PASS WITH ACTIONS** on 2026-09-13
  (`docs/M1_D010_GUIDANCE_RULING.md`) and **Kaiyuan approved it with the ruling
  incorporated**. The ruling's boundaries, which are part of the decision and
  not commentary on it, are recorded separately as **D-011**; read the two
  together, and where they differ the ruling governs. Implemented in M1-WP3.
- **Decision proposed:**
  1. Introduce a status **`inferred_candidate`** for semantics produced by
     reasoning from column names, value patterns and dictionary spans, always
     with **the reasoning and the spans recorded on the column**. It is a fifth
     status, below `owner_confirmed` and `verified_from_dictionary` and
     distinct from both, and it never silently becomes either.
  2. Interpret **only a pilot subset** of columns that way --- not all 275.
  3. Build **2--3 example event records from real rows** for mentor review, with
     **every assumption listed on the record** it depends on.
  4. **Mentor sign-off on an example promotes the columns that example uses to
     `owner_confirmed`**, through an ordinary resolution record naming those
     columns.
  5. **All other columns remain `unresolved`, explicitly and permanently**,
     unless new evidence appears.
- **Rationale.** Two answers from the 2026-09-10 meeting, recorded as R-001 and
  R-002 in `data/metadata/resolutions.yaml`:
  - **R-001: there is no further metadata.** No newer data dictionary, no
    assembly document or script, no release note. Two of the three evidence
    types D-009 accepts for promoting a stem-to-section mapping --- an
    authoritative export specification, and another authoritative ClimRR
    artifact mapping CSV names to dictionary sections --- are therefore
    **unavailable, not merely unobtained**.
  - **R-002: use a reliable subset, reason out the rest, and show examples.**
    A direction for the project, not a semantic for any column.

  D-009's strict bar was set on the premise that authoritative answers would
  arrive and could be waited for. R-001 removes that premise for two of the
  three routes, and the meeting produced **no per-column answer for any of
  Q1--Q18** on the third. Held unchanged, the project's reachable end state is
  21 dictionary-verified columns and no pilot --- which is not what the data
  owner asked for. This entry proposes the narrowest change that respects both:
  inference is permitted, is **named as inference**, is **confined to a subset**,
  and is **promoted only by a human who can actually confirm it**.
- **Alternatives considered:**
  - **(a) Stop M1 with 21 verified columns and no pilot.** Rejected: it
    contradicts the mentor's direction, and it treats the absence of
    documentation as a reason to abandon the dataset rather than to be explicit
    about what is known.
  - **(b) Promote the EXECUTOR candidate maps to `verified_from_dictionary`.**
    **Prohibited by D-009** and not reopened here. The candidate maps stay
    navigation aids. Note what this proposal does *not* do: `inferred_candidate`
    is a new, weaker status, not a relabelling of the candidate maps as
    evidence.
- **Consequences if adopted:**
  - **M1 gate criterion 1 would be evaluated on the pilot subset**, not on all
    275 columns, and the gate would have to say so explicitly.
  - **GUIDANCE must authorise hand-worked example construction ahead of M2.**
    Building event records from real rows is an M2 deliverable; doing it during
    M1 is a deliberate reordering and needs a ruling, not an assumption.
  - A fifth status, its reasoning field, and its promotion path would need to be
    built into `climrr.dictionary` and the resolution schema.
- **Consequence already in force, independent of this entry:** Q0 is closed,
  answered in the negative (R-001). No authoritative artifact is coming.
- **An assumption inside R-002 that is not yet established:** "each row stands
  for one event" is **Kaiyuan's reading** of the mentor's direction, not a
  statement she made in those terms. It is the grain of the whole proposed
  pilot, and it is to be **confirmed with her by presenting examples** --- it is
  not assumed in the meantime, and no work here depends on it.
- **Owner:** COORDINATOR (drafted). **Approved by Kaiyuan Liao 2026-09-13, with
  the GUIDANCE ruling incorporated; GUIDANCE ruled PASS WITH ACTIONS.**
- **Affected files:** `src/climrr/dictionary.py`,
  `data/metadata/inferred_candidates.yaml`, `scripts/dictionary_coverage.py`,
  `scripts/status_diff.py`, `docs/PILOT_SUBSET.md`,
  `reports/milestones/M1_WP3_REPORT.md`. Note what is **not** in that list:
  `data/metadata/resolutions.yaml` is untouched by this decision, because the
  status it introduces may not be reached through a resolution record.

---

## D-011 --- The GUIDANCE ruling on D-010, and the boundaries it sets

- **Date:** 2026-09-13
- **Status:** **decided.** This entry records the ruling itself
  (`docs/M1_D010_GUIDANCE_RULING.md`, gate status **PASS WITH ACTIONS**), placed
  by Kaiyuan and approved by him as project owner. D-010 says what the project
  will do; **D-011 says what it may not do while doing it**, and the limits are
  the substance of the approval rather than caveats attached to it.
- **Decision:**
  1. **`inferred_candidate` is approved, with boundaries.** It means "a reasoned
     interpretation judged plausible enough to test in an example, but not
     established as source truth". Every record carries the column index and
     name, the proposed meaning, any proposed unit/scenario/horizon/season,
     dictionary spans, name evidence, value evidence, explicit reasoning,
     unresolved alternatives, and a statement that it is neither verified nor
     owner-confirmed. **It may not be presented as verified.** A record is
     required per column: membership in an EXECUTOR-authored candidate map is
     not a reason, and the candidate maps remain navigation aids.
  2. **`verified_from_dictionary` is unchanged.** D-009's strict bar is not
     reopened, narrowed or widened by any part of this entry.
  3. **Mentor sign-off promotes only what was explicitly confirmed.** Sign-off
     on an example is a valid route to `owner_confirmed`, but a broad "yes, this
     is the kind of example I want" confirms **nothing** about the field
     semantics embedded in it. A resolution record must distinguish confirmed
     from unconfirmed semantics field by field.
  4. **M1 gate criterion 1 is evaluated on the pilot subset**, not on all 275
     columns. M1 may pass with a small subset whose fields meet the metadata
     requirements while every other column stays explicitly unresolved,
     undocumented and unused. **The scope narrows; the rigour does not.**
  5. **M1-WP3 is authorised**: 2--3 row-centered candidate examples built from
     real rows, ahead of M2 and deliberately out of milestone order, because
     examples are now the instrument required to resolve M1 metadata with the
     data owner. They are **not** canonical M2 phenomenon records.
  6. **"Row = event" remains an assumption under review.** It is Kaiyuan's
     reading of the mentor's direction, not her words, and it is to be confirmed
     by showing her examples. Until then no wording may present a row as an
     observed climate event.
- **Rationale.** The ruling's own: fact, inference and owner confirmation must
  remain explicitly separated, and the five named scientific risks --- AI
  reasoning becoming de facto ground truth, confirmation by impression rather
  than by semantics, a conceptually wrong row grain, cherry-picking
  easy-to-narrate fields, and example construction drifting into M3 --- are each
  answered by one of the boundaries above rather than by intent.
- **Consequences, all of them in force now:**
  - A fifth status exists in `src/climrr/dictionary.py`, settable **only** by a
    record in the new tracked `data/metadata/inferred_candidates.yaml` --- never
    by the dictionary rules, never by the candidate maps, and never by a
    resolution record, which the validator refuses by name.
  - `scripts/status_diff.py` shows every column that gains it, citing the
    IC-record, and fails the run if a column holds the status without one or
    falls into it from a stronger one.
  - Examples are built under `artifacts/examples/`, and their mentor-readable
    prose is **generated from the structured record by template**, so that no
    clause resting on an inferred field can appear without a `[provisional: …]`
    label.
- **What this entry does not authorise**, restated from the ruling because the
  temptation runs the other way: no broad AI labelling of the table, no
  inference for all 275 columns, no promotion on model confidence or naming
  plausibility, no phenomenon extraction, geographic aggregation, salience or
  magnitude criteria, literature ingestion, claim extraction, semantic matching,
  bridge validation or QA generation.
- **Owner:** GUIDANCE. **Approved by Kaiyuan Liao, 2026-09-13.**
- **Affected files:** `docs/M1_D010_GUIDANCE_RULING.md` (the ruling as placed),
  `src/climrr/dictionary.py`, `data/metadata/inferred_candidates.yaml`,
  `scripts/dictionary_coverage.py`, `scripts/status_diff.py`,
  `src/climrr/examples.py`, `scripts/build_examples.py`,
  `docs/PILOT_SUBSET.md`, `docs/MENTOR_EXAMPLES.md`.

---

## D-012 --- The M1-WP3 pre-meeting GUIDANCE review, and the framing it required

- **Date:** 2026-09-13
- **Status:** **decided.** Records the pre-meeting review
  (`docs/M1_WP3_PREMEETING_GUIDANCE_REVIEW.md`, gate status **REVISE**), placed
  by Kaiyuan and taken at reviewed head `c8f4711` on `work/m1-wp3`. The review is
  deliberately bounded: **the scientific design is accepted and the required
  change is to mentor-facing framing and report bookkeeping only.**
- **What GUIDANCE decided, and it is now settled:**
  1. **The 41-column subset is approved.** "Small" is not a percentage
     threshold; what matters is that every added field has a bounded role and
     that the subset does not sprawl across the table. 21 verified, 20 adjacent
     fields with a specific job, 234 untouched, the undocumented families still
     excluded.
  2. **The three-column stem probe stays.** It is the smallest set that tests a
     historical, a projected and a change value under one stem-to-section
     assumption, and one mentor decision on that link clarifies the assumption
     under 101 columns. Removing it "would make the subset numerically smaller
     but scientifically less useful". **Do not shrink the subset to improve the
     percentage.**
  3. **All three standing cautions are approved** --- Fire Weather Index,
     modeled historical baseline, and rendering an empty cell as "no value in
     this file". They are **repository-level rendering rules, not hidden
     semantic interpretations**, and inserting them conditionally does not
     violate the raw / semantics / presentation separation. This answers the
     question M1-WP3's report put to GUIDANCE under criterion 6.
  4. **Criterion 6 is satisfied by the architecture**, and was not satisfied by
     the mentor-facing document as delivered --- see the required action below.
  5. **The stale metadata-hash disclosure is accepted with no scientific rerun.**
     Counts, selected columns and the three examples were unaffected, the
     artifact was regenerated, a regression test now rejects a tracked-metadata
     hash mismatch, and the old artifact was verified to fail it. GUIDANCE calls
     that "the correct remediation".
  6. **The example rows and the IC records are unchanged.**
- **The one required action, and why it was required.** Some **inferred location
  semantics were presented as established fact outside the explicit confirmation
  surface.** `docs/MENTOR_EXAMPLES.md` carried headings reading
  `Stephens County, Oklahoma` and framing reading `Where it is:` while `NAME`,
  `State` and `State_Abbr` are `inferred_candidate` fields whose readings were
  being submitted for confirmation on that very page. The generated field-level
  prose was correct throughout --- every inferred clause wrapped
  `[provisional: ...]`, enforced by the build --- so the defect was precisely
  that **the hand-authored surface bypassed machinery the generated surface
  obeyed**. Asking "is `NAME` a county name?" further down the page does not
  undo the anchoring, and the anchoring matters here because these columns appear
  nowhere in the dictionary, the Census vintage is unknown, and the coordinate
  reference system is unknown.
- **What was changed, in full:**
  - example titles are neutral --- `row OID_ 1, Crossmodel R106C361`;
  - `Where it is:` became `Location-related raw fields: NAME = Stephens, State =
    Oklahoma, ...`, quoting stored strings under a label that claims nothing and
    saying that the four columns' meaning is checklist lines 10--15, unsettled;
  - the location checklist item was **split three ways** --- a structural
    observation (49 distinct non-empty values, 7 blank rows) with nothing to
    confirm, the proposed interpretation, and a question conditional on that
    interpretation --- so that one tick cannot confirm a character count and a
    semantic claim together. This answers the review's "compound confirmation"
    risk. Line numbering moved from 14 lines to 16, and every cross-reference
    with it;
  - a **bounded guard** was added,
    `test_no_unwrapped_location_semantic_in_the_hand_authored_framing`, checking
    the hand-authored surface for a fixed list of geographic words outside
    `[provisional: ...]` wrappers and outside backticked file content, with an
    allow-list for the checklist rows that pose them as questions. A second test
    feeds the rejected heading back through it. As the review allows, this is a
    bounded word check and not natural-language analysis;
  - the WP3 report's branch, head and push state now match the reviewed packet.
- **What was deliberately not changed:** the 41-column subset, the three
  structural selection rules, the three selected rows, the 20 IC records, the
  generated field-level presentation, the three standing cautions, and the
  mentor-confirmation protocol. **No artifact under `artifacts/` was
  regenerated**, and the coverage report and three example records remain
  byte-identical to the reviewed state.
- **Consequence.** The three examples go to the mentor meeting of
  **2026-09-17**. GUIDANCE states no remaining scientific objection once the
  framing is corrected.
- **A standing rule this decision establishes**, beyond the immediate fix: **a
  provisional-labelling discipline enforced only where output is generated is not
  enforced.** Hand-authored framing around generated content is part of the
  mentor-facing surface and is held to the same standard, by a test where a test
  is practical.
- **Owner:** GUIDANCE. **Placed and approved by Kaiyuan Liao, 2026-09-13.**
- **Affected files:** `docs/M1_WP3_PREMEETING_GUIDANCE_REVIEW.md` (the review as
  placed), `docs/MENTOR_EXAMPLES.md`, `reports/milestones/M1_WP3_REPORT.md`,
  `tests/test_examples.py`, `docs/PROJECT_STATE.md`.

---

## D-013 --- The M1-WP3b GUIDANCE ruling: a milestone-order exception, and what it required

- **Date:** 2026-09-13
- **Status:** **decided.** Records the M1-WP3b ruling, gate status **PASS WITH
  ACTIONS**, placed by Kaiyuan and relayed to the EXECUTOR by the COORDINATOR.
- **How this entry was written, and what has since been checked against it.**
  The ruling document `docs/M1_WP3B_GUIDANCE_RULING.md` was **not yet in the
  repository** when this entry was written, so the entry records the decisions
  **as relayed by the COORDINATOR** and reconstructs no criterion text, action
  text or numbering beyond what was relayed. Kaiyuan placed the document on
  **2026-09-13**. It has since been read against this entry. **The substance
  agrees; six discrepancies of attribution and coverage were found, none of them
  a decision recorded here that the ruling does not make.** They are listed in
  `reports/milestones/M1_WP3b_PROTOTYPE_REPORT.md` field 13, **and this entry was
  deliberately not edited to match the ruling** --- an append-only log records
  what was decided when, and a silent correction would destroy the evidence that
  the package was built from a relay.

### 1. The milestone-order exception

**M1-WP3b is admitted as an explicit exception to the milestone order:** early
**M3-style validation** --- phenomenon units, geographic aggregation, a magnitude
field --- carried out **while M1 is still open**. The D-010/D-011 boundaries that
forbid those three inside an M1-WP3 example are not repealed; the exception is
granted to this package, for the purpose of validating the scientific object
before the project builds on it.

**What follows, and is enforced in code and in every generated page:**

- every prototype record carries `"validation_only": true`;
- every record's `description` **opens** with the banner **"Prototype for
  scientific-object validation. Not an accepted phenomenon record."**, and so
  does every page of `docs/PHENOMENON_PROTOTYPES.md` and of
  `docs/GROUP_MEETING_2026-09-14.md`;
- the schema stays versioned `p0-prototype`, so adopting it remains a visible
  act;
- the package stays unmerged and unpushed;
- `reports/milestones/M1_WP3b_PROTOTYPE_REPORT.md` proposes no gate status.

### 2. Criterion 7 --- a percent change may not be averaged

**The ruling found a real defect and it is fixed.** `P-COUNTY-1` reported an
**unweighted mean of `wildfire_summer_Pend`**, a column the dictionary itself
labels "Percent Change". The mean of per-cell percent changes weights a cell
with a near-zero baseline as heavily as one with a large baseline, and it is not
the percent change of the aggregate. The number was reported in `V` and repeated
in the generated description.

**What changed:**

- the mean of `Pend` is gone from `V` and from every generated sentence;
- **every per-cell `Pend` value is kept** in the record, complete;
- the corroboration line is now a **count**: "`wildfire_summer_Pend` is positive
  on 10 of 10 member cells";
- the rule is **general, not a patch on one column.**
  `climrr.phenomenon.aggregate_column` **refuses** any column whose recorded
  dictionary type contains `Percent Change` or `Text ID`, and any column in the
  location family --- `X` and `Y` parse as decimals and their mean would be a
  centroid this project has not defined and could not justify without the
  coordinate reference system it does not know. A refused column reports counts
  of sign, never a mean, and `V.columns_not_averaged` names it and says why;
- tests pin the refusal for a percent-change column, an identifier column and
  every location column, **and** pin that an ordinary quantity column is *not*
  refused --- a guard that refuses everything would be worse than none.

**The standing rule this establishes:** *a column's dictionary type decides what
arithmetic it admits.* Whether the characters parse as a number is not the
question.

### 3. The schema letters --- two conventions, neither settled

The ruling defines **S = scenario, T = temporal horizon, C = compared quantity**,
and asks for a **P = provenance** field. The mentor and Kaiyuan use **S = season,
T = horizon, C = scenario**.

**Decision: the code emits the mentor's letters**, because they are the ones she
has already seen in `docs/MENTOR_EXAMPLES.md` and in the prototypes, and
changing them now would mean changing what she is being asked about. **`P` is
added as an explicit field** --- the per-field status map already existed and is
now named `P` rather than `provenance_statuses`. **Both conventions travel
together** in every record's `P.letter_reading_note`, in the module docstring,
in `docs/PHENOMENON_PROTOTYPES.md`, and here, **for the next GUIDANCE packet to
settle.**

The two agree on `P` and on everything a record carries. They differ on which
letter names the scenario and on whether a letter names the season or the
compared quantity. **No number depends on the choice**, and no code reads a
letter as a key to a meaning.

### 4. Action 10 / criterion 10 --- say what is ranked, and against what

Every `M` field now states:

- **what is ranked**: the **signed** change value. The sign is kept, so a
  decrease ranks below a no-change and a no-change below an increase. PR-1 does
  **not** rank on absolute magnitude. This matters because a unit in the lower
  third may be one with a **large decrease** rather than one where little
  changed, and a reader assuming the other convention would read it backwards;
- **the exact reference population**, assembled from the counts rather than
  asserted --- which key forms a unit, how many keys there are, the inclusion
  test and how many it includes and excludes, how a unit's change value is
  computed, and that units whose label is the empty string are counted.

The same two facts appear inside the generated magnitude clause, so they travel
with the sentence rather than only with the JSON.

`docs/GROUP_MEETING_2026-09-14.md` now names the **`GEOID` column** and the
**`(State, NAME)` label** where it previously wrote "the tract-like id column"
and "county label", and carries the sentence the ruling asked for: **"The `GEOID`
column does not determine the `(State, NAME)` label: 3,234 `GEOID` values appear
under more than one label. What that means is an open question for the data
owner."**

### 5. What did not change

No number in any record changed as a result of this ruling except by the removal
of the `Pend` mean. The three units, the pilot subset, the assumptions register,
the provenance discipline, PR-1's arithmetic, and the standing cautions are all
as M1-WP3b delivered them.

- **Alternatives considered on the letters:** (a) adopt the ruling's letters ---
  rejected, it changes what the mentor has already seen two days before she sees
  it again, for no gain in meaning. (b) emit both sets of letters in every field
  --- rejected, it doubles the surface a reader must hold without deciding
  anything.
- **Alternatives considered on the refused columns:** (a) patch `P-COUNTY-1`
  only --- rejected, the same defect would reappear on any percent-change column
  in any future variable. (b) report min, max and median of a percent change in
  place of the mean --- rejected as re-opening the same argument; a count of
  signs makes no arithmetic claim about the quantity.
- **Consequences:** `V.per_column[...].aggregates` is `None` for a refused column
  rather than absent, so a refusal cannot be mistaken for an oversight. Any
  future variable that reaches for a mean of a percent-change or identifier
  column will fail the build rather than produce a number.
- **Owner:** GUIDANCE. **Placed and approved by Kaiyuan Liao, 2026-09-13**,
  relayed by the COORDINATOR.
- **Affected files:** `src/climrr/phenomenon.py`,
  `scripts/build_phenomenon_prototypes.py`,
  `artifacts/phenomena/prototypes/P-CELL-1.json`,
  `artifacts/phenomena/prototypes/P-COUNTY-1.json`,
  `artifacts/phenomena/prototypes/P-STATE-1.json`,
  `docs/PHENOMENON_PROTOTYPES.md`, `docs/GROUP_MEETING_2026-09-14.md`,
  `reports/milestones/M1_WP3b_PROTOTYPE_REPORT.md`, `docs/PROJECT_STATE.md`,
  `tests/test_phenomenon.py`, `tests/test_group_handout.py`.
  **Not present and outstanding: `docs/M1_WP3B_GUIDANCE_RULING.md`.**

---

## D-013-A1 --- Amendment to D-013, after reading the ruling as placed

- **Date:** 2026-09-13
- **Status:** **decided.** An **amendment**, appended. **D-013 is not rewritten**
  --- the log is append-only, and the entry as written is the evidence that the
  package was built from the COORDINATOR's relay before
  `docs/M1_WP3B_GUIDANCE_RULING.md` was placed. This entry corrects the
  citations, records the ruling's full requirement set, and says which items
  were met when, and which were closed afterwards.

### 1. Citations D-013 gets wrong, corrected

D-013 §4 is headed "Action 10 / criterion 10". One half is right and one is not.

| D-013 says | The ruling says |
| --- | --- |
| "action 10 / criterion 10" for the magnitude requirements | **Acceptance criterion 10** is right: "`M` records reference population, ranking rule, provisional status, and non-use in selection." |
| — | **Required action 10 is not about magnitude.** It reads "Keep the literature probe as a query-field stub only." |
| — | The magnitude reference population is **required action 6**: "Define the magnitude reference population exactly." |
| — | Signed-versus-absolute ranking comes from **evidence check 5**, which is prose and not a numbered action at all. |

**Nothing built on those citations is wrong** --- the work satisfies criterion
10, action 6 and evidence check 5. Only the pointer was wrong.

### 2. Who found the averaged percent change

D-013 §2 says "the ruling found a real defect". **The ruling names no defect.**
It states the general rule twice --- evidence check 3, "Do not average
identifiers, categorical labels, percentages, or quantities for which a mean is
not scientifically interpretable", and acceptance criterion 7, "Means are used
only for meaningfully averageable quantities" --- and never mentions
`P-COUNTY-1`, `wildfire_summer_Pend`, or any specific column.

**The averaged `Pend` was identified by the COORDINATOR, reading the package
against the ruling's general rule.** The fix is unchanged and is correct either
way; the attribution is not.

### 3. The ruling's eleven required actions, and where each stands

D-013 records four, because four is what the relay carried as needing action.
There are eleven.

| # | Required action | Status |
| ---: | --- | --- |
| 1 | Record WP3b as an explicit milestone-order exception | **met** by D-013 §1 |
| 2 | Label every prototype `validation_only` or equivalent | **met** --- `validation_only` plus the banner on every record and page |
| 3 | Preserve raw grouping keys separately from provisional geographic labels | **met as built** --- `G.identifier` holds the stored strings, `G.member_cells` the raw `Crossmodel` keys, and the interpretation of either is `inferred_candidate` carried in `P` |
| 4 | Store source columns, operations, counts, and exact member-row provenance for every aggregate | **met as built** --- complete member lists and complete per-cell values, never a sample |
| 5 | Keep unweighted mean explicitly provisional and non-generalized | **was not met; now met.** Evidence check 3 requires the verbatim label "provisional aggregation rule for representation validation". It now travels beside every `unweighted_mean` in every record, in the generated prose, in `PHENOMENON_PROTOTYPES.md`, in the register and in the handout, with tests |
| 6 | Define the magnitude reference population exactly | **met** --- every `M` carries the definition, assembled from the counts |
| 7 | Ensure magnitude does not drive prototype selection | **met as built** --- the three units are fixed by identity before a value is read, and the records say so |
| 8 | Record the sign convention used for `D` | **met as built** --- A-DIR1, the named change operation, and `D` provisional throughout because the convention is unresolved |
| 9 | Preserve per-field epistemic status through aggregation and templated descriptions | **met as built** --- `derived_status` takes the weakest input status, and the label guard fails the build if a weak value reaches the prose bare |
| 10 | Keep the literature probe as a query-field stub only | **met as built** --- zero retrieval, and the record says so |
| 11 | Maintain an assumptions register with assumption ID, affected fields, rationale, failure mode, verification path, and status | **was not met; now met.** The register had ID, statement, affects, verification path and status. **Rationale** and **failure mode** are now separate columns for all twelve assumptions, with the statement kept as its own column |

**Two of the eleven were gaps** --- 5 and 11 --- and both were closed after the
ruling was read back. The other nine were met by the package as built.

### 4. The ruling's letter set, and what it actually asks of `P`

The ruling's dimensions, verbatim:

> **G** — geography / level; **H** — hazard or climate concept; **S** —
> scenario; **T** — temporal horizon; **C** — compared quantity / change;
> **D** — direction; **M** — magnitude; **V** — supporting numeric evidence and
> operation.
>
> Also preserve **P — provenance / epistemic status**, either explicitly or per
> field.

Three things D-013's letters section does not record:

1. **The ruling writes the order `G, H, S, T, C, D, M, V`**, with `V` last. This
   schema orders them `G H S T C V D M`, with `V` in position six.
2. **The ruling reads `V` as "supporting numeric evidence and operation".** This
   schema reads it as values, and carries the operation inside it --- compatible
   in content, different in emphasis.
3. **The ruling allows `P` "either explicitly or per field".** The per-field
   provenance map **already satisfied it** before D-013 was written. Naming it
   `P` was therefore an improvement in legibility, **not** the closing of a gap,
   and D-013 reads the requirement more strictly than the ruling states it.

**The letter disagreement D-013 records stands and is not resolved here.** The
ruling has no letter for season and this schema has none for the compared
quantity, which lives in `V.change`. The mentor's letters are still what the
code emits, and the next GUIDANCE packet still chooses.

- **Owner:** EXECUTOR, on COORDINATOR instruction. Amends D-013, which stands as
  written.
- **Affected files:** `docs/DECISION_LOG.md`, `src/climrr/phenomenon.py`,
  `scripts/build_phenomenon_prototypes.py`, `docs/PHENOMENON_ASSUMPTIONS.md`,
  `docs/PHENOMENON_PROTOTYPES.md`, `docs/GROUP_MEETING_2026-09-14.md`,
  the three prototype records, `reports/milestones/M1_WP3b_PROTOTYPE_REPORT.md`,
  `tests/test_phenomenon.py`, `tests/test_group_handout.py`.

---

## D-014 --- Proceed on the "our reading" basis, with every provisional status carried through

- **Date:** 2026-09-28
- **Status:** **decided.**
- **Owner:** **Kaiyuan Liao.**
- **Context.** The answer sheet in `docs/MENTOR_EXAMPLES.md` was prepared for
  the mentor one-on-one of 2026-09-17 and carried to the one of 2026-09-24. **At
  neither was it reviewed** (R-003). No line was answered. The group meeting of
  2026-09-14 saw the prototypes and the handout and raised **no material
  objection to the prototype-unit design**; the group is not the data owner and
  its feedback confirms no column semantic (ruling action 12 of
  `docs/M4_WP0_GUIDANCE_RULING.md`). No owner review is available on any
  near date.
- **Decision.** Proceed with the prototype representation **on the "our
  reading" basis**, in order to test what question-answer material could be
  generated from it. **Every `inferred_candidate` and `derived_from_inferred`
  status is carried through to every downstream artifact**, and any QA that is
  ever shown will state that it rests on those statuses.
- **What this is not.** **It promotes nothing.** No column moves; no status is
  upgraded, relabelled or rounded up to "assumed confirmed". It does not
  authorise QA generation --- the M4-WP0 ruling states "QA generation is still
  not authorized", and that stands until a ruling says otherwise.
- **Rationale.** R-002 gave the direction --- use what can be reasonably
  explained, build examples, connect to the literature. No owner review has
  happened in two scheduled attempts, and the project cannot hold M1 and M4
  both closed while waiting for one. Carrying the provisional status everywhere
  is what makes proceeding honest rather than a quiet promotion.
- **Consequence for the M1 gate.** **M1 gate criterion 1 will be evaluated with
  provisional statuses explicitly declared**, not with owner-confirmed ones. The
  gate packet will say so in its first line on that criterion. Whether GUIDANCE
  accepts M1 on that basis is GUIDANCE's call, not this decision's.
- **Alternatives considered.** (a) Wait for the mentor --- rejected by the owner:
  two meetings have passed without a review, and nothing in the schedule
  changes that. (b) Treat the group's lack of objection as confirmation ---
  rejected, and forbidden by ruling action 12. (c) Promote the twenty
  `inferred_candidate` columns on the owner's own authority --- rejected; D-010
  and D-011 reserve `owner_confirmed` for the data owner's explicit answer.
- **Affected files:** `data/metadata/resolutions.yaml` (R-003),
  `artifacts/profiles/dictionary_coverage.json`,
  `artifacts/profiles/status_diff.md`, `docs/MENTOR_BRIEF.md`,
  `docs/PROJECT_STATE.md`, `reports/milestones/M4_WP0_REPORT.md`.

---

## D-015 --- The M4-WP0 GUIDANCE ruling: corpus provenance and inventory, and nothing more

- **Date:** 2026-09-28
- **Status:** **decided.**
- **Owner:** **GUIDANCE**; **approved by Kaiyuan Liao**, who placed
  `docs/M4_WP0_GUIDANCE_RULING.md` in the repository. Gate status: **PASS WITH
  ACTIONS**. The package is named **M4-WP0 --- Literature Corpus Provenance and
  Inventory**, not M1-WP5.
- **What the ruling decides.**
  1. **The collection query is pinned.** `data/metadata/literature_query.txt`,
     byte for byte as received, SHA-256
     `5a7ddf537d343b73fa0887e5f11ffbe3965fd25811f2adfc25cacee66f0ee1e5`, with a
     provenance block in `data/manifest.json` that keeps what the supplier
     reported apart from what the project verified, and writes every unknown
     as `unknown`.
  2. **A deterministic parser.** `climrr.litquery` decomposes the query into its
     Boolean structure, hazard groups and context terms, with character offsets
     back into the source. Lexical normalization only; no reinterpretation. The
     parse is a separate derived artifact,
     `artifacts/literature/query_parsed.json`.
  3. **The comparison is named query-scope coverage**, never corpus coverage.
     It distinguishes `exact_query_term`, `normalized_lexical_match` and
     `absent_from_query`; `inferred_conceptual_relationship` is defined and
     **not used**.
  4. **An external inventory, by byte reads only.** The corpus stays outside the
     repository. Every file gets a stable id, relative path, format, size,
     SHA-256, duplicate group and accessibility status. No content parsing, text
     extraction, rendering, metadata extraction or semantic inspection.
  5. **QA generation is still not authorised.** Nor are paper reading, claim
     extraction, prototype matching, semantic bridges, hazard labels for
     individual papers, retrieval or embeddings.
  6. **The shape of M4-WP1.** A small deterministic literature-ingestion and
     structured-claim pilot of about 6--12 unique papers, drawn **from the
     frozen manifest by rule, independent of prototype relevance**, extracting
     claims **without** deciding whether they match a prototype. Prototype-to-
     claim compatibility begins in M5.
- **What M4-WP0 found that the work package did not anticipate.**
  - **The query's first disjunction holds eleven hazard groups, not ten.** The
    parse is reported as found; nothing was merged to make ten.
  - **`artifacts/literature/` was caught by the `literature/` rule in
    `.gitignore`**, which exists to keep the corpus out. A narrow negation,
    `!artifacts/literature/`, admits the inventory artifacts only; the corpus
    rule is unchanged, and `tests/test_corpus.py` checks that no tracked
    artifact holds the corpus path.
- **Alternatives considered.** On the ignore rule: (a) move the artifacts to a
  directory not named `literature` --- rejected, the work package names the
  path; (b) anchor the corpus rule to `/literature/` --- rejected as a wider
  change than needed.
- **Affected files:** `data/metadata/literature_query.txt`, `data/manifest.json`,
  `data/MANIFEST.md`, `.gitattributes`, `.gitignore`,
  `config/local_paths.example.yaml`, `src/climrr/litquery.py`,
  `src/climrr/queryscope.py`, `src/climrr/corpus.py`,
  `scripts/parse_literature_query.py`, `scripts/query_scope_coverage.py`,
  `scripts/inventory_corpus.py`, `artifacts/literature/*`,
  `docs/LITERATURE_QUERY_SCOPE.md`, `docs/LITERATURE_CORPUS_INVENTORY.md`,
  `docs/METADATA_QUESTIONS.md`, `docs/MENTOR_BRIEF.md`,
  `docs/SOPHIA_RUNBOOK.md`, `reports/milestones/M4_WP0_REPORT.md`,
  `tests/test_litquery.py`, `tests/test_queryscope.py`, `tests/test_corpus.py`.

---

## D-016 --- M4-WP0 reviewed: PASS; the chain merge authorized; M4-WP1 authorized

- **Date:** 2026-09-28
- **Status:** **decided.**
- **Owner:** **GUIDANCE**; **approved by Kaiyuan Liao**, who placed
  `docs/M4_WP0_REVIEW_MERGE_WP1_GUIDANCE_RULING.md` in the repository. Overall
  gate status **PASS WITH ACTIONS**. Reviewed head: **`1e2fd9f`**, pushed to
  `origin/work/m4-wp0`.
- **What the ruling decides.**
  1. **M4-WP0: PASS.** The two disclosed slips --- the scanner hit repaired
     without weakening the scanner, and the mistyped CSV hash caught against
     the file --- do not reopen it.
  2. **Merge strategy.** The linear chain `work/m1-wp2` → `work/m1-wp3` →
     `work/m1-wp3b` → `work/m4-wp0` is merged as **one `--no-ff` merge of
     `work/m4-wp0` into `main`**, after a bookkeeping refresh of the report and
     `PROJECT_STATE.md` to the reviewed head and the real push state. pytest and
     the scanner run on the merge result, and the merge SHA is recorded as the
     new authoritative integrated state.
  3. **The merge does not pass M1.** M1 remains open. D-014 still promotes
     nothing to `owner_confirmed` and turns no `inferred_candidate` into
     verified truth.
  4. **M4-WP1 authorized** as a deterministic **10-paper** ingestion and
     structured-claim pilot:
     - **sample rule:** every 190th stable `LIT` item beginning from
       `LIT-000001`, while preventing the later member of an exact-byte
       duplicate group from appearing as a second unique sample item; the
       sample, the rule and the corpus-manifest SHA are **frozen before any
       sampled file is opened**. The sample is **not statistically
       representative** and must not be described as such;
     - **evidence locations:** item id + corpus-manifest SHA + file SHA-256 +
       JSON key or full JSON path + `char_start` / `char_end` as **zero-based,
       half-open `[start, end)` Unicode code-point offsets against the exact
       JSON string value after JSON decoding and before any normalization**,
       plus the exact evidence text or its hash. No offset is computed after
       lower-casing, whitespace compression, Markdown conversion or sentence
       joining;
     - **negative outcomes are valid:** `off_topic`, `no_eligible_claim`, parse
       failure, ambiguous-only. Off-topic items stay in the result and are not
       replaced. The JSON schema encountered is documented, not assumed;
     - **local-only execution** is approved; no Sophia corpus transfer is
       required now;
     - **no prototype matching**, no prototype-guided reading, no supporting /
       contradicting labels, no embeddings, no corpus-wide search.
  5. **The Wuhan anecdote does not change the sample.** One file that appeared
     off-topic is not a corpus property; changing the sample for it would
     introduce relevance-based selection bias.
  6. **QA generation is still not authorized.** Nor is M5.
- **Affected files:** `docs/M4_WP0_REVIEW_MERGE_WP1_GUIDANCE_RULING.md` (tracked
  as placed), `reports/milestones/M4_WP0_REPORT.md`, `docs/PROJECT_STATE.md`,
  `docs/DECISION_LOG.md`.

## D-017 --- M4-WP1 reviewed: PASS WITH ACTIONS; M5-WP1 authorized as machinery validation

- **Date:** 2026-10-08
- **Status:** **decided.**
- **Owner:** **GUIDANCE**; **approved by Kaiyuan Liao**, who placed
  `docs/M4_WP1_REVIEW_M5_WP1_GUIDANCE_RULING.md` in the repository. Reviewed
  head: **`7ded08e`**, pushed to `origin/work/m4-wp1`.
- **What the ruling decides.**
  1. **M4-WP1: PASS WITH ACTIONS**, as an ingestion and structured-claim
     pilot. All 27 claims are **single-reader provisional** literature claims,
     exact-source anchored, until an independent reading closes that.
  2. **Tracked verbatim excerpts are kept**, under **minimal-evidence-window
     discipline**: retain only the smallest passage needed to support the
     claim or decision; do not track whole sections for convenience; do not
     concatenate large source passages into reports; **hash + offsets remain
     the authoritative locator**; if text must later be removed, the record
     must stay reconstructible from the external corpus and the offsets.
     Replacing excerpts with hash + offsets only is **not** adopted.
  3. **The scope rule is accepted:** `in_scope_hazard` may yield claims;
     `off_topic` is terminal with zero claims; `ambiguous` → `ambiguous_only`
     with zero promoted claims. It validates the pilot rule, not a universal
     ontology of climate-hazard papers.
  4. **`LIT-000571` → `in_scope_hazard` (borderline), accepted.
     `LIT-000761` → `ambiguous_only`, accepted.**
  5. **A second, blind, independent reader is required** over **all ten**
     papers --- not a subsample --- **before** any claim is accepted as M5
     evidence, before any table↔literature pair is accepted as a bridge,
     before "zero compatible pairs" becomes a conclusion about the sample, and
     before any claim becomes QA evidence. It is **not** required before M5
     machinery is implemented. The second reader sees neither the prototypes
     nor the first reader's scope labels or claims during initial extraction;
     a fresh model session without prototype or first-pass context is
     acceptable, followed by explicit adjudication. Planned as **M4-WP1b**.
  6. **Climate scenario and experimental condition are split.** Laboratory
     treatment levels are not climate or emissions scenarios. The two
     `LIT-000191` treatment values move to a new `experimental_condition`
     dimension (`explicit` / `inferred` / `unknown`); after the move,
     **`scenario` is `unknown` for 27/27 WP1 claims.** Every claim also
     carries `claim_validation_status`, with vocabulary
     `single_reader_provisional`, `independently_confirmed`,
     `adjudicated_modified`, `rejected_on_review`; all 27 are
     `single_reader_provisional`.
  7. **M5-WP1 authorized** as **deterministic negative-case compatibility
     machinery validation** on the fixed 27 claims × 3 prototypes = 81 pairs,
     five dimensions each (concept, geography, time, scenario, direction),
     each `compatible` / `incompatible` / `not_evaluable` with rule ID, both
     compared values and a reason. No embeddings, no LLM pair judgement. Its
     outputs are validation results over provisional claims, not accepted
     bridges. The ruling's 22 acceptance criteria govern it.
  8. **A relevance-guided M4-WP2 becomes justified only if** M5-WP1 shows:
     (i) the deterministic machinery works correctly on all 81 pairs; (ii) the
     content-independent sample yields no fully compatible pair, or too few
     positives to exercise the positive case; (iii) failure modes are visible
     dimension by dimension; (iv) WP0 independently shows prototype concepts
     present in collection vocabulary; (v) the second-reader / adjudication
     work does not materially overturn the negative pilot conclusion. It
     would optimize candidate yield, not estimate prevalence, and its
     retrieval rule returns to GUIDANCE after M5-WP1.
  9. **QA generation is still not authorized.**
- **Closure actions done on `work/m4-wp1`** (this entry's commit): schema split
  and validation status in `scripts/wp1_extractions.py` and
  `scripts/build_wp1_claims.py`; records rebuilt --- **all 96 span locators and
  evidence hashes identical to `7ded08e`**, span integrity 96/96 against the
  corpus; pilot document re-rendered; two tests added; report fields 3, 4, 7,
  9, 13, 14 and `PROJECT_STATE.md` refreshed. Merge to `main` is Kaiyuan's.
- **Affected files:** `docs/M4_WP1_REVIEW_M5_WP1_GUIDANCE_RULING.md` (tracked
  as placed), `scripts/wp1_extractions.py`, `scripts/build_wp1_claims.py`,
  `scripts/render_wp1_pilot.py`, `tests/test_wp1_claims.py`,
  `artifacts/literature/wp1_claims/*.json`,
  `artifacts/literature/wp1_claims_summary.json`,
  `docs/LITERATURE_WP1_PILOT.md`, `reports/milestones/M4_WP1_REPORT.md`,
  `docs/PROJECT_STATE.md`, `docs/DECISION_LOG.md`.

## D-018 --- M5-WP1 reviewed: PASS WITH ACTIONS, machinery validation only; concept map, P-STATE-1 v2, WP1b and WP2 retrieval authorized

- **Date:** 2026-10-08
- **Status:** **decided.**
- **Owner:** **GUIDANCE**; **approved by Kaiyuan Liao**, who placed
  `docs/M5_WP1_REVIEW_FOLLOWON_GUIDANCE_RULING.md` in the repository. Reviewed
  head: **`c1010f0`**; merged into `main` at `55decb3`, scan fix `656044c`.
- **What the ruling decides.**
  1. **M5-WP1: PASS WITH ACTIONS --- machinery validation only.** Its frozen
     inputs and matrix stay unchanged and reproducible at their original
     hashes; the result remains valid for the prototype version it used. It is
     not validated bridge evidence.
  2. **P-STATE-1 year windows: authorized as a versioned provenance
     correction.** Cite exact dictionary spans; inherit the same epistemic
     status as the underlying interpretation; change no ClimRR numeric value;
     log the amendment; hash and version the rebuilt prototype. **Do not
     rewrite the frozen M5-WP1 input.**
  3. **`concept_map.yaml` is authorized**, with family-versus-metric
     specificity preserved. The ruling's rule, verbatim: *"A claim concept may
     match a canonical concept only by exact membership in an approved
     surface-term set."* *"Broad vocabulary must **not** silently map to a
     narrower metric."* Distinguish **concept family** (e.g. `heat_index`,
     `fire_weather_index`) from **specific metric / measure** (e.g.
     `days_above_105F`, a seasonal FWI statistic, percent change).
     `"heat index"` → a threshold-specific metric: **not by that phrase alone.**
  4. **Who may approve a mapping**, verbatim: *"COORDINATOR may approve
     mechanically source-backed lexical aliases without another GUIDANCE round
     only when the alias does not broaden, narrow, or reinterpret scientific
     meaning. Scientific synonymy, hierarchy, threshold interpretation, or
     family→metric narrowing must return to GUIDANCE or the mentor."* No UHI →
     heat index, wildfire smoke → FWI, or drought → FWI mapping on scientific
     relatedness.
  5. **`candidate_bridge_eligible`**, verbatim: a pair may advance for bridge
     review when *"concept = `compatible`; geography = `compatible`; no
     dimension is `incompatible`; time may be `compatible` or `not_evaluable`;
     scenario may be `compatible` or `not_evaluable`; direction may be
     `compatible` or `not_evaluable`."* Candidate eligibility is **candidate
     bridge**, not validated supporting bridge; it is defined separately from
     the final M5 relation.
  6. **Unknown scenario is tolerated for candidacy, never for unqualified
     support**, verbatim: *"a scenario-specific ClimRR prototype cannot receive
     an unqualified `supporting` relation from a claim whose scenario is
     unknown. Unknown scenario/time must remain visible in the final M5
     relation."* Missing scenario is never scenario compatibility; "nothing
     contradicts it" is never `supporting`.
  7. **M4-WP1b authorized: a blind second reading of all ten WP1 papers.** The
     second reader receives the ten frozen items, the extraction
     rubric/schema and the evidence-location rules, and **not** the
     prototypes, first-reader claims or scope labels, M5 results, or expected
     outcomes. Its independent result is frozen before comparison and
     adjudication; both readings and the adjudication are kept; disagreements
     are preserved, not overwritten.
  8. **M4-WP2 retrieval conditionally authorized**: approved concept terms +
     approved prototype place terms → **boundary-aware** lexical scan
     (unrestricted substring matching **rejected**) over all decoded JSON
     string values → qualify iff ≥1 concept hit and ≥1 place hit →
     **deduplicate exact-byte duplicates before the cap** → stable LIT-id order
     → first 12 → **freeze before reading**. **Approved place terms only**: no
     silent `California→CA`, `Oklahoma→OK` or similar. Every hit records item
     id, JSON path, matched term, term class and exact span. No manual
     replacement. Labelled **relevance-guided candidate-generation sample, not
     representative**. A retrieval hit is not a semantic bridge. **Semantic
     reading of WP2 candidates waits until WP1b closes** without materially
     invalidating the premise for relevance-guided sampling.
  9. **QA generation is still not authorized.**
- **Mentor question recorded** (verbatim from the ruling, now first for the
  next one-on-one in `MENTOR_BRIEF.md`): *"Does the intended bridge require
  literature to match the exact ClimRR metric/scenario, or is support at the
  broader hazard/concept level sufficient when unmatched dimensions are
  explicitly disclosed?"*
- **COORDINATOR approvals under item 4, recorded here:** the seed entries of
  `data/metadata/concept_map.yaml` with status `approved_lexical` ---
  `fire_weather_index` (family; "fire weather index", "FWI") and `heat_index`
  (family; "heat index"), each term quoted from a dictionary line. The two
  metric entries (`fwi_seasonal_value`, `heatindex_days_above_105F`) are
  `proposed` with **no** surface terms: no dictionary phrase names either
  statistic, and narrowing to them needs GUIDANCE or the mentor.
- **Affected files:** `docs/M5_WP1_REVIEW_FOLLOWON_GUIDANCE_RULING.md` (tracked
  as placed), `docs/DECISION_LOG.md`, `reports/milestones/M5_WP1_REPORT.md`
  (fields 3, 14), `docs/MENTOR_BRIEF.md`, and on `work/m4-wp2-retrieval`:
  `artifacts/phenomena/prototypes/P-STATE-1.v2.json`,
  `data/metadata/concept_map.yaml`, `src/climrr/compat.py`,
  `src/climrr/bridge.py`, the WP2 retrieval artifacts.

## D-019 --- M4-WP1b and M4-WP2 retrieval reviewed: PASS WITH ACTIONS; evidence tiers; C-2 revised; reading of the four candidates authorized

- **Date:** 2026-10-08
- **Status:** **decided.**
- **Owner:** **GUIDANCE**; **approved by Kaiyuan Liao**, who placed
  `docs/M4_WP1B_WP2_CANDIDATE_READING_GUIDANCE_RULING.md` in the repository.
  Reviewed heads: M4-WP1b **`25a86e5`**, M4-WP2 retrieval **`7ddee2c`**; both
  merged into `main` at **`e7da7cc`**.
- **What the ruling decides.**
  1. **M4-WP1b: PASS WITH ACTIONS** --- an independent-reading validation
     package, with contested claims kept explicitly qualified.
  2. **Rule 3 span-limited trimming is approved**: keep only the part of a
     value that both readers support and that an explicit evidence span
     actually states; the surviving fragment stays `explicit` when the cited
     span states it.
  3. **J-1 is approved as a one-off schema-placement override**, with the
     literal rule result preserved. Not a general permission to rescue facts
     whenever adjudication yields `unknown`; a new override needs explicit
     justification.
  4. **`LIT-000381-C3.claim_type` stays `unresolved_tie`.** Any rule that
     depends on claim type treats it as `not_evaluable` until independently
     resolved.
  5. **`LIT-000571` stays scope-contested.** Its five claims remain
     `adjudicated_modified` / scope-contested and **may not serve as
     independently validated M5 evidence**; they may enter diagnostic
     compatibility analysis with that status carried.
  6. **Evidence tiers**: **A** `independently_confirmed` (strongest); **B**
     `adjudicated_modified` (usable for candidate/bridge analysis when the
     adopted value is source-supported, the disagreement preserved, and no
     unresolved issue directly determines the bridge); **C**
     single-reader / contested provisional (diagnostic or candidate use only;
     cannot independently establish an accepted bridge).
  7. **Third reader**: not required for the whole WP1 set; **required** if a
     final accepted bridge depends materially on a scope-contested claim, an
     unresolved tie affecting the bridge, or a single-reader-only semantic
     assertion.
  8. **C-2 revised**: from whole-field exact equality to **boundary-aware
     occurrence of an approved family surface term inside the claim's tagged
     concept field**, using the frozen retrieval matcher; record matched term,
     family id, concept-field span and concept-map provenance. **No new
     synonyms.** `"heat index trends"` → family-level; `"urban heat island"`
     and `"wildfire smoke exposure"` → `not_evaluable`. A family match is never
     metric support.
  9. **M4-WP2 retrieval: PASS, sample size 4**, not 12. The four frozen
     candidate ids and retrieval artifacts stay unchanged; no place-term
     expansion before reading; widening to all US states is a separately
     predeclared WP2b, not part of WP2.
  10. **Reading of the four candidates is authorized**, with the two-reader +
      adjudication structure (reader 1; a blind reader in a fresh session given
      only the four files, the rubric and the location convention; then
      adjudication by the approved WP1b rules), followed by compatibility
      against all three prototypes using **P-STATE-1 v2**, with v1 and the
      frozen M5-WP1 inputs unchanged.
  11. **QA generation is still not authorized.**
- **Open task recorded (cleanup, not a blocker):** repair the baseline-window
  citation chain of **P-CELL-1 / P-COUNTY-1** so that equivalent horizon claims
  cite the same authoritative metadata source as P-STATE-1 v2.
- **Mentor question kept** (verbatim): *"Is a family-level literature bridge
  with disclosed metric/scenario mismatch useful for the intended benchmark,
  or must literature support the exact ClimRR metric and scenario?"* Until it
  is answered, `supporting_qualified` stays analytically separate from
  unqualified `supporting`.
- **Affected files (on `work/m4-wp2-read`):** this log; the ruling, tracked as
  placed; `src/climrr/compat.py` (C-2 revised, tie rule), `src/climrr/wp1b.py`
  and `scripts/wp1b_adjudicate.py` (evidence tiers), the regenerated
  `artifacts/literature/wp1_claims_adjudicated/` (`evidence_tier` added,
  nothing else changed --- tested against `e7da7cc`),
  `docs/LITERATURE_WP1B_ADJUDICATION.md`, `docs/BRIDGE_ELIGIBILITY.md`,
  `reports/milestones/M4_WP1B_REPORT.md` and `M4_WP2_RETRIEVAL_REPORT.md`
  (field 14), `scripts/stage_knowledge.py`, `docs/PROJECT_STATE.md`.

---

## D-020 --- Mentor direction: define concepts from the table units first, then collect papers for them

- **Date:** 2026-10-09 (the one-on-one); recorded 2026-10-19 in M4-WP3.
- **Status:** **decided.**
- **Owner:** **the mentor**, relayed by Kaiyuan Liao.
- **Decision.** Define the literature concepts from the table units first, then
  collect papers for those concepts with the ANL paper-collection tool, rather
  than reading a corpus collected for another purpose. Keep the three units
  (P-CELL-1, P-COUNTY-1, P-STATE-1) for now.
- **Context (the EXECUTOR's, not the mentor's words; no rationale was
  relayed).** The direction followed the M5-WP2 result --- 0 eligible pairs of
  78 --- on LITCORPUS-00, a corpus collected by a hazard query whose scope
  covers one of the pilot concept terms exactly and three not at all.
- **Consequences.** A new, separately versioned concept-first corpus. The legacy
  corpus and every M4-WP0--WP2 artifact are kept unchanged, as method
  validation and negative-case evidence (D-021).
- **Affected files:** this log; `docs/MENTOR_BRIEF.md`.

## D-021 --- Concept-first collection ruling (GUIDANCE): PASS WITH ACTIONS

- **Date:** 2026-10-12
- **Status:** **decided.**
- **Owner:** **GUIDANCE**; placed by Kaiyuan Liao as
  `docs/M4_WP3_CONCEPT_FIRST_GUIDANCE_RULING.md`.
- **What the ruling decides.** The concept-first pivot is the primary path for
  positive-bridge discovery. A **new, separately versioned corpus**, not a
  continuation of LITCORPUS-00. Collection queries use **only tracked
  concept-map family vocabulary** --- no scientific synonyms without
  concept-map governance. **No US place term in collection**; geography
  filtering only after the concept corpus is frozen. Year / venue / authors stay
  **`unknown`**. M4-WP0-style provenance is required. Next package **M4-WP3**.
  **No paper is read before the provenance/yield packet is reviewed.** QA
  generation still not authorized.
- **Consequences.** The earlier corpus history is not rewritten; LITCORPUS-00
  stays the record of what was tried first.
- **Affected files:** this log; the ruling, tracked as placed.

## D-022 --- Source-yield ruling (GUIDANCE): PASS WITH ACTIONS; LITCORPUS-01 frozen as a pilot; R-FWI-1

- **Date:** 2026-10-12
- **Status:** **decided.**
- **Owner:** **GUIDANCE**; placed by Kaiyuan Liao as
  `docs/M4_WP3_SOURCE_YIELD_GUIDANCE_RULING.md`.
- **What the ruling decides.**
  1. The shard run is frozen as **`LITCORPUS-01-conceptfirst-v1`** --- a
     provenance/yield pilot, **not** the bridge corpus.
  2. A **larger and/or domain-appropriate source** is authorized, queried with
     the **identical frozen queries**; each source arm separately identified.
  3. The context-free runs are **"collection sensitivity diagnostics"**, never
     a corpus version.
  4. **Retrieval rule R-FWI-1:** bare `fwi` admits a document only with a
     same-document approved disambiguator --- `fire weather`, `fire-weather`,
     `fire weather index`, `fire-weather index`, `canadian forest fire weather
     index`, `canadian fwi` --- same-document, not same-sentence, with both hit
     locations recorded. Longer terms admit directly.
  5. **`FWI` stays in `concept_map.yaml`, unchanged.** R-FWI-1 is retrieval
     governance, not a change to the concept.
  6. LITCORPUS-01 provenance mechanics may proceed. **No reading.**
- **Implemented in M4-WP3** as `climrr.retrieval` (R-FWI-1 v1), documented in
  `docs/BRIDGE_ELIGIBILITY.md` §5. The 705k run applied it with the argument
  `fwi=fire weather|fire-weather`, which is equivalent to the six-term list for
  the frozen fire query (`docs/LITCORPUS02_PROVENANCE.md` §4).
- **Affected files:** this log; the ruling; `src/climrr/retrieval.py`,
  `tests/test_retrieval.py`, `docs/BRIDGE_ELIGIBILITY.md`.

## D-023 --- Source received: `full_705k_v2_filtered.zip`

- **Date:** 2026-10-19
- **Status:** **decided** (a record of receipt).
- **Owner:** **Kaiyuan Liao**.
- **What was received.** `full_705k_v2_filtered.zip`, supplied by **JL** through
  a Google Drive link following the 2026-10-13 mentor meeting. JL's email:
  *"the google drive link that I shared with you have 200K version of filtered
  climate dataset with name full_705k_v2_filtered. This contains actually
  186,346 json files."* **2,283,251,035 bytes**; SHA-256
  **`516baf87049eda6b117f230e23ec52a016301ce482fc4edcd3581a6897baaa94`**;
  **186,346** `.json` files, **7,651,208,072** bytes unpacked. Stored on
  Polaris/Eagle under the path held in the untracked `config/local_paths.yaml`
  at the new key `litcollect_root_polaris`. **Immutable from receipt.**
- **Unknown.** How JL filtered "705k → 186,346" (**Q22**). The provenance of the
  705k parent is JL's, **reported, not verified**.
- **Affected files:** this log; `docs/METADATA_QUESTIONS.md` (Q22);
  `config/local_paths.example.yaml`; `docs/LITCORPUS02_PROVENANCE.md`.

## D-024 --- LITCORPUS-02 frozen

- **Date:** 2026-10-19
- **Status:** **decided.**
- **Owner:** **CONTROL / Kaiyuan Liao**.
- **Decision.** **`LITCORPUS-02-conceptfirst-705k-v1`** is the union of the two
  admitted production arms --- `fire_weather_v1` (495 raw → **448** after
  R-FWI-1) and `extreme_heat_v1` (**861**), overlap 1 --- **1,308 items**,
  produced by the frozen v1 queries and R-FWI-1 over the D-023 source. Each
  item keeps its source basename as item id and receives a frozen `LIT2-NNNNNN`
  in code-point order of that id. LITCORPUS-00 and LITCORPUS-01 are
  **retained, not discarded**.
- **Consequences.** The corpus files stay on Eagle; manifests, ids, hashes and
  hit locations are tracked under `artifacts/literature/litcorpus02/` and
  pinned in `data/manifest.json` (`external_corpora`). The geography preflight
  (100 / 143 place candidates) is frozen and **unread**.
- **Affected files:** this log; `artifacts/literature/litcorpus0{1,2}/`,
  `data/manifest.json`, `docs/LITCORPUS01_SHARD_PILOT.md`,
  `docs/LITCORPUS02_PROVENANCE.md`, `reports/milestones/M4_WP3_REPORT.md`.

## D-025 --- M4-WP3 reviewed: PASS WITH ACTIONS; LITCORPUS-02 the working corpus; five terms governed; WP4 sample and Stage 2a--2c authorized

- **Date:** 2026-10-19
- **Status:** **decided.**
- **Owner:** **GUIDANCE**; placed by Kaiyuan Liao as
  `docs/M4_WP3_WORKING_CORPUS_STAGE2_GUIDANCE_RULING.md`. Reviewed head
  **`6b2b5a6`** (pushed, `origin/work/m4-wp3`).
- **What the ruling decides.**
  1. **M4-WP3: PASS WITH ACTIONS.**
  2. **`LITCORPUS-02-conceptfirst-705k-v1` is the working concept-first
     candidate corpus** --- for candidate generation, **not** a representative
     sample of the literature (448 / 861 / 1,308).
  3. **LITCORPUS-01 stays the provenance/yield pilot; its sectionization is
     closed as not required.**
  4. **Q22** (the upstream 705k → 186,346 filter) **stays open**; not a blocker
     for candidate use.
  5. **Five query terms governed** (`source_type: guidance`, `decision_id:
     D-022`, approval under D-025): `fire-weather index`, `canadian forest fire
     weather index`, `canadian fwi` (`fire_weather_index`) and `heat-index`
     (`heat_index`) are **`approved_lexical`** --- collection, retrieval and C-2;
     **`extended heat index`** is **`approved_family_term`** for heat-index
     collection and retrieval only --- not a synonym of heat index, not the
     threshold metric `heatindex_days_above_105F`.
  6. **R-FWI-1 accepted as implemented** (six disambiguators).
  7. **Matcher difference accepted as a disclosed limitation**: the yield change
     is **not** a formal source-effect estimate.
  8. **A 20-paper two-reader pilot (M4-WP4) is authorized** with the rank-based
     10 + 10 rule: ranks 10, 20, …, 100 (fire) and 14, 28, …, 140 (heat) after
     sorting by `LIT2` id and suppressing later exact-byte duplicates for
     sampling only; advance on a missing rank; fire before heat on overlap.
     Frozen before reading; reader 1 → blind reader → freeze → comparison →
     adjudication → evidence tiers → compatibility.
  9. **Stage 2a--2c authorized as diagnostics**: dictionary-described concepts
     only; model proposals are `candidate_surface_form` and inert; literature
     yield never selects units or assigns column meaning.
  10. **Global `.gitattributes` cleanup deferred** to a housekeeping package.
  11. **QA not authorized.**
- **Implementation (M4-WP3 closeout).** `data/metadata/concept_map.yaml` gains
  per-term `additional_surface_terms` (the dictionary-backed
  `accepted_surface_terms` are unchanged); `climrr.conceptmap.c2_terms` feeds C-2
  the dictionary terms plus the `approved_lexical` forms; an
  `approved_family_term` occurrence in a claim concept masks the family-term
  hits it contains, so "extended heat index" is never a C-2 match. Concept-map
  SHA-256 `6ec6b081…3664` → **`27f7a44d…d7b4`**. The frozen M4-WP2 terms and
  M5-WP2 inputs keep their recorded pre-D-025 hashes (tested against the blobs at
  `6b2b5a6`); the M5-WP2 matrix reproduces unchanged under the new C-2 (no
  adjudicated claim contains any of the five terms).
- **Affected files:** this log; the ruling; `data/metadata/concept_map.yaml`,
  `src/climrr/conceptmap.py`, `src/climrr/compat.py`, `tests/test_conceptmap.py`,
  `tests/test_retrieval.py`, `tests/test_wp2_retrieval.py`, `tests/test_m5wp2.py`,
  `tests/_frozen_state.py`; `docs/BRIDGE_ELIGIBILITY.md`,
  `docs/LITCORPUS01_SHARD_PILOT.md`, `docs/LITCORPUS02_PROVENANCE.md`,
  `reports/milestones/M4_WP3_REPORT.md`, `docs/PROJECT_STATE.md`,
  `docs/MENTOR_BRIEF.md`; `scripts/wp4_sample.py`,
  `artifacts/literature/wp4_sample.json`.

## D-026 --- Stage 2a inventory granularity: measure level

- **Date:** 2026-10-20
- **Status:** **decided.**
- **Owner:** **Kaiyuan Liao**, answering the EXECUTOR's escalation during Track
  B Stage 2a (the work package said "one entry per dictionary-described variable
  or metric" without fixing the unit). Recorded by the EXECUTOR; for COORDINATOR
  and GUIDANCE review with `reports/milestones/TRACKB_STAGE2_REPORT.md`.
- **Options put.** (a) **measure level** --- one concept per ClimRR output
  quantity the narrative (pp. 4--12) describes; (b) variable level --- one per
  item of the p. 4 variable list, linked to differently-titled narrative
  sections by an EXECUTOR inference; (c) field level --- one per field-table row
  (~270, scenario variants separate).
- **Decision: (a).** Two quantities the dictionary describes in one passage
  (maximum and minimum daily temperature; HDD and CDD) stay one concept. The heat
  index is split as the dictionary enumerates it, the four thresholds as four
  concepts (p. 12: "the 6 variables"). Methodology sections (Climate Scenarios,
  Downscaled Climate Models, Ensemble Means, Components of the FWI) are
  excluded; the variable lists on pp. 4 and 13 and the field-table rows are not
  separate concepts. Result: **14 concepts, 0 `listed_only`**.
- **What it does not decide.** Nothing about any CSV column; no status moves;
  index 117 stays unlabeled; no family assignment (`family_hint` null).
- **Second owner decision, same session --- scanner exemption.** The delivered
  `survey_driver.py` and `probe_alcf_inference.py` trip the secrets scan's
  credential-word rule 12 times (the env var name, a parameter, the Bearer
  header; no credential value). Editing them would break "do not modify" and
  the pinned SHA-256; CLAUDE.md requires a stop. Kaiyuan chose a **hash-pinned
  allowlist** in `scripts/verify_no_secrets_or_paths.py`: for exactly those two
  paths, and only while each file's SHA-256 equals the pinned value, the
  credential-word rule is not reported; path and key-prefix rules still apply;
  any change makes the exemption lapse. Tested in `tests/test_secrets_scan.py`.
- **Confirmed by the COORDINATOR (2026-10-20, Track B follow-up on `246fccd`):
  both decisions** --- measure-level granularity and the hash-pinned allowlist.
  In the same follow-up the COORDINATOR issued a revised `survey_driver.py`
  (SHA-256 `877fec477c5005f0642e31b558b3a01493d5466680546fc610bc3d05e8797155`,
  replacing `b3292e22…0d3a`): a parenthetical-stripped variant of the dictionary
  name; `%`, `°` and quotes no longer admitted; a concept with no searchable
  candidate or a failed scan gives a `status: "error"` row and the run continues.
  The allowlist is re-pinned to the new hash; the two litcollect scripts join the
  CLAUDE.md run-record exemption list.
- **Tools v2 → v3 for survey run 1 (Track B follow-up, 2026-10-20).** The
  Polaris run first aborted in `run_query.py`'s offsets stage, which is
  O(admitted documents × terms) in Python and took **more than 3 h** for the
  120,050-document context set; no outputs were kept. v3 adds an opt-in
  `--no-hits` flag to `run_query.py` (skip the offsets stage; header-only
  `hits.csv`; `summary.json` gains `hits_recorded`; counts and id sets
  unchanged) and makes `survey_driver.py` pass it. Nothing else changes.
  - `run_query.py`: `a93eeba766f2eb4d487a8a157d2a2d207b41af0482fefdb774886a66c2d57708`
    (v2, the file that produced LITCORPUS-02, recoverable at `38116a0`) →
    **`5f56ee49f0da675f49ef490b506c030b307c693032e8be9097e499cf1c64030d`**.
  - `survey_driver.py`: `877fec477c5005f0642e31b558b3a01493d5466680546fc610bc3d05e8797155`
    → **`e1fb664c98e4ff866bb348c8930bfc1b9243957441b8a19ea0893e0b711af4cd`**.
  The allowlist is re-pinned to the v3 driver; `--no-hits` is tested
  (`tests/test_litcollect_tools.py`, `tests/test_survey_driver.py`). Run 1 was
  executed from untracked copies in the litcollect `scripts/` folder whose
  SHA-256 equal the tracked v3 files; ingested as the diagnostic
  `TRACKB-SURVEY-RUN1` (`docs/CONCEPT_COVERAGE_SURVEY.md`).
- **Affected files:** this log; `scripts/verify_no_secrets_or_paths.py`,
  `tests/test_secrets_scan.py`; `src/climrr/dictconcepts.py`,
  `scripts/build_dictionary_inventory.py`, `data/metadata/dictionary_concepts.yaml`,
  `docs/DICTIONARY_CONCEPTS.md`, `data/manifest.json`, `tests/test_dictconcepts.py`.

## D-027 --- Track A (M4-WP4 / M5-WP4) and Track B (Stage 2 run 1) reviewed: PASS WITH ACTIONS; bounded zero accepted; geography role approved; unit-granularity diagnostic next; family-level run 2 and narrow orthographic normalization authorized

- **Date:** 2026-10-20
- **Status:** **decided.**
- **Owner:** **GUIDANCE**; placed by Kaiyuan Liao as
  `docs/M4_WP4_TRACKB_GUIDANCE_RULING.md` (byte-identical to the delivered
  `CLIMRR_TRACKA_TRACKB_GUIDANCE_RULING_2026-10-20.md`, SHA-256
  `ae4129d3a16c5b4d9b60422b5ef37022b21b441c8d60affc0bf793ffab246402`). Reviewed
  heads **`c0be540`** (`work/m4-wp4-adj`, Track A) and **`2331e19`**
  (`work/trackb-stage2`, Track B), both pushed; base `main` @ `38116a0`.
- **Gate:** **PASS WITH ACTIONS** for both tracks. M4-WP4 passes as the
  20-paper, two-reader semantic-reading/adjudication pilot; M5-WP4 passes as the
  bounded positive-case compatibility experiment (**0 candidate-bridge-eligible
  pairs among 354** deterministic claim--prototype comparisons); Stage 2a--2c run
  1 passes as a diagnostic. Both merges are authorized after this bookkeeping.
- **Bounded statement (A1), verbatim:** "No candidate-bridge-eligible pair was
  found under the current deterministic rules among the adjudicated claims of
  the twenty frozen LITCORPUS-02 place candidates." Do not generalize beyond the
  tested sample.
- **The ruling's decision table, verbatim:**

  | Question | Ruling |
  |---|---|
  | A1 M4-WP4 gate | **PASS WITH ACTIONS** |
  | A1 M5-WP4 gate | **PASS WITH ACTIONS — bounded zero accepted** |
  | Merge Track A | **Authorized after ruling bookkeeping** |
  | A2 geography role enters G-1 | **Approved** |
  | Conservative role on disagreement | **Approved** |
  | `cited_study_area` as study geography | **Approved, evidence tier retained** |
  | `m5wp4.py` layered over frozen `compat.py` | **Approved** |
  | A3 `standardized heat index` | **Prospectively mask from automatic C-2 matching** |
  | Rewrite frozen WP4 matrix | **No** |
  | A4 mixed-continent geography | **Prospectively `not_evaluable` unless wholly disjoint** |
  | A5 next route | **Unit-redesign diagnostic** |
  | Scenario-keyword retrieval as next primary route | **No** |
  | Immediately replace existing prototypes | **No** |
  | B1 Stage 2 run 1 | **PASS as diagnostic** |
  | Merge Track B | **Authorized after ruling bookkeeping** |
  | B2 family-level run 2 | **Authorized** |
  | Model family assignment | **`candidate_family` only** |
  | B3 threshold measures inherently unsearchable | **No** |
  | Add family-level coverage for threshold concepts | **Yes** |
  | B4 deterministic `°`, `>`, `<`, `%` normalization | **Authorized narrowly** |
  | Semantic synonym/paraphrase normalization | **Not authorized** |
  | B5 choose final families now | **Wait for mentor** |
  | Candidate families to discuss | **temperature, precipitation, wind speed, dry-spell/CDD, degree days, FWI, heat index** |
  | QA | **Still not authorized** |

  *One word differs from the ruling:* in the row "Scenario-keyword retrieval as
  next primary route" the ruling's second word is the secrets scan's credential
  word, used in its ordinary sense; it is replaced here by `keyword`, and the
  exact row is in the ruling file (exempt, below). Every other row is verbatim.
- **What the rows mean, as ruled.**
  1. **Geography role (G-R) gates G-1.** A place string alone is insufficient;
     affiliation, citation/person, contextual or data-source geography never
     becomes geographic compatibility.
  2. **Conservative role on disagreement:** the more conservative geography role,
     unless both readers independently support study geography.
  3. **`cited_study_area` is study geography, evidence tier retained:** it may
     satisfy the role gate, but the claim's evidence tier still constrains
     whether it can establish an accepted bridge.
  4. **`m5wp4.py` layered beside frozen `compat.py`:** old freezes preserved;
     prior compatibility code never mutated retroactively.
  5. **Prospective C-2 mask** for `standardized heat index` (with `extended heat
     index` already masked). The ruling's rule: "**A recognized compound concept
     containing an approved family term must mask that inner phrase when the
     compound's equivalence has not been explicitly approved.**" The frozen
     M5-WP4 matrix is not rewritten.
  6. **Prospective G-2 revision:** `incompatible` only when the entire explicit
     geography is wholly disjoint from the prototype; a mixture of disjoint and
     potentially relevant regions → `not_evaluable`; a broad region containing
     the prototype but not resolving to the required granularity →
     `not_evaluable`; exact supported geography → G-1/G-R. Documented now;
     implemented in a later package; WP4 not rerun for it.
  7. **Next route: a constrained unit-granularity redesign diagnostic** (Track
     A-next); retrieval that requires an RCP/SSP scenario term is not the
     primary next experiment;
     P-CELL-1, P-COUNTY-1 and P-STATE-1 v2 stay as controls.
  8. **Stage 2 run 1: PASS as diagnostic.** **Family-level run 2 authorized**;
     every model family assignment stored only as `status: candidate_family`.
  9. **Threshold measures are not "inherently unsearchable".** The supported
     sentence (B3), verbatim: "**Under the current run-1 candidate terms and
     matcher representation, the threshold-specific heat-index measures have
     effectively no direct lexical footprint in this source.**" Measure-level
     coverage is kept; family coverage is added alongside and never attributed to
     a threshold measure.
  10. **Narrow orthographic normalization authorized (B4):** `>` → above, `<` →
      below, `°F` / `° F` → degrees F, `°C` / `° C` → degrees C, `%` → percent.
      Original model term retained; normalized form stored separately; transform
      rule ids recorded; table frozen before run 2; **no semantic normalization**
      (no paraphrase, stemming, abbreviation expansion, synonym inference).
  11. **Seven discussion families carried to the mentor** --- temperature,
      precipitation, wind speed, consecutive dry days / dry spell, degree days,
      Fire Weather Index, heat index --- as **discussion candidates only**: not
      approved, and **not ranked by coverage**. Heat-index thresholds remain
      measures within the heat-index family.
  12. **QA not authorized.**
- **Owner-confirmed fact (Kaiyuan Liao, 2026-10-20) --- blind-session
  isolation for M4-WP4.** The blind reading (M4-WP4r2, `c452d7d`) ran in a
  **fresh session on `main` @ `38116a0`**, given **only the blind prompt text**,
  and **the prompt forbade opening any other file**. Recorded as an owner
  confirmation of what the session was given; the artifacts alone show only that
  the blind tree held no reader-1 output (`M4_WP4_REPORT.md`, criterion 16).
- **Owner decision (Kaiyuan Liao, 2026-10-20) --- scanner exemption for the
  ruling.** The tracked ruling uses the scan's credential word five times
  (no credential is involved) and must stay byte-identical to the delivered file.
  Kaiyuan chose to add it to the D-026 hash-pinned `WORD_EXEMPTIONS` in
  `scripts/verify_no_secrets_or_paths.py` (SHA-256 `ae4129d3…6402`): only the
  credential-word rule is suppressed, only while the hash matches; the path and
  key-prefix rules still apply. This log is **not** exempt (the one table row is
  reworded instead). Tested in `tests/test_secrets_scan.py`.
- **Provenance gap closed as `unknown` (ruling action 22):** the Polaris Python
  patch version for survey run 1 was not recorded and was not supplied; it is
  recorded as `unknown` (`docs/CONCEPT_COVERAGE_SURVEY.md`, the
  `TRACKB-SURVEY-RUN1` entry in `data/manifest.json`).
- **Implementation (this bookkeeping, two branches).** Track B
  (`work/trackb-stage2`): this entry; the ruling; `KNOWLEDGE_FILES`;
  `data/metadata/litcollect/normalization_table_v1.yaml` (N-1 … N-7, frozen,
  pinned in `data/manifest.json`) with `src/climrr/termnorm.py` and
  `tests/test_normalization_table.py` --- **the driver is unchanged**;
  `docs/CONCEPT_COVERAGE_SURVEY.md` (regenerated);
  `reports/milestones/TRACKB_STAGE2_REPORT.md` fields 14--15;
  `docs/MENTOR_BRIEF.md`. Track A (`work/m4-wp4-adj`): `M4_WP4_REPORT.md` and
  `M5_WP4_REPORT.md` fields 14--15; `docs/BRIDGE_ELIGIBILITY.md` (G-R, `cited_study_area`,
  prospective C-2 mask list and G-2 semantics); `docs/M5_WP4_COMPATIBILITY.md`
  (bounded statement). Next diagnostics (ruling actions 12, 13, 16) **not started**.
- **What it does not decide.** No M1 status changes; index 117 stays
  unlabeled; the frozen M5-WP4 matrix and `compat.py` are unchanged; no
  candidate family is approved; Q22 stays open; no QA.

## D-028 --- Track B Stage 2 run 2 reviewed: PASS WITH ACTIONS (diagnostic only); three-level coverage reporting standing; Track A-next at the governed concept-map family level; Track B paused

- **Date:** 2026-10-21
- **Status:** **decided.**
- **Owner:** **GUIDANCE**; placed by Kaiyuan Liao as
  `docs/TRACKB_STAGE2_RUN2_GUIDANCE_RULING.md` (byte-identical to the delivered
  `CLIMRR_TRACKB_STAGE2_RUN2_GUIDANCE_RULING_2026-10-21.md`, SHA-256
  `9a6a3dc452ee273244eb2ce85d90a83549d5c7efe2ee5c1e1fad0d31fb7b58b0`). Reviewed
  head **`ea2f2ea`** (`work/trackb-run2`); base `main` @ `d7032de`.
- **Gate:** **PASS WITH ACTIONS.** Run 2 is accepted as **"TRACKB-SURVEY-RUN2 —
  family-level diagnostic coverage survey"**; it must never be described as
  ontology generation. **Merge of `work/trackb-run2` is authorized** after this
  bookkeeping; Kaiyuan performs it.
- **The ruling's decision table, verbatim:**

  | Question | Ruling |
  |---|---|
  | R1 Stage 2 run 2 | **PASS WITH ACTIONS — diagnostic accepted** |
  | Merge `work/trackb-run2` | **Authorized after ruling bookkeeping** |
  | R2 three-level coverage reporting | **Approved as standing reporting structure** |
  | Level 1 | **Dictionary-measure diagnostic coverage** |
  | Level 2 | **Governed concept-map family coverage** |
  | Level 3 | **Model-proposed candidate-family diagnostic coverage** |
  | Rank concepts using model-family counts | **No** |
  | Use model-family counts for unit selection | **No** |
  | R3 redesigned units at threshold level | **No, not as primary redesign** |
  | R3 redesigned units at model-family level | **No** |
  | R3 redesigned units at concept-map family level | **Yes** |
  | Immediate redesign families | **`fire_weather_index`, `heat_index`** |
  | Automatically govern the other five discussion families | **No** |
  | R4 additional Track B run before mentor meeting | **No — pause** |
  | Concept-map changes now | **No** |
  | QA | **Still not authorized** |

- **What the rows mean, as ruled.**
  1. **Three-level coverage reporting is the standing presentation:** Level 1
     dictionary-measure diagnostic coverage; Level 2 governed concept-map family
     coverage (only terms accepted through concept-map governance); Level 3
     model-proposed candidate-family diagnostic coverage (never family
     prevalence, approved family coverage, benchmark relevance, or evidence for
     unit selection). The levels are **never ranked or combined**, and Level-2 or
     Level-3 coverage is **never attributed to a Level-1 threshold measure**. A
     Level-1 zero means no direct lexical match under the current measure
     representation and search rules, not that no relevant literature exists.
  2. **Track A-next redesign semantic level = governed concept-map family.**
     Immediate candidates `fire_weather_index` and `heat_index`; the specific
     metric and scenario are kept as provenance (`metric_status:
     provenance_specific_measure`, `scenario_role: provenance`); geography a
     `deterministic_supported_aggregate`. Current exact prototypes remain
     controls. Recorded in `docs/BRIDGE_ELIGIBILITY.md` §9.
  3. **Not approved unit families:** `fire_risk`, `fire_danger`, `hydrology`,
     temperature-for-degree-days, `extreme_heat_days`, `heat_wave_days`. **No
     concept-map change**; all 14 run-2 assignments stay `candidate_family`. The
     five ungoverned discussion families (temperature, precipitation, wind speed,
     dry spell, degree days) get **no units until a separate governance
     decision**.
  4. **Normalization machinery accepted.** N-1 … N-7 firing zero times is
     acceptable: predeclared, frozen, tested, inert when unnecessary.
  5. **Track B paused** after the merge until mentor feedback (2026-10-22); **no
     run 3** and no further family-vocabulary survey. Reopens only via a
     **governance package** (mentor approves a new family for redesign; GUIDANCE
     needs vocabulary evidence to govern an ungoverned family; or a redesigned
     unit requires a new concept-map family).
  6. **QA not authorized.**
- **Run-2 execution provenance (ruling actions 13--14).** Login node and conda
  environment appear in no run-2 output; recorded as **`owner_confirmed`**
  (Kaiyuan Liao), not run-derived: `polaris-login-01`, `module conda/2026-10-01`
  + conda env `globus_env`. **Python patch version: `unknown`** --- not recorded,
  not supplied, and run 1's is not copied. `RUN_FACTS` in
  `src/climrr/coveragesurvey_run2.py` and the `TRACKB-SURVEY-RUN2` entry in
  `data/manifest.json` amended; no hash changed.
- **Mentor key question (2026-10-22), verbatim from the ruling:** "Should a
  benchmark unit represent the exact ClimRR metric, or is a governed
  family-level quantity such as heat index / Fire Weather Index an acceptable
  table-side semantic object when the exact measure and scenario remain
  preserved as provenance?" --- question 1 in `docs/MENTOR_BRIEF.md`.
- **Implementation (this bookkeeping, `work/trackb-run2`):** this entry; the
  ruling and `KNOWLEDGE_FILES`; `src/climrr/coveragesurvey_run2.py` and
  `docs/CONCEPT_COVERAGE_SURVEY.md` (regenerated: the three levels named as
  ruled, the standing rule, the Level-1-zero sentence, owner-confirmed host and
  environment); `data/manifest.json` (amendment);
  `reports/milestones/TRACKB_STAGE2_REPORT.md` fields 14--15;
  `docs/BRIDGE_ELIGIBILITY.md` §9; `docs/MENTOR_BRIEF.md`;
  `docs/PROJECT_STATE.md`; `tests/test_survey_run2.py`. Run 1 and run 2
  manifests, driver v4, prompt F and normalization-table hashes unchanged.
- **What it does not decide.** No M1 status changes; index 117 stays
  unlabeled; no candidate family is approved; no unit schema or code is defined;
  Q22 stays open; no QA.

## D-029 --- Mentor direction 2026-10-22: soft-constrained QA

- **Date:** 2026-10-22 (mentor one-on-one); recorded 2026-10-27.
- **Status:** **decided.**
- **Owner:** **the mentor**, relayed by Kaiyuan Liao. Owner-relayed facts,
  recorded in Kaiyuan's words in `docs/MENTOR_BRIEF.md` (meeting log,
  2026-10-22). Mentor-directed: it takes precedence over earlier GUIDANCE "do
  not do yet" items it touches; GUIDANCE is informed and asked for guardrails,
  not approval.
- **Mentor's direction, verbatim as relayed:** "right now we hardly find solid
  links; soften the rules or involve semantic understanding like an LLM agent to
  get soft-constrained QAs; as long as the original resources from both the
  table side and the paper side are recorded, someone can manually check the
  quality of the QA with that recorded information."
- **Decision.** Semantic matching by an LLM agent is permitted for linking
  table-side objects to paper passages and for drafting example QA pairs, under
  three conditions:
  - **(a) Exact provenance on every candidate.** Table side: unit or filled
    template, columns, rows/cells, scenario, period, computed value. Paper side:
    item id, file SHA-256, JSON path, `[start,end)` span, verbatim passage.
  - **(b) `llm_candidate` until checked and reviewed.** Every LLM output has
    status `llm_candidate` until it passes a deterministic consistency check
    (the span re-slices to the passage; concept and place terms are located;
    the place role is recorded) **and** a human review.
  - **(c) No LLM output enters governed state.** Nothing an LLM produces enters
    the concept map, column statuses, or compatibility rules.
- **Supersession (scoped).** For **the two new tracks only** (Track C, D-030;
  Track D, D-031), this supersedes the earlier rule that compatibility is
  decided by deterministic rules alone. The deterministic matrix machinery
  (C/G/T/S/D) is **retained as a recorded attribute of each candidate, not as
  the gate**. Elsewhere the deterministic rules stand unchanged.
- **Mentor answers recorded (2026-10-22 list):** Q1 "good" --- family-level
  table-side object accepted, exact metric and scenario as provenance; Q2
  "good" --- state / multi-state / climate-region accepted as table-side
  geography; Q3 "good" --- cross-location comparison accepted as a question
  type. **Q4 open** (not discussed).
- **Rationale.** The mentor's direction: the strict deterministic gate yields
  hardly any solid links (0 of 78, M5-WP2; 0 of 354, M5-WP4); quality is to be
  assured instead by recording both sources exactly so that a person can check
  each QA.
- **Alternatives considered.** Keep deterministic rules as the sole acceptance
  gate --- set aside by the mentor's direction for Tracks C and D.
- **Consequences.** A new candidate status `llm_candidate` and its check and
  review steps (`docs/BRIDGE_ELIGIBILITY.md` §10). Track A-next and Track B stay
  GUIDANCE-authorized but are deprioritized behind Tracks C and D. **This entry
  generates no QA, changes no column status, leaves index 117 unlabeled and
  leaves `concept_map.yaml` unchanged.** The answers name no column; no
  `resolutions.yaml` record.
- **Affected files:** `docs/DECISION_LOG.md`, `docs/MENTOR_BRIEF.md`,
  `docs/PROJECT_STATE.md`, `docs/BRIDGE_ELIGIBILITY.md` §10.

## D-030 --- Track C: LLM-assisted grouping over the LITCORPUS-02 place candidates

- **Date:** 2026-10-22 (mentor direction); recorded 2026-10-27.
- **Status:** **decided; design pending.**
- **Owner:** **mentor direction**, relayed by Kaiyuan Liao.
- **Decision.**
  - **Inputs:** the frozen 100 + 143 place-candidate papers (full text from the
    frozen index); the three units and their family-level descriptions; the QA
    types --- pattern → explanation; claim → region identification;
    cross-source validation; compound-risk reasoning; regional contrast;
    cross-location comparison (per mentor Q3, D-029).
  - **Output per paper:** groups (passage → unit → QA type → one example QA
    pair → rationale), each with status `llm_candidate`, carrying the D-029
    provenance and passing the D-029 deterministic check.
  - **Model:** ALCF inference endpoint (Metis `gpt-oss-120b` unless changed).
  - **Execution:** on Polaris; restartable; outputs inspectable mid-run.
- **Rationale.** One of the two directions the mentor asked the project to try
  (D-029).
- **Alternatives considered.** None recorded; mentor-directed.
- **Consequences.** Design, code and run are later work packages; nothing is
  built or run under this entry. Every output is governed by D-029.
- **Affected files:** `docs/DECISION_LOG.md`, `docs/PROJECT_STATE.md`,
  `docs/MENTOR_BRIEF.md`.

## D-031 --- Track D: table-grounded question templates

- **Date:** 2026-10-22 (mentor direction); recorded 2026-10-27.
- **Status:** **decided; design pending.**
- **Owner:** **mentor direction**, relayed by Kaiyuan Liao.
- **Decision.** Mimic the slot-template mechanism of the reference repository
  (D-032), grounded in the table. Slots:
  - `[CONCEPT]` --- dictionary concept families; multi-concept templates
    allowed;
  - `[LOCATION]` --- table-supported state / county labels;
  - `[PERIOD]` --- historical / mid-century / end-century windows as the
    dictionary defines them;
  - `[SCENARIO]` --- RCP4.5 / RCP8.5;
  - `[SEASON]`;
  - `[STATISTIC]`.

  A filled template is a question whose answer is **computed deterministically
  from the table**; its slots generate the literature query; retrieved passages
  are linked by the Track C agent (D-030) under D-029. Phenomenon units are not
  required as a separate object in this track; the frozen three remain as
  controls and provenance examples.
- **Standing constraint retained.** A slot may draw only on columns with status
  `verified_from_dictionary` (or a logged resolution).
- **Rationale.** The second of the two directions the mentor asked the project
  to try (D-029).
- **Alternatives considered.** None recorded; mentor-directed.
- **Consequences.** Design and code are later work packages; no template is
  written or filled under this entry.
- **Affected files:** `docs/DECISION_LOG.md`, `docs/PROJECT_STATE.md`,
  `docs/MENTOR_BRIEF.md`.

## D-032 --- External reference recorded: `LLM_Eval-main.zip`

- **Date:** supplied by the mentor 2026-10-22; hash computed 2026-10-27.
- **Status:** **decided.**
- **Owner:** Kaiyuan Liao (record); the mentor supplied the archive.
- **Decision.** Record `LLM_Eval-main.zip` (WildfireGPT case-study question
  templates and literature-review prompt pipeline; author per file header
  Yangxinyu Xie) as an external reference.
  - **Zip SHA-256:**
    `a88a9f0df284213769b8e65abd69c2c0e8c5f7dec0d46c0d2121338e7ad2938f`
    (computed by Kaiyuan on the Mac, 2026-10-27; two downloaded copies,
    identical hash).
  - **Contents** (for the record, from inspection of the archive, not copied
    into the repo): `templates.py`, `infrastructure.py`, `prompt.py`,
    `prompt.yml`, `search.py`, `index.py`, `embedding.py`, `utils.py`,
    `README.md`, `WildfireGPT Case Study Questions.md`, `pyproject.toml`.
  - **Taken from it:** the template/slot mechanism (`templates.py`,
    `infrastructure.py`); the question categories (fact-based / recommendation
    / hybrid; data analysis / literature review / both); the case-study
    question table.
  - **Not taken:** its random slot filling, its embedding retrieval, its
    news-style answer generation.
- **Rationale.** Track D (D-031) mimics its slot mechanism; the source must be
  pinned.
- **Alternatives considered.** None.
- **Consequences.** **Nothing from the zip is stored in the repository** except
  this record and the `docs/REFERENCES.md` entry.
- **Affected files:** `docs/DECISION_LOG.md`, `docs/REFERENCES.md`,
  `scripts/stage_knowledge.py` (`KNOWLEDGE_FILES`).

## D-033 --- Track C / Track D soft-QA guardrails: PASS WITH ACTIONS (guardrail update)

- **Date:** 2026-10-27 (GUIDANCE ruling); recorded 2026-10-27.
- **Status:** **decided.**
- **Owner:** **GUIDANCE**, placed by Kaiyuan Liao. Ruling tracked verbatim as
  [`docs/TRACKC_TRACKD_SOFT_QA_GUARDRAILS_RULING.md`](TRACKC_TRACKD_SOFT_QA_GUARDRAILS_RULING.md)
  (SHA-256 `1d1b3bb8…7d39`), on `KNOWLEDGE_FILES`. GUIDANCE was notified of the
  mentor direction (D-029--D-031) on 2026-10-27 and returned this ruling the
  same day.
- **Gate status:** **PASS WITH ACTIONS --- guardrail update only.** It refines
  D-029 for Tracks C (D-030) and D (D-031); it supersedes nothing outside them.
- **Validity chain (verbatim):** "candidate generation → deterministic
  provenance/consistency checks → human semantic review → accepted QA" --- not
  "deterministic compatibility → QA".
- **Decision table (verbatim from the ruling):**

  | Question | Ruling |
  |---|---|
  | One human reviewer enough by default? | **Yes, after deterministic pre-checks** |
  | Two reviewers for every QA? | **No** |
  | Mandatory second reviewer for ambiguous/high-risk cases? | **Yes** |
  | Human reviewer blind to QA itself? | **No** |
  | Human reviewer initially blind to agent confidence/rationale? | **Yes, preferred** |
  | Deterministic checks before human review? | **Required** |
  | Agent may see unit definitions? | **Yes** |
  | Agent may see computed table values during proposal? | **No** |
  | Reveal values after candidate structure freezes? | **Yes** |
  | Agent may generate final authoritative numeric answer? | **No; deterministic computation should** |
  | Unverified column allowed as query-only term? | **No** |
  | Multi-concept QA allowed? | **Yes, if every semantic slot is authorized** |
  | C/G/T/S/D still recorded? | **Yes** |
  | C/G/T/S/D remain acceptance gate? | **No** |
  | LLM output may modify concept map or column status? | **No** |

- **Review.** **One independent human reviewer** after the deterministic
  pre-checks is sufficient for ordinary candidates; the reviewer is not the
  generating agent or process. A **second reviewer** is mandatory for the
  ruling's ten listed high-risk cases (first reviewer `ambiguous`; soft/related
  concept relation; geography beyond explicit study area; multi-concept;
  cross-location comparison with differing granularity; material scenario or
  time mismatch; derived statistic; background/cited passage; reviewer-requested
  escalation). **Disagreement → `needs_adjudication`**, resolved by a third,
  adjudicating reviewer. Failure of any mandatory mechanical check →
  `rejected_pre_review`, never "send to a human and see". Evidence first; agent
  confidence and rationale last. Protocol: `docs/SOFTQA_REVIEW_PROTOCOL.md`.
- **Agent visibility.** **Definitions only** during proposal: unit definitions,
  family descriptions, permitted QA types, the paper, the provenance schema.
  **Never** computed table values, derived answers, target answer direction, or
  prior accepted/rejected answers for the same paper. Values are populated by
  deterministic code only after the candidate structure is frozen; the
  authoritative answer comes from deterministic computation.
- **Variable governance.** **No unverified column, even as a query term ---
  "query-only use is still semantic use."** Every semantic, retrieval, answer
  and comparison slot uses an authorized/verified field; a useful unresolved
  variable first goes through metadata/concept governance.
- **Audit.** C/G/T/S/D judgments are **retained on every candidate for audit,
  not as a gate**; unmatched dimensions recorded explicitly; no LLM output alters
  concept-map status, column status or compatibility rules.
- **Status lifecycle:** `llm_candidate → deterministic_pass → human_review →
  accepted`, with side exits `rejected_pre_review`, `needs_second_review`,
  `needs_adjudication`, `rejected_human`, `accepted_after_edit`. A candidate is
  benchmark-valid only at `accepted` or `accepted_after_edit` with the final
  edited QA frozen.
- **Implementation (this package, `work/meeting-2026-10-22`, pre-run):**
  `data/metadata/softqa/candidate_schema_v1.json` (JSON Schema) and
  `src/climrr/softqa.py` (loader, validator, Track C mapper);
  `docs/SOFTQA_REVIEW_PROTOCOL.md`, `data/metadata/softqa/review_form_v1.yaml`,
  `scripts/softqa_review_view.py`; Track C inputs `units_definitions_v1.json`,
  `qa_types_v1.json`, `trackc_candidates_v1.json`; the agent tracked as
  `scripts/litcollect/softqa_agent.py` (byte-identical, SHA-256 `159e2c5c…397c`;
  scanner word exemption; run-record exemption); all hash-pinned in
  `data/manifest.json`; `docs/BRIDGE_ELIGIBILITY.md` §10.
- **What it does not decide.** No model call is made and no QA generated under
  this entry; no column status, concept-map entry or compatibility rule changes;
  index 117 stays unlabeled. Track D design is pending.
- **Affected files:** `docs/DECISION_LOG.md`,
  `docs/TRACKC_TRACKD_SOFT_QA_GUARDRAILS_RULING.md`, `docs/PROJECT_STATE.md`,
  `docs/BRIDGE_ELIGIBILITY.md`, `docs/SOFTQA_REVIEW_PROTOCOL.md`,
  `scripts/stage_knowledge.py` (`KNOWLEDGE_FILES`), `data/manifest.json`,
  `CLAUDE.md` (run-record exemption list).
- **Addendum (COORDINATOR, 2026-10-27, before the Track C run; on `12145e0`).**
  Decisions on the items the pre-run report (field 9) put to the COORDINATOR:
  1. **Term location anywhere in the paper is accepted as a pre-check.** The
     agent's paper-wide, first-occurrence location of concept and place terms
     stands as the deterministic check; whether the occurrence is semantically
     adequate (e.g. `stephens` as a surname, bare `FWI` as another index) is the
     reviewer's judgment.
  2. **P-CELL-1 and P-COUNTY-1 candidates may be proposed and reviewed but cannot
     reach `accepted` (or `accepted_after_edit`) until the FWI column meanings
     are owner-confirmed.** Their `wildfire_summer_*` columns are
     `inferred_candidate` (IC-006, IC-008, IC-010); the question goes to the
     mentor as the first item in `docs/MENTOR_BRIEF.md`. P-STATE-1 (verified
     heat-index columns), F-FWI and F-HEAT are not affected by this rule.
  3. **The Polaris invocation in `src/climrr/softqa.py`'s docstring is fine**;
     the agent stays byte-identical.
  4. **P-STATE-1's definition names its metric**: "number of summer days with
     daily maximum heat index above 105 °F" --- the threshold is the metric's
     name, so it is allowed; still no computed value and no direction.
     `units_definitions_v1.json` re-pinned (`61e4c7fe…7c82` → `0cf496a1…282e`);
     the no-digits test allows that threshold string only.

  Affected files: `data/metadata/softqa/units_definitions_v1.json`,
  `data/manifest.json` (entry and amendment), `tests/test_softqa.py`,
  `docs/BRIDGE_ELIGIBILITY.md` §10, `docs/MENTOR_BRIEF.md`,
  `docs/PROJECT_STATE.md`, `reports/milestones/TRACKC_SOFTQA_REPORT.md`.

## D-034 --- Track D v1 design: owner decisions on state geography and heat-index metrics

- **Date:** 2026-10-28.
- **Status:** **decided (owner), with one conflict escalated to the COORDINATOR.**
- **Owner:** Kaiyuan Liao, asked by the EXECUTOR during the Track D v1 work
  package (D-031, D-033) before any template was filled.
- **Context.** The work package's Phase C says an answer is `not_computable` when
  a slot is only `inferred_candidate`. `State` (index 3) is `inferred_candidate`
  (IC-012), as is `NAME` (IC-011); only `Crossmodel` is verified. Read literally,
  the rule blocks every state-level answer, P-STATE-1 included, yet the package
  also asks for state-level enumeration and a P-STATE-1 reproduction. The
  `heat_index` family is realized by four verified threshold metrics
  (Day95 / 105 / 115 / 125; historical, mid-century RCP8.5 and end-century RCP8.5);
  the package names none.
- **Decision.**
  1. **State (and county) locations are computed and tagged provisional.** The
     location slot carries `inferred_candidate (IC-012)` (state) or `our_reading`
     (county, IC-011 + IC-012, A-G1 / A-G3); the answer carries
     `provisional: true` with the reason, as P-STATE-1 already does. The **concept**
     gate is unchanged: a concept column that is not `verified_from_dictionary` or
     `owner_confirmed` blocks the answer (`blocked_inferred_columns`) --- so every
     FWI question is blocked (IC-006..IC-010).
  2. **All four heat-index thresholds are enumerated.** Each is a verified column
     set; the threshold is named in the question text as the metric's name (D-033
     addendum, item 4) and is never a retrieval term. The metric-level concept-map
     entry `heatindex_days_above_105F` stays `proposed`.
- **Escalated.** Decision 1 departs from the literal Phase-C rule and from D-033's
  "no unverified column, even as a query term" as applied to a geography column
  (a state label is a query term under RT-1). Put to the COORDINATOR in
  `reports/milestones/TRACKD_TEMPLATES_REPORT.md` field 9.
- **Derivation rules recorded** (in `data/metadata/templates/slots_v1.yaml`):
  DR-TD-001 baseline value, DR-TD-002 future value, DR-TD-003 absolute change and
  DR-TD-005 direction reuse the prototype arithmetic (`src/climrr/phenomenon.py`);
  **new:** DR-TD-004 percent change of the aggregate (zero denominator →
  `not_computable`; never a mean of per-cell percent changes), DR-TD-006 signed
  comparison, DR-TD-007 extremum over states (ties listed).
- **Alternatives considered.** Block all state answers (literal rule) --- leaves
  48 cell/county answers only and makes P-STATE-1 reproducible in audit mode
  only; stop and escalate before building --- set aside by the owner.
- **Consequences.** 3,138 of 3,186 computed answers are provisional. No column
  status, concept-map entry or compatibility rule changes; no QA is accepted.
- **Affected files:** `data/metadata/templates/slots_v1.yaml`,
  `data/metadata/templates/templates_v1.yaml`, `src/climrr/templates.py`,
  `docs/TEMPLATE_QUESTIONS_V1.md`, `docs/PROJECT_STATE.md`,
  `reports/milestones/TRACKD_TEMPLATES_REPORT.md`.

## D-035 --- Benchmark use case: closed-book evaluation

- **Date:** 2026-10-29 (mentor meeting).
- **Status:** **decided.**
- **Owner:** **the mentor**, relayed by Kaiyuan Liao (owner-relayed, Kaiyuan's
  words; `docs/MENTOR_BRIEF.md`, meeting log 2026-10-29).
- **Mentor's use case, as relayed:** the benchmark question is given directly to
  an LLM; the model answers from what it already knows; it receives **no table
  and no papers**. Questions tied to "this paper" or "this table" are therefore
  meaningless; general patterns are to be extracted from both sources and built
  into open-ended QA.
- **Decision.** Closed-book evaluation: the model under test receives only the
  question. Questions must be answerable from general climate-science knowledge;
  they never name the table, a cell, a paper, or "according to …". The two
  sources supply the **answer key and its provenance**, not the question's
  subject.
- **Rationale.** The mentor's stated use case.
- **Alternatives considered.** Open-book (table and/or passage supplied with the
  question) --- not the mentor's use case.
- **Consequences.** Every question form that names a source or a cell is out of
  scope as question content (D-036, D-039). No QA is generated here.
- **Affected files:** `docs/DECISION_LOG.md`, `docs/MENTOR_BRIEF.md`,
  `docs/BENCHMARK_REDESIGN_2026-10-29.md`, `docs/PROJECT_STATE.md`.

## D-036 --- Pivot to pattern-level open-ended QA

- **Date:** 2026-10-29.
- **Status:** **decided.**
- **Owner:** **mentor direction**, relayed by Kaiyuan Liao.
- **Context.** The four soft-QA examples shown 2026-10-28 were judged by the
  mentor "not the type of question we want to build": all too specific to
  concrete numbers and details of the table and the papers.
- **Decision.**
  - Items are built from **general patterns**.
  - **Table side:** patterns derived deterministically at state / multi-state /
    climate-region level (direction, magnitude class, seasonal and regional
    contrasts, ranking, scenario and horizon), with column / row / rule
    provenance.
  - **Literature side:** statements (mechanisms, drivers, consensus, caveats)
    extracted semantically and **aggregated across papers** --- a statement
    supported by one paper is a citation, not a pattern --- with paper id +
    verbatim span provenance.
  - **Division of labour:** semantic understanding (LLM agents) does extraction
    and synthesis; deterministic code guarantees that every table-side fact in
    an answer key is exactly what the table shows; human review (Kaiyuan, then
    the mentor) decides acceptance.
  - **Claim-level compatibility (C/G/T/S/D) is retired as a gate** and kept only
    as audit metadata where a literature statement is tied to a specific table
    pattern (`docs/BRIDGE_ELIGIBILITY.md` §11).
  - The four 2026-10-28 examples are recorded as
    `rejected_by_mentor: too specific`. *Their candidate ids were not supplied
    with the work package; they are recorded as a set until named.*
  - **Ids attached (pilot P1, 2026-10-29, COORDINATOR):** `C-247866001-01`;
    `C-199098498-02` (with -01 / -03); `C-226260658-01`; `C-53050065-03`. As
    given. **Not all are in `softqa_run1`:** run 1 holds `C-247866001-01`,
    `C-199098498-01`, `C-199098498-02`, `C-226260658-01` and `C-53050065-01`
    only --- paper 199098498 has two candidates and paper 53050065 one, so
    `C-199098498-03` and `C-53050065-03` do not exist there. Flagged to the
    COORDINATOR; no id was substituted.
- **Rationale.** Follows from D-035: a closed-book model cannot answer
  cell-specific or paper-specific questions.
- **Alternatives considered.** Continue cell/claim-level soft QA (Tracks C, D as
  run) --- rejected by the mentor.
- **Consequences.** Design in `docs/BENCHMARK_REDESIGN_2026-10-29.md`. No column
  status, concept-map entry or governed family changes. No QA generated.
- **Affected files:** `docs/DECISION_LOG.md`, `docs/MENTOR_BRIEF.md`,
  `docs/BENCHMARK_REDESIGN_2026-10-29.md`, `docs/BRIDGE_ELIGIBILITY.md` §11,
  `docs/PROJECT_STATE.md`.

## D-037 --- Item schema adopts the ENSURE use-case fields

- **Date:** 2026-10-29.
- **Status:** **decided.**
- **Owner:** Kaiyuan Liao and the COORDINATOR, on the mentor-supplied sheet
  (D-040).
- **Decision.** Each benchmark item carries:
  `use_case` (the hazard-projection ladder, D-038); `prompt` (open-ended, no
  source named); `reasoning_modalities` (`Hazard` / `Text` / `Hazard + Text`);
  `key_relationships`; `evidence_needed`; `capability_tested`;
  `desired_output_characteristics`; `reference_answer` (the sheet's
  "illustrative output": table pattern + literature mechanism in plain
  language); `rubric` (required elements with weights: direction, magnitude
  class, region, mechanism, scenario/horizon handling, no-overclaim);
  `guardrails` (item-specific, e.g. "RCP8.5 is one high-emissions scenario";
  "modeled baseline, not observation"; "FWI is fire weather danger, not fire
  occurrence"); `provenance` (table: columns, row-selection rule, derivation
  rule id, computed values; literature: paper ids, SHA-256, spans, aggregation
  count); `review` (the D-033 lifecycle reused:
  `llm_candidate → deterministic_pass → human_review → accepted`, with
  `rejected_*` exits).
- **Owner defaults stated 2026-10-29 (Kaiyuan):** answers are free text graded
  against a reference, not multiple choice; scenario names may appear if the
  relationship is kept correct ("RCP8.5 is one case of a high-emissions
  scenario"); no QA quota --- generate, sample representatives for human review,
  design filters from feedback.
- **Not mapped.** The sheet's column *What ENSURE Is Doing* has no D-037 field;
  flagged in the design document §6, not added.
- **Rationale.** Aligns the benchmark item with the mentor's ENSURE use-case
  format.
- **Alternatives considered.** Keep `candidate_schema_v1.json` as the item
  record --- it is a claim-level soft-link record, not a closed-book item.
- **Consequences.** A machine schema for D-037 is a later package; none is
  written here. Worked illustrative item in the design document §2.1.
- **Affected files:** `docs/DECISION_LOG.md`,
  `docs/BENCHMARK_REDESIGN_2026-10-29.md`.

## D-038 --- Hazard-projection use-case ladder v1

- **Date:** 2026-10-29.
- **Status:** **proposed** (COORDINATOR proposal, for mentor confirmation).
- **Owner:** the COORDINATOR; confirmation by the mentor.
- **Proposal.**
  1. Hazard pattern identification (Hazard);
  2. Hazard mechanism (Text);
  3. Pattern + mechanism (Hazard + Text);
  4. Regional comparison (Hazard, + Text);
  5. Projection--literature consistency (Hazard + Text);
  6. Compound hazards: fire weather and extreme heat (Hazard + Text);
  7. Scenario and uncertainty (Text; Hazard only where the table has the
     scenario --- for our families only RCP8.5 exists);
  8. Exposure implications (Text; guardrail: hazard ≠ exposure ≠ risk).
- **Rationale.** Mirrors the ENSURE sheet's capability ladder (D-040) for the
  hazard-projection modalities this project has; infrastructure and graph
  modalities are out of scope.
- **Alternatives considered.** Adopt the ten ENSURE use cases as-is --- eight of
  ten need infrastructure or graph data the project does not have.
- **Consequences.** Rung assignment is a field (`use_case`, D-037); nothing is
  generated under this entry.
- **Affected files:** `docs/DECISION_LOG.md`,
  `docs/BENCHMARK_REDESIGN_2026-10-29.md`, `docs/MENTOR_BRIEF.md`.

## D-039 --- Re-purposing of tracks

- **Date:** 2026-10-29.
- **Status:** **decided.**
- **Owner:** Kaiyuan Liao and the COORDINATOR, following D-035/D-036.
- **Decision.**
  - **Track D** machinery (slots, templates, deterministic answers) becomes the
    **table-pattern extractor** at state / region level. Cell-level outputs are
    retained only as provenance, never as question content.
  - **Track C** machinery (agent + pre-check + schema) becomes the
    **literature-statement extractor**: prompt rewritten to extract general
    statements (mechanism / driver / consensus / caveat, with region and
    scenario if stated), each with a verbatim span; statements are then
    clustered across papers.
  - The frozen place-candidate set (243) and LITCORPUS-02 (1,308) remain the
    corpus; the three prototype units remain controls / provenance examples.
  - **Track A-next and Track B are closed as superseded**; their outputs remain
    evidence.
  - **GUIDANCE is notified** that the charter's "bridge" (BLUEPRINT §M5) is
    redefined at pattern level.
- **Rationale.** Re-uses the provenance-carrying machinery already built for the
  new pattern-level pipeline.
- **Alternatives considered.** Rebuild from scratch --- discards tested
  provenance machinery.
- **Consequences.** No code changes under this entry; the rewritten agent prompt
  and pattern extractor are later packages. `docs/BLUEPRINT.md` is not edited
  here; the bridge redefinition is put to GUIDANCE (design document §6).
- **Affected files:** `docs/DECISION_LOG.md`, `docs/PROJECT_STATE.md`,
  `docs/BENCHMARK_REDESIGN_2026-10-29.md`.

## D-040 --- External reference recorded: `ENSURE_Prompt Use Cases_v3.xlsx`

- **Date:** supplied by the mentor 2026-10-29; hash computed 2026-10-29.
- **Status:** **decided.**
- **Owner:** Kaiyuan Liao (record); the mentor supplied the file.
- **Decision.** Record the spreadsheet as an external reference.
  - **File name as received:** `ENSURE_Prompt Use Cases_v3.xlsx` (with a space;
    the work package wrote `ENSURE_Prompt_Use_Cases_v3.xlsx`).
  - **SHA-256:**
    `d3471bfc19294c1872b50add2d1f9e3b1c92d3e985a4b2af0c889ee6f754dee2`
    (computed by the EXECUTOR on the Mac, 2026-10-29; 15,420 bytes).
  - **Contents:** one sheet, ten use cases (Infrastructure Identification …
    Resilience Decision Support); use-case names and column headers in
    `docs/REFERENCES.md`.
  - **Taken from it:** the item fields, per D-037; the idea of a capability
    ladder (D-038).
  - **Out of scope:** the infrastructure and graph modalities.
- **Rationale.** The item schema derives from it; the source must be pinned.
- **Alternatives considered.** None.
- **Consequences.** **Nothing from the file is stored in the repository** except
  this record and the `docs/REFERENCES.md` entry.
- **Affected files:** `docs/DECISION_LOG.md`, `docs/REFERENCES.md`.

## D-041 --- Benchmark objective re-anchored: GUIDANCE PASS WITH ACTIONS; pilot authorized

- **Date:** 2026-10-29.
- **Status:** **decided** (GUIDANCE ruling).
- **Owner:** **GUIDANCE**; ruling tracked verbatim as
  [`BENCHMARK_REANCHOR_GUIDANCE_RULING.md`](BENCHMARK_REANCHOR_GUIDANCE_RULING.md)
  (SHA-256 `b72f045376c3859d5858d51b15a04bdc892bd61dc7dd0be940e7b4f46030dc8d`).
- **Gate status:** **PASS WITH ACTIONS --- benchmark objective re-anchored.** The
  mentor direction of 2026-10-22 / 2026-10-29 **supersedes the previous soft-QA
  objective** (D-029; ruling action 1). The validity question is: *can a question
  be answered from general climate-science knowledge, without exposing the table
  or literature, while its reference answer remains fully grounded in
  deterministic table patterns and auditable literature evidence?*
- **The ruling's decision table, verbatim:**

| Question | Ruling |
|---|---|
| Proposed benchmark-valid gate sufficient? | **Yes, with source-independent answerability and evidence-strength additions** |
| Prompt may name the data/papers? | **No** |
| Exact hidden values required for answer? | **Generally no** |
| Table facts deterministic? | **Required** |
| Literature mechanisms provenance-backed? | **Required** |
| Human acceptance? | **Required** |
| Pilot review by Kaiyuan + mentor? | **Yes** |
| Single-source literature statement allowed? | **Yes, if explicitly marked and not framed as consensus** |
| Core mechanism from one ordinary paper? | **Prefer no** |
| One review/synthesis source sufficient for a core mechanism? | **Yes, if clearly a synthesis** |
| NCA climate regions acceptable? | **Yes** |
| State→region map tracked/cited/versioned? | **Required** |
| Ad hoc region membership allowed? | **No** |
| Additional schema guardrails? | **Yes — answerability, evidence strength, scope, grading tolerance, leakage, robustness** |
| Relative terciles allowed? | **Yes, as disclosed relative descriptors** |
| Treat “large” as absolute threshold? | **No** |
| Store underlying value/range alongside tercile? | **Required** |
| Use tercile as sole correctness target? | **No** |
| ~10-item pilot now? | **Authorized** |
| QA generation generally unrestricted? | **No — pilot only under this gate** |

- **The six validity conditions** (all required; ruling §1):
  - **A. Source-independent prompt** --- names no table, no paper, no hidden
    row/column identifier, no obscure exact value; reasonably answerable from
    general climate-science knowledge; `source_independent_answerability`
    `yes | borderline | no`, only `yes` valid.
  - **B. Deterministic table-side reference facts** --- approved columns,
    explicit aggregation rule, recorded rows/states/regions, period, scenario,
    season, statistic, computed value/range/rank, code/rule version; no LLM
    inference creates a table fact.
  - **C. Provenance-backed literature statements** --- paper ids, hashes, exact
    passages, extracted statement, evidence-strength designation.
  - **D. Explicit evidence strength** --- `multi_source_supported`,
    `review_supported`, `single_source_supported` (and caveat), never presented
    with equal epistemic strength.
  - **E. Reference-answer decomposition** --- `table_pattern`,
    `literature_interpretation`, integrated answer stored separately; a table
    pattern is not a mechanism.
  - **F. Human acceptance** --- Kaiyuan review, mentor review, final frozen
    prompt / reference / rubric; mentor acceptance required for every pilot item.
- **Standing rules.**
  - **Single-source statements:** core mechanism / consensus claims need ≥ 2
    independent sources or one explicit review/synthesis; single-source
    statements only when labeled `single_source_supported` and conservatively
    framed, never as consensus. Two papers citing the same study are not
    automatically independent.
  - **Regions:** one cited, version-pinned scheme --- NCA regions --- with a
    tracked deterministic state → region map (`region_scheme_id`,
    `region_scheme_name`, `region_scheme_version`, `source_citation`,
    `state_to_region_map`, `map_sha256`), fixed before inspecting outcomes;
    membership never hand-edited; other state sets are `multi_state_set`, never
    "climate regions".
  - **Terciles:** relative terciles are a disclosed relative descriptor among
    U.S. states under the same family / season / horizon / scenario --- never an
    absolute threshold, never the sole answer key; direction, value/range and
    relative class stored separately; not used for a small population, many
    ties, a degenerate distribution, weighting-sensitive grouping, or missing
    states that move the cut points.
  - C/G/T/S/D is kept as audit metadata only, never the validity gate.
- **Pilot:** a ~10-item pilot is **authorized** under this gate; QA generation is
  otherwise not unrestricted.
- **Field mapping (this package):** the ENSURE sheet column *What ENSURE Is Doing*
  (D-040) maps to item field **`system_task`** (resolves design §6 item 10).
- **Consequences (pilot P1, this package):** item schema v2
  (`data/metadata/benchmark/item_schema_v2.json`) and validator
  (`src/climrr/benchmark_items.py`); NCA5 map
  (`data/metadata/geography/nca_regions_v1.yaml`, pinned; **source verification
  pending Kaiyuan** --- the NCA5 site did not resolve from the EXECUTOR's
  machine); deterministic table-pattern extractor
  (`scripts/extract_table_patterns.py`, rules DR-PT-001..008); literature-statement
  agent (`scripts/litcollect/litstatement_agent.py`, not run). No item generated,
  no model call; no column status, concept-map entry or compatibility rule
  changed. Report `reports/milestones/PILOT_BENCHMARK_REPORT.md`.
- **Affected files:** `docs/DECISION_LOG.md`,
  `docs/BENCHMARK_REANCHOR_GUIDANCE_RULING.md`, `scripts/stage_knowledge.py`,
  `docs/BENCHMARK_REDESIGN_2026-10-29.md`, `docs/PROJECT_STATE.md`.

## D-042 --- Per-cell percent-change columns are not averaged in table patterns

- **Date:** 2026-10-29.
- **Status:** **decided** (owner); **for COORDINATOR / GUIDANCE confirmation.**
- **Owner:** Kaiyuan Liao, on the EXECUTOR's escalation during pilot P1.
- **Context.** The pilot P1 work package asked for state / NCA-region aggregates
  as a cell mean, including the verified FWI percent-change columns 180--202
  (Pmid / Pend, four seasons). The M1-WP3b GUIDANCE ruling (evidence check 3)
  says: "Do not average identifiers, categorical labels, percentages, or
  quantities for which a mean is not scientifically interpretable." Track D v1
  excluded these columns for the same reason.
- **Decision.** For the per-cell percent-change columns, **no central value** is
  computed at state or region level (DR-PT-006): the pattern is the cells' sign
  counts, the majority direction and the min--max over cells. Hence no rank, no
  tercile and no largest-change season for them; each skip is recorded with its
  reason. The heat-index and FWI-summer-value `percent_change` is unaffected: it
  is DR-TD-004, a ratio of mean change to mean baseline, not a mean of
  percentages.
- **Alternatives considered.** A cell median as central value (a new rule; bends
  the ruling's intent); the cell mean as the work package wrote (would override
  M1-WP3b without GUIDANCE).
- **Affected files:** `src/climrr/table_patterns.py`, `docs/TABLE_PATTERNS_V1.md`,
  `reports/milestones/PILOT_BENCHMARK_REPORT.md`.


## D-043 --- Inference host for literature-statement extraction

- **Date:** 2026-10-29.
- **Status:** **decided** (COORDINATOR).
- **Context.** Run 1 of `scripts/litcollect/litstatement_agent.py` on Polaris
  (2026-10-29, Metis `gpt-oss-120b`) produced correct output for paper 134230133
  and then HTTP 504 / 502 on 3 of the next 4 papers. The Metis gateway appears to
  cut connections at about 60 s; a full-paper call with gpt-oss-120b's reasoning
  takes 25--40 s and sometimes longer. The same model is served on Sophia vLLM
  (`/resource_server/sophia/vllm/v1`, model id `openai/gpt-oss-120b`, confirmed
  via `/resource_server/sophia/jobs` on 2026-10-29).
- **Decision.** The same model (`gpt-oss-120b`) is served from **Sophia vLLM**
  instead of Metis for literature-statement extraction. **One model per run.**
  `base_url`, `model` and `endpoint_label` (`metis` / `sophia_vllm` / `other`)
  are recorded in every record, every `result.json` and `summary.json`. **Metis
  remains the fallback** when the Sophia job is down. Agent v2 adds `--base-url`
  / `--model` (default unchanged: Metis), retries on HTTP 5xx, connection errors,
  timeouts and empty or unparseable bodies (3 retries, 10 / 30 / 60 s), no
  `result.json` for a paper that still fails (listed in `failed_papers.txt`),
  migration of run-1 HTTP-error results to `result.failed_<timestamp>.json`, at
  most 6 statements (was 8), `max_tokens` 3500 and `--sleep` pacing.
- **Proposed, not authorized.** A later cross-model extraction (Llama-3.1-70B) on
  the same papers as a robustness check.
- **Affected files:** `scripts/litcollect/litstatement_agent.py` (v2),
  `src/climrr/litstatements.py`, `tests/test_litstatement_agent.py`,
  `docs/PROJECT_STATE.md`.

## D-044 --- Run 2 accepted as the literature-statement evidence for the pilot

- **Date:** 2026-11-01.
- **Status:** **decided** (COORDINATOR).
- **Context.** Run 2 of `scripts/litcollect/litstatement_agent.py` v2 (SHA-256
  `f70edbb33929354c4a5a3d3786f72c49ad41d201032a778725f3d004a1d370d6`; system prompt
  `fbedadd25a8a6a048983f9ed3c49997c73c4de771e9f5d689dacd9f56cb01fff`) ran on Polaris
  against Sophia vLLM `openai/gpt-oss-120b` at source commit `7919bbf`, over the 243
  frozen place-candidate papers (2026-10-30, 00:16--01:43 UTC; 10 RETRY lines, 0 FAIL).
  Delivered as `litstatements_run2_evidence.tar.gz`
  (`7d9077392ceb961035790a9dc3c89d9a825aabe56bca5ce0184ad674b9ffc414`):
  `statements.jsonl` `26ba676c004adb0bdb7018b0e748b30f0d8eee0225c968e48786fecb2742a15f`,
  `summary.json` `4da75e2d4cd3ba700afb6b13ecfe206bd8d1d531f6d7eed5e0a75d5ae1cf9a78`.
  243 papers, 1,018 statements, 485 `deterministic_pass`, 533 rejected
  (`passage_type_pass` 340, `span_reslice_pass` 129, `statement_value_pass` 90,
  `enums_valid` 84, `passage_length_pass` 7; a statement may fail several), 0 papers
  with error, endpoint `sophia_vllm openai/gpt-oss-120b` on all 243 records. All
  reproduced from the files by the ingest.
- **Decision.** Run 2 is **the literature-statement evidence for the pilot**,
  ingested into `artifacts/litstatements/run2/` (`manifest.json`; `prompt_user.txt`
  and `response.json` not copied, hashed). **Run 1** (Metis, interrupted by gateway
  timeouts, D-043; 2 papers with output) is **superseded**: recorded in the manifest,
  never ingested. The **21 parse-error papers** are recorded (ids in
  `run2_parse_error_ids.txt`); **no second pass for the pilot**. Statement ids
  `LS-<item_id>-<nn>`. **Evidence roles:** `core_candidate` (pass; passage_type
  own_finding / own_projection / review_synthesis), `cited_candidate` (pass;
  cited_finding), `background_consensus_candidate` (rejected only by
  `passage_type_pass` --- a background passage --- and the passage re-sliced),
  `unusable` (everything else). Counts: 379 / 106 / 262 / 271.
- **Observed at ingest (EXECUTOR).** All 21 parse errors ended with
  `finish_reason: length` at 3,500 completion tokens (the `--max-tokens` cap); the
  raw text is in the delivered `response.json`, which was read for counts only. The
  corpus index has no author, year or venue field. Two item ids (239052352,
  257056592) are one byte-identical paper; three more pairs share a title section.
- **Affected files:** `src/climrr/litstatements_run2.py`, `scripts/ingest_litstatements.py`,
  `artifacts/litstatements/run2/`, `tests/test_litstatements_run2.py`,
  `docs/LITSTATEMENTS_RUN2.md`, `docs/PROJECT_STATE.md`,
  `reports/milestones/PILOT_BENCHMARK_REPORT.md`.

## D-045 --- Deterministic aggregation and seeding rules v1

- **Date:** 2026-11-01.
- **Status:** **decided** (COORDINATOR; the aggregation rule as revised by the
  COORDINATOR ruling of 2026-11-01); **GUIDANCE to be notified in the P2 packet.**
- **Context.** The work package's first aggregation rule (DR-LIT-AGG-1: Jaccard >=
  0.35 on unigrams plus a merge of two statements sharing >= 2 of the arm's 60 most
  frequent tokens) **degenerated** on run 2: `fire` + `weather` or `heat` +
  `temperature` joined almost any pair, so the 24 arm x type x direction partitions
  became 54 clusters at every threshold (0.25 / 0.35 / 0.45), the largest of 114
  different mechanism statements; without the merge, Jaccard gave 691 clusters, 675
  singletons. The EXECUTOR stopped and escalated; Kaiyuan relayed the COORDINATOR
  ruling the same day.
- **Decision --- the rules.**
  - **DR-LIT-IND-1 (independence).** Two papers are independent when their ids differ
    and --- authors unavailable --- basis `assumed_independent_distinct_ids`,
    `author_check: unavailable`; authors available --- no shared author surname +
    initial. The corpus index has no author field, so every check is `unavailable`.
    Equal file hash and equal title are recorded as diagnostics, not used.
  - **DR-LIT-AGG-1 v2 (aggregation).** Only core / cited / background_consensus
    candidates enter. Partition arm x statement_type x direction (direction lexical,
    `direction_lexicon_v1.yaml`). Tokens: lowercase content unigrams and bigrams after
    `stopwords_v1.yaml` and the crude lemmatizer (`-ing` > 5 chars, `-ed` > 4, `-s` not
    `-ss` > 3). Per-arm document-frequency filter: a gram in more than 15 % of the arm's
    entering statements is dropped (`df_filter_dropped_v1.yaml`). Similarity: cosine of
    IDF-weighted binary vectors. Union-find at **cosine >= 0.30**. **No concept-lexicon
    merge** (`concept_lexicon_v1.yaml` is a frequency table only). Grid 0.20--0.50 for
    cosine and for Jaccard on the filtered grams reported; a cluster > 25 is reported,
    the rule is not changed again. Singletons are expected; semantic merging of
    paraphrases is **P2b**, agent-proposed with recorded rationale and human-checked,
    never code.
  - **Evidence strength.** `multi_source_supported`: >= 2 independent papers with core
    or cited statements in the same v2 cluster; else `review_supported`: a
    review_synthesis member; else `single_source_supported`: one paper contributes core
    or cited statements; else `background_only`.
  - **DR-SEED-1 (seeds).** A seed per table pattern; clusters paired by family (heat_index
    <-> `extreme_heat_v1`, fire_weather_index <-> `fire_weather_v1`) and direction
    (equal, or `unspecified`); `geography_relevant` if a member's region names the
    pattern's state, its NCA5 region, a regional contrast's covered region, "United
    States" / "US" / "CONUS" / "contiguous", or the scope is global / national, else
    `geography_other` (listed). Rank: strength, relevant first, independent papers.
    `eligible_for_pilot`: pattern not `acceptance_blocked`, and >= 1
    `multi_source_supported` mechanism / driver cluster that is geography_relevant. If
    fewer than 10 seeds are eligible, the pilot may use single-source clusters labelled
    as such for some items (GUIDANCE ruling).
- **EXECUTOR choices inside the rules (recorded, for COORDINATOR confirmation).**
  Inflected forms spelled out in the direction lexicon; terms from both lists ->
  `unspecified`. Bigrams join tokens adjacent after stopword removal. The
  representative statement uses the v2 cosine (the work package said Jaccard). Place
  matching removes periods first ("U.S." = "US"); whole words; no gazetteer. Cluster
  rank ties: more statements, then id. `use_case_level`, first that applies: regional
  contrast with a cluster -> 4; mechanism / driver cluster -> 3; caveat cluster naming a
  scenario -> 7; else 1. A `not_computable` pattern is not eligible (it has no value).
  Seed order: more eligible clusters, then the top-three cluster keys, then pattern id.
  The provisional State label (IC-012) is carried as a blocker but does not remove
  eligibility (D-034).
- **Result (P2a).** 747 statements entering; **731 clusters, 721 singletons**; 3
  `multi_source_supported`, 24 `review_supported`, 455 `single_source_supported`, 249
  `background_only`; no cluster > 25 at any grid threshold. 2,812 seeds; **1,316
  eligible under DR-SEED-1 as written, but 1,292 of them only through
  `LC-extreme_heat_v1-driver-071`**, whose two papers are the byte-identical pair and
  which is relevant to every heat-index pattern through a "national" scope (Malaysia);
  **24 eligible without it** (Florida heat-index seeds, through a heat-index /
  acute-kidney-injury cluster). FWI: 1,404 seeds, 352 acceptance-blocked, 0 eligible.
  **Escalated to the COORDINATOR:** whether a byte-identical paper under two ids may
  count as two independent sources, and whether a non-U.S. national scope should make
  a cluster relevant to U.S. patterns.
- **Affected files:** `src/climrr/litaggregate.py`, `src/climrr/itemseeds.py`,
  `src/climrr/p2a_review.py`, `src/climrr/xlsxlite.py`, `scripts/aggregate_litstatements.py`,
  `scripts/build_item_seeds.py`, `scripts/build_p2a_review.py`,
  `data/metadata/litstatements/` (four files), `artifacts/litstatements/run2/clusters_v1*`,
  `artifacts/benchmark/item_seeds_v1_summary.json`,
  `artifacts/benchmark/review/P2a_seeds_v1.csv`, `tests/test_litaggregate.py`,
  `tests/test_itemseeds.py`, `docs/LITSTATEMENTS_RUN2.md`.

## D-046 --- DR-LIT-IND-1 v2: paper independence

- **Date:** 2026-11-01.
- **Status:** **decided** (COORDINATOR ruling of 2026-11-01, relayed by Kaiyuan; answers the D-045
  escalation on the byte-identical pair).
- **Context.** Under DR-LIT-IND-1 (D-045) two ids were independent whenever they differed; 1,292 of the
  1,316 P2a-eligible seeds were eligible only through `LC-extreme_heat_v1-driver-071`, whose two papers
  (239052352, 257056592) are one byte-identical file.
- **Decision.** Identical `paper_sha256` -> **one paper**. Identical normalized title (lowercase,
  punctuation / whitespace collapsed) -> **`possible_duplicate`, counted as one**. Otherwise
  `assumed_independent_distinct_ids` (no author field in the corpus index).
- **Implementation (EXECUTOR).** `src/climrr/litindependence.py`; the relation is closed transitively and
  each paper gets a `canonical_id` (smallest item id of its group). Titles are read from the run-2
  tarball's `prompt_user.txt` `[SECTION: title]` (`scripts/build_independence_v2.py`, tarball checked against
  its D-044 pin) and stored as hashes only. Normalization: lowercase, `[\W_]+` -> one space.
- **Result.** 243 papers -> **239 canonical**: one same-SHA-256 group (239052352 / 257056592) and three more
  same-title groups (221671377 / 256835585; 237554329 / 239696378; 243767055 / 257108685) --- the same four
  pairs the D-045 diagnostics listed. Observed: the 221671377 / 256835585 "title" is an institutional line
  ("... Geological Survey Earth Resources Observation and Science (EROS) Center"), so that pair may be two
  papers; under the rule it counts as one. `clusters_v1b` (the v1 clusters, same members, strengths under
  v2): multi-source **2** (was 3; `LC-extreme_heat_v1-driver-071` is now single-source), review 24, single 456,
  background-only 249.
- **Affected files:** `src/climrr/litindependence.py`, `scripts/build_independence_v2.py`,
  `artifacts/litstatements/run2/independence_v2.json`, `artifacts/litstatements/run2/clusters_v1b*`,
  `tests/test_litindependence.py`.

## D-047 --- DR-SEED-1 v2 geography

- **Date:** 2026-11-01.
- **Status:** **decided** (COORDINATOR ruling of 2026-11-01; answers the D-045 escalation on non-U.S.
  national scopes).
- **Decision.** A statement's `region_scope` alone makes it relevant only when `global`. `national` /
  `continental`: relevant only if the region string matches a U.S. gazetteer (United States, U.S., US, USA,
  CONUS, contiguous / continental United States, North America). `subnational` / `local`: relevant only if
  the region string contains the pattern's state name or NCA5 region name as a whole phrase, with an
  exclusion list `data/metadata/geography/region_match_exclusions_v1.yaml` (ruling: "Sierra Nevada",
  "Nevada County", "Washington, D.C." / "Washington DC" not Washington state; "New York City" -> New York;
  "Kansas City" matches neither Kansas nor Missouri by the city alone; plus what the data shows).
- **Implementation (EXECUTOR).** `src/climrr/litgeo.py`. Classification per (region string, scope):
  `us_national`, `state:<name>`, `nca:<name>`, `global`, `other`, `unknown` (empty / `unknown` region, or
  scope `unknown`); the rule that fired is recorded. Matching on normalized strings (periods removed,
  lowercase, non-alphanumerics -> space); an exclusion phrase is masked before the names it blocks are
  matched. Exclusions added from the data: "Southeast Asia" (blocks NCA5 Southeast); as a gazetteer
  collision, "West Virginia" (blocks Virginia). "Georgia" (two subnational statements) is matched to the
  state and flagged `ambiguous` (it may be the country). An NCA5-region pattern matches its region name
  only, not its member states' names (as in v1).
- **Result.** 747 entering statements: us_national 77, state 119, nca 5, global 118, other 228, unknown 200
  (148 distinct region x scope rows, 133 distinct strings; inspection file
  `artifacts/litstatements/run2/region_strings_v1.csv`). **Observed, not changed:** 50 statements carry a
  U.S.-wide string under a subnational / local scope ("United States" 8, "western United States" 10,
  "southeastern United States" 13, "contiguous US" 4, ...) and are `other` under the rule; "southeastern" /
  "Northeastern" are not the whole phrases "Southeast" / "Northeast".
- **Affected files:** `src/climrr/litgeo.py`, `data/metadata/geography/region_match_exclusions_v1.yaml`,
  `artifacts/litstatements/run2/region_strings_v1.csv`, `tests/test_litgeo.py`.

## D-048 --- Grouping and eligibility v2; D-045 choices confirmed

- **Date:** 2026-11-01.
- **Status:** **decided** (COORDINATOR ruling of 2026-11-01).
- **Decision.**
  - Clusters v1 (DR-LIT-AGG-1 v2) are a **lexical baseline kept as diagnostic evidence**. Grouping for the
    pilot is **agent-proposed and human-checked** (`scripts/litcollect/litgroup_agent.py` v1).
  - **Eligibility** = the pattern is not acceptance-blocked, it is computed, and >= 1 geography-relevant
    (D-047) **mechanism / driver statement of any strength** pairs with it. **Strength ranks, it does not
    gate.**
  - The EXECUTOR choices listed in D-045 are **accepted**. (The ruling counts five; the EXECUTOR reads them as
    D-045 lists them: direction-lexicon inflections with both-lists -> `unspecified`; bigrams of tokens
    adjacent after stopword removal; the representative statement by v2 cosine; place matching with periods
    removed, whole words; and the ranking / seeding details --- rank tie-breaks, `use_case_level` precedence,
    `not_computable` not eligible, seed order, IC-012 carried as non-blocking. Place matching is superseded
    for seeding by D-047, and the seed rank and levels by the v2 choices below.)
- **Implementation (EXECUTOR; choices recorded for COORDINATOR confirmation).** `src/climrr/itemseeds_v2.py`:
  family and direction pairing kept from DR-SEED-1; entering statements are the core / cited /
  background-consensus candidates; strength = the statement's `clusters_v1b` strength. Statement rank:
  strength, then basis (state > NCA5 region > us_national > global), role, id. Seed rank: best strength among
  relevant mechanism / driver statements, then more of them matched by a state / region name, then more
  independent (D-046) core / cited papers, then more such statements, then pattern id. Levels: 4 (regional
  contrast with a relevant mechanism / driver), 3, 7 (a relevant caveat naming a scenario), and **1 for every
  computed pattern** (v1 used 1 only as a fallback).
- **Result.** 2,812 seeds; **2,368 eligible** (v1: 1,316): heat index **1,316** (level 3: 1,300; level 4: 16) ---
  every computed heat-index pattern except the not-computable ones --- and FWI **1,052** (every FWI pattern not
  acceptance-blocked). Eligibility is near-universal because a U.S.-national or global mechanism / driver
  statement is relevant to every U.S. pattern; ranking, not eligibility, now separates seeds. 312 statements
  are relevant to >= 1 pattern; 124 name a state or NCA5 region.
- **Affected files:** `src/climrr/itemseeds_v2.py`, `scripts/build_item_seeds_v2.py`,
  `artifacts/benchmark/item_seeds_v2_summary.json`, `src/climrr/litgroups.py`,
  `scripts/build_group_partitions.py`, `artifacts/litgroups/partitions_v1*`,
  `scripts/litcollect/litgroup_agent.py`, `src/climrr/synthpackets.py`, `scripts/build_synth_packets.py`,
  `scripts/litcollect/litsynth_agent.py`, `src/climrr/benchmark_items.py`, `src/climrr/pilot_shortlist.py`,
  `scripts/pilot_shortlist.py`, `artifacts/benchmark/pilot_shortlist_v1*`, `docs/PILOT_P2B_DESIGN.md`.

## D-047a --- DR-SEED-1 v2 geography amended: U.S. names regardless of scope; `us_subregion`

- **Date:** 2026-11-01.
- **Status:** **decided** (COORDINATOR ruling of 2026-11-01, second set; answers the D-047 observation that 50
  U.S.-wide statements with a subnational / local scope were `other`).
- **Decision.** A region string naming the United States ("United States", "U.S.", "US", "USA", "contiguous /
  continental US", "CONUS", "lower 48") is `us_national` **regardless of scope**. A string naming the U.S. with a
  directional or regional qualifier ("southeastern United States", "western US", "the U.S. Southwest" ...) is a new
  class **`us_subregion`** with the `qualifier` recorded; relevant to every U.S. pattern; ranked below `state` /
  `nca`, above `us_national`; the qualifier is carried into packets and the workbook. **No qualifier-to-state
  mapping.**
- **Implementation (EXECUTOR; choices recorded for COORDINATOR confirmation).** `src/climrr/litgeo.py` v2 (default;
  `Gazetteer(..., version="v1")` keeps D-047 byte-for-byte, so `region_strings_v1.csv`, `item_seeds_v2.jsonl` and
  `partitions_v1.jsonl` stay reproducible --- checked byte-identical). U.S. names also include "conterminous United
  States". The qualifier is the string minus every U.S. name and the national-extent words (contiguous, continental,
  conterminous, entire, whole, mainland), function words trimmed from its ends; it is a qualifier when it holds a
  word of a closed directional list (north ... southwestern, central, midwest(ern), upper, interior) or regional
  list (region(s), ecoregion(s), coast(al), gulf, plains, mountain(s), rocky / rockies, basin, valley, desert, lakes,
  appalachia(n)). Order: under a subnational / local scope a whole-phrase state / NCA5 name still wins (D-047); then
  a U.S. name; then the D-047 rules. Choices: "North America" is not a U.S. name and stays scope-gated (national /
  continental -> `us_national`, as D-047); a remainder without a listed word is `us_national` ("Houston, TX, USA",
  "Australia, Canada, United States").
- **Result.** `scripts/build_region_strings_v2.py` -> `artifacts/litstatements/run2/region_strings_v2.csv` (147
  region x scope rows, 133 strings; the v1 classification beside each) and `region_strings_v2_summary.json`. 747
  entering statements: us_national **81**, us_subregion **46**, state 119, nca 5, global 118, other **178**, unknown
  200. **All 50 D-047 drops are recovered** (13 `us_national`, 37 `us_subregion`); 9 statements move
  `us_national` -> `us_subregion`. Qualifiers: western 18, southeastern 16, eastern 5, and seven with one statement
  each. *Observed:* D-047 and the P2b-prep state say 148 region x scope rows; the CSV and its summary have 147.
- **Affected files:** `src/climrr/litgeo.py`, `src/climrr/itemseeds_v2.py` (v1 class lists),
  `scripts/build_item_seeds_v2.py`, `scripts/build_group_partitions.py` (v1 pinned), `scripts/build_region_strings_v2.py`,
  `artifacts/litstatements/run2/region_strings_v2*`, `src/climrr/synthpackets.py`, `tests/test_litgeo.py`.

## D-049 --- Claim type is a human-checked semantic tag assigned by the grouping agent; code never infers it

- **Date:** 2026-11-01.
- **Status:** **decided** (COORDINATOR ruling of 2026-11-01, second set; answers the P2b-prep flag that most
  named-place heat statements are health / exposure findings).
- **Decision.** Every group and singleton of the grouping run carries `claim_about` in {`hazard_change_mechanism`,
  `hazard_definition_or_measurement`, `impact_or_exposure`, `method_or_data`, `other`}, defined one line each in the
  prompt. It is assigned by the agent and checked by a human; **code never infers it**. Deterministic check: the
  value is in the enum. With it, **DR-SEED-RANK-2** (same ruling): statements / groups on a seed are ordered by
  relevance class (state > nca > us_subregion > us_national > global), then claim type
  (hazard_change_mechanism > hazard_definition_or_measurement > other), then strength, then n_papers; packets for
  rungs 1--7 take `hazard_change_mechanism` groups as drivers (<= 10) and `hazard_definition_or_measurement` as
  context (<= 4), exclude `impact_or_exposure`, `method_or_data`, `other` and record them in `excluded_groups`;
  rung 7 adds caveat-type groups.
- **Implementation (EXECUTOR).** `scripts/litcollect/litgroup_agent.py` **v2** (SHA-256
  `09edaa4e09826af7d9abf79714dc72bc4e98a5e5c9712e587bd00cbfea22f961`, pinned in its test): the v1 prompt with the
  tag and its definitions inserted before the JSON spec; singletons returned as `{id, claim_about}`; a value outside
  the enum fails that record only (kept, flagged; the partition still passes); `summary.json` counts by claim type.
  Prompt hashes: template `ac135f00570d75f487c7bd414a662a18c271861afa5f026e3e17b3c4fb752ae7`; filled, heat
  `2c4a1dd0fa2c89db0096878f01c0be02e0e731df5f99f6580bdb4cb9356df311`, fire
  `1134a3083df2cd7d340d741b93e598455b8799c839389b3f9b1f634c54e4b7c7`. `src/climrr/synthpackets.py` v2 implements
  DR-SEED-RANK-2. Choices, for confirmation: n_papers = canonical (D-046) papers among the group's relevant members;
  a level-1 packet still carries no group (the filter applies to the rungs that carry literature); caveat groups at
  rung 7 are not filtered by claim type, scenario-naming caveats first; the excluded list also records groups over a
  cap; a group whose `claim_about` is outside the enum is excluded with that value as its reason; relevance is
  recomputed in the packets under D-047a (the seed file keeps D-047). `litsynth_agent.py` v1: docstring paths only
  (SHA-256 `3b6c7ca9d7837df2592b72efd8927280734f7cc09132603db4bd8e7111b1f65f`; system prompt unchanged).
- **Affected files:** `scripts/litcollect/litgroup_agent.py`, `scripts/litcollect/litsynth_agent.py`,
  `src/climrr/synthpackets.py`, `scripts/build_synth_packets.py`, `tests/test_litgroup_agent.py`,
  `tests/test_litsynth_agent.py`, `tests/test_synthpackets.py`, `docs/PILOT_P2B_DESIGN.md`.

## D-050 --- Pilot seed selection v1

- **Date:** 2026-11-01.
- **Status:** **decided** (owner decision, Kaiyuan, 2026-11-01).
- **Decision.** Ten seeds of `pilot_shortlist_v1.csv`, in this order, at these rungs: SD2-TP1-00018 (1),
  SD2-TP1-00069 (1), SD2-TP1-00071 (3), SD2-TP1-00271 (3), SD2-TP1-00460 (3), SD2-TP1-00589 (3), SD2-TP1-02785 (4),
  SD2-TP1-02787 (4), SD2-TP1-02789 (4), SD2-TP1-00075 (7). Excluded from the shortlist: **duplicate quantity** ---
  SD2-TP1-00011, SD2-TP1-00076; **percent change on a near-zero baseline** --- SD2-TP1-00129, 00329, 00518, 00647,
  02786, 02788, 02790.
- **Implementation (EXECUTOR).** `data/metadata/benchmark/pilot_selection_v1.yaml` (SHA-256
  `c9f090297fd1beacbd524e33f571e275b2205f6e2b99687955999e3577f516fa`, pinned in `data/manifest.json`; it records the
  shortlist's hash); `src/climrr/pilot_selection.py` checks it against the pin and the shortlist (rungs = shortlist
  levels; selected, excluded and unlisted cover the shortlist exactly). `scripts/build_synth_packets.py --selection`
  builds exactly these ten (`BI-P2B-0001..0010`). The one-line reasons of the selected seeds are EXECUTOR
  descriptions from the shortlist rows, for Kaiyuan's confirmation. **Flagged:** SD2-TP1-00017 (Florida, rung 7,
  direction) is on the shortlist but neither selected nor excluded with a reason; it is listed as
  `not_selected_no_reason_recorded`, no reason assigned.
- **Affected files:** `data/metadata/benchmark/pilot_selection_v1.yaml`, `data/manifest.json`,
  `src/climrr/pilot_selection.py`, `scripts/build_synth_packets.py`, `tests/test_pilot_selection.py`.

## D-051 --- Grouping agent budget and chunking

- **Date:** 2026-11-01.
- **Status:** **decided** (COORDINATOR, 2026-11-01).
- **Context.** Grouping run 1 (`litgroup_agent` v2; Sophia vLLM, `openai/gpt-oss-120b`, 2026-11-02 00:48 UTC,
  `litgroups/run1`): 11 partitions, 2 pass, 9 fail. Every partition of >= 46 statements ended with
  `finish_reason=length`, no content and >= 20,000 characters of reasoning: the `max_tokens` cap of 6,000 was spent on
  reasoning. The 28-statement partition finished (`stop`) but failed `ids_exactly_once_pass`. The partitions of 11
  and 15 statements passed. **Run 1 is superseded (budget)**; its output stays on Eagle as evidence, not ingested.
- **Decision.** `reasoning_effort` low; `max_tokens` 16000; chunks of <= 40 statements; one corrective retry; no
  merging across chunks by code.
- **Implementation (EXECUTOR).** `scripts/litcollect/litgroup_agent.py` **v3** (SHA-256 `e094aa5cbd4b981042fe07f165afc5d83ba77000ca718f185bcecee325d845f4`, pinned in its test):
  `--reasoning-effort {low,medium,high}` (default low) sent as `reasoning_effort` in the chat-completions body; on
  HTTP 400 the call is retried once without it and the record says `reasoning_effort_applied: false`; `--max-tokens`
  default 16000; both in every record and in `summary.json`. `--chunk-size` default 40: members ordered by region
  class (state, nca, us_subregion, us_national, global, other, unknown; anything else last), then statement id, cut
  into ceil(n / 40) consecutive chunks whose sizes differ by at most one; chunk id `<partition>.c<k>` (every partition
  has at least `.c1`); one call per chunk; group ids `LG-<arm>-<type>-c<k>-<nnn>`, numbered per arm x type x chunk
  index over the partitions in file order. The 11 partitions of `partitions_v1.jsonl` give **23 chunks** (28 -> 1;
  116, 118, 102, 106 -> 3 each; 74, 65, 66, 46 -> 2 each; 15, 11 -> 1 each). Corrective retry: when a reply parses
  but fails `ids_exactly_once_pass`, one follow-up turn in the same conversation ("These ids are missing: [...].
  These ids appear more than once: [...]. Return the complete corrected JSON with every id exactly once.", SHA-256
  `5d052853cc681596553912d25747cd59bbc7b548009e10715b7da30ea88d54b6`), the checks re-run on the second reply; still failing -> `deterministic_fail`. Recorded: `model_attempts`
  (model turns, 1 or 2), `corrective_retry_used`, the first turn's checks and raw text (`first_turn`), and per turn
  `finish_reason`, `content_chars`, `reasoning_chars`. System prompt unchanged (template
  `ac135f00570d75f487c7bd414a662a18c271861afa5f026e3e17b3c4fb752ae7`; filled heat
  `2c4a1dd0fa2c89db0096878f01c0be02e0e731df5f99f6580bdb4cb9356df311`, fire
  `1134a3083df2cd7d340d741b93e598455b8799c839389b3f9b1f634c54e4b7c7`). `scripts/litcollect/litsynth_agent.py` **v2**
  (SHA-256 `a40909efb593520ef06e7ce03cae01227de0b16eb69dcfd54b9a2c8c41f8cc21`): the same budget flags and corrective turn, no chunking; system prompt unchanged
  (`8750154045817aeff187674d67efef3b0560947de10c381bc85c9bf0e077ccd9`). The chat call is local to `litgroup_agent`
  (`call_chat`, `call_turn`), because `softqa_agent.call_model` is pinned byte-identical and takes neither a message
  list nor `reasoning_effort`.
- **Owner answers (Kaiyuan, 2026-11-01, in the EXECUTOR session).** (1) The grouping corrective turn fires only for a
  reply that **parsed**; a reply with no JSON (for example cut off at `max_tokens`) is a fail, not retried with "every
  id missing". (2) The synthesis corrective turn fires **on a parse failure only** ("Your reply did not contain a
  JSON object with the keys "prompt" and "reference_answer". Return the complete JSON object.", SHA-256 `256db051b3ddfa93d893e4573a2e818ecd4623d96ddac0aaebdba932c6e2a01a`); an
  item that parses and fails the post-checks is not retried, so the model is never told what the leakage or number
  checks caught.
- **Limitations, recorded.** Groups are not merged across chunks; the reviewer may merge, and a merge pass would be a
  separate decision. The chunk order uses the `region_class` stored in `partitions_v1.jsonl`, which is geography v1
  (no `us_subregion` value occurs there). The corrective message names missing and repeated ids only; an id not in
  the input is reported in the checks but not in the message.
- **Affected files:** `scripts/litcollect/litgroup_agent.py`, `scripts/litcollect/litsynth_agent.py`,
  `tests/test_litgroup_agent.py`, `tests/test_litsynth_agent.py`, `docs/PILOT_P2B_DESIGN.md`, `docs/PROJECT_STATE.md`.

## D-052 --- Grouping run 2 accepted as the pilot's literature grouping

- **Date:** 2026-11-02.
- **Status:** **decided** (COORDINATOR, 2026-11-02).
- **Context.** Grouping run 2 (`litgroup_agent` v3, SHA-256 `e094aa5cbd4b981042fe07f165afc5d83ba77000ca718f185bcecee325d845f4`;
  Sophia vLLM, `openai/gpt-oss-120b`; source commit `7676e53319b3b7a5962b0b431c5457837e7c37ba`; `reasoning_effort=low`,
  `max_tokens=16000`, `chunk_size=40`), delivered as `litgroups_run2_evidence.tar.gz`
  (`a90ad7f011424db37082ea692b1987c9a7697d399ef20c1737afa8535374e2eb`): `groups.jsonl`
  `fc5ceea5b57a7d0bcfc9fe7f88de5f171aaebd60b4ce1afeb51acd179d4b558a`, `summary.json`
  `0253c687deb304d0a3a72e6755d6fe5a39815932e680977e11834c4bbf4ab5c5`; system-prompt template
  `ac135f00570d75f487c7bd414a662a18c271861afa5f026e3e17b3c4fb752ae7`, corrective template
  `5d052853cc681596553912d25747cd59bbc7b548009e10715b7da30ea88d54b6`. 11 partitions, 23 chunks, 23 pass, 0 fail;
  15 corrective turns; 239 groups, 155 singletons, 747 statements each exactly once.
- **Decision.** Run 2 is the pilot's literature grouping. **Three chunks passed on a second attempt with identical
  configuration** (`extreme_heat_v1.driver.c1`, `extreme_heat_v1.driver.c2`, `fire_weather_v1.mechanism.c2`; the
  first attempts failed `ids_exactly_once_pass` after their corrective turn and are kept as
  `chunks/<id>.failed_attempt1.json`, recorded in the manifest's `second_attempt_chunks`). **Cross-chunk merging is
  deferred to human review** (Kaiyuan, `P2b_groups_v1.xlsx`, disposition `merge_with`). Run 1 stays superseded (budget,
  D-051).
- **Implementation (EXECUTOR).** `scripts/ingest_litgroups.py`, `src/climrr/litgroups_run2.py` ->
  `artifacts/litgroups/run2/` (`manifest.json` `36931849a2de42d9931bbd491b2fc95ba0c71ba9ac0b3b0aa42be54b0bda80d0`;
  `groups_enriched.jsonl` `924a7b0d386541c698c9f4c9ba8d83e7fee41da240a0534a9fe31d6ab519a70a`); packets
  `artifacts/benchmark/synth_packets/` (`manifest.json` `80af2d0dbe3c9601f06246c621d430ae4c7b1f7e4318fbecdec8e7d5558611c1`);
  workbook `scripts/build_p2b_groups_review.py`, `src/climrr/p2b_review.py`.
- **Recorded, for the COORDINATOR.** (1) 105 of the 239 groups have one member (the model's labelled one-member groups;
  the agent's `single_member` check is not gating); `is_singleton` follows the agent's `kind`. (2) The packets keep the
  file name `PK-<seed_id>.json` (what the pinned `litsynth_agent.py` reads); the item id `BI-P2B-<nnnn>` is inside each
  packet and in `manifest.json` (the work package named the files `BI-P2B-<nnnn>.json`; the builder's `index.json` is now
  `manifest.json`). (3) Heat-arm fire statements tagged `hazard_change_mechanism` lead the heat packets' drivers; the
  claim tag is the agent's (D-049) and is for the human check, not for code.
- **Affected files:** `src/climrr/litgroups_run2.py`, `src/climrr/p2b_review.py`, `scripts/ingest_litgroups.py`,
  `scripts/build_p2b_groups_review.py`, `scripts/build_synth_packets.py`, `tests/test_litgroups_run2.py`,
  `artifacts/litgroups/run2/`, `artifacts/benchmark/synth_packets/`, `artifacts/benchmark/review/P2b_groups_v1.csv`,
  `docs/PILOT_P2B_DESIGN.md`, `docs/PROJECT_STATE.md`, `reports/milestones/PILOT_BENCHMARK_REPORT.md`.

## D-053 --- Group dispositions v1

- **Date:** 2026-11-02.
- **Status:** **decided** (COORDINATOR proposal, **confirmed by Kaiyuan 2026-11-02 as proposed**).
- **Context.** Grouping run 2 (D-052) deferred cross-chunk merging and claim-type checks to human review; the heat
  packets' top drivers included fire statements tagged `hazard_change_mechanism`.
- **Decision.** `data/metadata/benchmark/group_dispositions_v1.csv` (byte-identical copy of
  `P2b_groups_dispositions_proposed_v1.csv`, SHA-256 `71f0777727be7beba483cd00cb33c6677ed86c0213ecc26cc081940273d40b82`;
  manifest-pinned) is applied when the packets are built; the groups file stays immutable evidence. Vocabulary:
  `accept` (unchanged); `relabel:<claim_about>` (tag replaced, `claim_about_source: reviewer`); `not_about_family`,
  `reject` (excluded from every packet of the arm, reason recorded); `merge_with:<group_id>` (members unioned into the
  target, strength and independence recomputed under D-045 / D-046, merged ids recorded); `exclude_from_rung7`
  (excluded from caveat slots). Kaiyuan's column overrides the proposal where filled (empty everywhere in v1).
  Applied to the eight heat packets with groups; fire-arm groups untouched.
- **Counts.** 107 heat groups: accept 44, exclude_from_rung7 40, not_about_family 11, relabel 7, reject 3,
  merge_with 2 (into `LG-extreme_heat_v1-mechanism-c1-021`).
- **Recorded, for the COORDINATOR.** 44 of the 151 heat-arm groups and all singletons have no row and are unchanged;
  no unlisted group reaches a packet, but three heat singletons do (`LG-extreme_heat_v1-driver-c2-011`,
  `…-mechanism-c1-020`, `…-mechanism-c1-010`; `docs/PILOT_P2B_DESIGN.md` §11).
- **Affected files:** `data/metadata/benchmark/group_dispositions_v1.csv`, `data/manifest.json`,
  `src/climrr/litgroups.py`, `src/climrr/synthpackets.py`, `scripts/build_synth_packets.py`, tests.

## D-054 --- DR-SEED-RANK-3 and the rung-7 caveat filter

- **Date:** 2026-11-02.
- **Status:** **decided** (COORDINATOR work package P2b-final-prep).
- **Decision.** Caveat slots (rung 7) accept only `claim_about` in {`hazard_change_mechanism`,
  `hazard_definition_or_measurement`}; others are excluded as `caveat_claim_about:<value>`. Attachment order within a
  role (DR-SEED-RANK-3): (1) place-named for the seed's state or NCA region; (2) evidence strength (multi > review >
  single > background); (3) relevance class (us_subregion > us_national > global); (4) n_papers; (5) group id.
  Supersedes DR-SEED-RANK-2 (relevance class first, then claim type).
- **Recorded (EXECUTOR).** The order applies to the driver, context and caveat roles alike; v2's scenario-naming
  priority for caveats is not kept. Place-named = a relevant member's basis is `state` or `nca_region`.
- **Affected files:** `src/climrr/synthpackets.py` (v3), `tests/test_synthpackets.py`, `tests/test_pilot_selection.py`,
  `tests/test_litgroups_run2.py`.

## D-055 --- Pattern-level grading

- **Date:** 2026-11-02.
- **Status:** **decided** (COORDINATOR, 2026-11-02). Implements the mentor's "not too specific" direction (D-035,
  D-036) and the ruling's disclosed-descriptor rule (D-041).
- **Context.** Synthesis run 0 (agent v2; Polaris `litsynth/run0_rung1`, 2026-11-02 18:13 UTC; 2 rung-1 items) rejected
  both items on `numbers_untraced` only: rounded values not in the packet ("15", "44", "40"; "12", "8") and
  number-words ("sixteen", "forty-five", "twenty-four") the v1 checker did not detect. Run 0 is superseded by agent v3.
- **Decision.** Exact values are provenance-only (`reference_components`); the graded text (reference answer, rubric)
  uses code-generated descriptors (DR-DESC-1, `data/metadata/benchmark/descriptor_rules_v1.yaml`, SHA-256
  `5c2090a77e0424d43603c9766c8925cee50a3b8fd31f24351334adbf82934650`): direction word; magnitude class from mean_to /
  mean_from (< 1.25 slight, 1.25--1.75 moderate "about half again as many", 1.75--2.5 roughly doubling, 2.5--3.5 roughly
  tripling, > 3.5 more than tripling); baseline < 1 day -> "from rare or no such days to …"; a coarse anchor pair by
  `round()`; the tercile descriptor; regional ranking with largest / smallest; horizon and scenario phrases. Number-words
  are checked. Synthesis agent v3 (`litsynth_agent.py` SHA-256
  `d582c008fa689f06fba4ed4e994238654f9d2bbc97e92c99a4ae9ed1604b4dac`, system prompt
  `d5805e5dcdcbaac56b05f26f3aef6ebff58d3bf106c9313df36eeb71507e0272`) and post-checks v2 (number-words,
  `exact_value_in_graded_text`).
- **Recorded (EXECUTOR), for confirmation.** Class intervals `[lower, upper)` with 3.5 in "roughly tripling"; no class for
  a decrease; "<class>" in the low-baseline phrase read as the future anchor; Python `round()` (half-even at .5); no
  magnitude class or anchors for a regional contrast (no baseline mean stored); "one study / paper / analysis" and
  "one high-emissions scenario" exempt from the number-word check; numbers in the prompt are traced too.
- **Affected files:** `data/metadata/benchmark/descriptor_rules_v1.yaml`, `data/manifest.json`,
  `src/climrr/pattern_descriptors.py`, `src/climrr/synthpackets.py`, `src/climrr/benchmark_items.py`,
  `scripts/litcollect/litsynth_agent.py`, `scripts/build_synth_packets.py`, `artifacts/benchmark/synth_packets/`,
  `docs/PILOT_P2B_DESIGN.md`, `docs/PROJECT_STATE.md`, tests.

## D-053a --- Group dispositions v1a and the no-disposition rule

- **Date:** 2026-11-02.
- **Status:** **decided** (COORDINATOR, 2026-11-02, P2b hotfix; Kaiyuan-confirmed). Amends D-053.
- **Context.** Packets v3 attached three heat singletons that had no disposition (D-053, recorded).
- **Decision.** (1) Three rows appended: `LG-extreme_heat_v1-driver-c2-011` `not_about_family` ("dew-point experiment
  on runoff and fire; fire statement in heat arm"); `LG-extreme_heat_v1-mechanism-c1-010` `relabel:impact_or_exposure`
  ("indoor building temperature: exposure"); `LG-extreme_heat_v1-mechanism-c1-020` `accept` ("rising minimum
  temperature as heat-stress mechanism; reviewer to confirm"). (2) The packet builder excludes any group or singleton
  that would be attached but has no disposition, with reason `no_disposition`, in the packet's `excluded_groups` and
  in the packet manifest's `undisposed_candidates` (ids, labels, member statements, packets) for the next review round.
- **Recorded (EXECUTOR).** The file is `data/metadata/benchmark/group_dispositions_v1a.csv` (SHA-256
  `af291d37fbe46a2e7979c09b4e23e00c2f12d05166371f253a75eb848d3d9cfd`, 110 rows, manifest-pinned): v1 byte-for-byte plus
  the three rows (CRLF, label empty for the singletons). v1 is kept unchanged, as its storage policy requires and as
  the evidence for packets v3. "Would be attached": the candidate has a role and lies within its role's cap after the
  undisposed candidates ranked above it are skipped; the next disposed candidate takes the place; undisposed
  candidates beyond the cap stay `over_cap:<role>`. Packets v3a: `undisposed_candidates` = 0.
- **Affected files:** `data/metadata/benchmark/group_dispositions_v1a.csv`, `data/manifest.json`,
  `src/climrr/litgroups.py`, `src/climrr/synthpackets.py` (v3a), `scripts/build_synth_packets.py`,
  `artifacts/benchmark/synth_packets/`, tests.

## D-055a --- Literature-number rule (post-checks v2.1)

- **Date:** 2026-11-02.
- **Status:** **decided** (COORDINATOR, 2026-11-02, P2b hotfix). Amends D-055.
- **Decision.** A number (digits or number-word) in a reference sentence tagged with group ids, or in a rubric
  point that cites group ids, passes if it appears verbatim in that group's label or any member statement (whitespace,
  ° and ℉ / °F spellings normalised). In table-pattern sentences and untagged text the v2 rule stands. Rubric points
  carry `source_ids` (pattern or group ids); the prompt requires them.
- **Recorded (EXECUTOR).** `synthesis_post_checks` v2.1; packets v3a carry `checks_input.group_texts` (label and member
  statements per attached group). Only cited ids that are attached groups count. A number written with °F / °C passes
  only if the group states it with the same unit; a bare number passes if the group states it at all. The integrated
  paragraph, the prompt, `acceptable_variants`, `disallowed_claims` and `fatal_errors` are untagged (v2 rule).
  `source_ids` apply to required and optional points; a point without them is not a failure in itself (the v2 rule
  applies; counted in `checks.rubric_points_without_source_ids`). The exact-value check is unchanged. Synthesis agent
  v3.1 (`litsynth_agent.py` SHA-256 `10abc0c5eea05683722158967272e7f5bd63034238737f5ac63466e65b01e59f`, system prompt
  `675e22886251031e99f5c14dda8ae6b97428a520cef04c61df80b681bdc96b07`): rubric points as objects with `source_ids`
  (flattened to strings in the schema-v2 item; tagged points kept in `review.history[0]`), and the literature
  exception stated in the prompt.
- **Affected files:** `src/climrr/benchmark_items.py`, `src/climrr/synthpackets.py`,
  `scripts/litcollect/litsynth_agent.py`, `docs/PILOT_P2B_DESIGN.md`, tests.

## D-055b --- Post-checks v2.2 and the format-class corrective turn

- **Date:** 2026-11-02.
- **Status:** **decided** (COORDINATOR, 2026-11-02, after synthesis run 1). Amends D-055 and D-055a.
- **Context.** Synthesis run 1 (agent v3.1, `litsynth/run1`, 23:35 UTC): 10 of 10 `rejected_pre_review`, no leakage,
  schema or untraced-fact failure; every reason was a format failure, 7 of them a checker false positive ("one
  high-emissions scenario"). Recorded in `PILOT_P2B_DESIGN.md` section 13; superseded.
- **Decision.** (1) Number-words start at "two"; "one", "a", "an", "once", "single" are never numeric; "twice",
  "double", "triple", "-fold", "half" stay. (2) Prompt v3.2: no numeral with a decimal point and no pattern value in any
  rubric list; the fixed sentence "Exact values are not required; any statement consistent with the magnitude class
  counts."; magnitude language verbatim from `allowed_descriptors`; hedge words listed ("one study", "a single study",
  "suggests", "has been reported"). (3) When every failure reason is in the format class {`exact_value_in_graded_text`,
  untraced number-word, untraced number that an allowed descriptor states in another form, missing hedge}, one
  corrective turn lists the reasons and asks for the complete corrected JSON with facts unchanged; all checks re-run.
  Any other failure: no turn, `rejected_pre_review`. `corrective_turn_used`, `corrective_class: format` and both check
  results are recorded in `review.history`.
- **Recorded (EXECUTOR).** `synthesis_post_checks` v2.2 (`NUMBER_WORD_RE` without standalone "one"; the v2 exemption
  regex is removed as moot; `HEDGE_RE` adds "has been reported"); `benchmark_items.format_class_only`. "Another form":
  the untraced number's value equals a number the descriptors state as digits or as a number-word ("3" / "roughly
  tripling"; "half" = 0.5) --- for confirmation. "Missing hedge" covers both the flag and the word. An item that does not
  parse never gets the format turn (the parse turn of v2 is separate; both can occur). `review.history[0]` is the final
  check result and carries `first_check` (the result that triggered the turn, with the first reply's raw text); an
  unparseable or failed corrective reply keeps the first item with a `format corrective:` reason. Summary:
  `format_corrective_used`, `format_corrective_pass`. Agent v3.2 `litsynth_agent.py` SHA-256 `f5778fbf54ea44794d40086b997a504971812fe8a4481f7fedefae5f6d4b8b5e`, system prompt
  `9c79f45262b1a039e43edb46c928b6d32fa75f903eca34229d32838a734f5715`, format-corrective template `919f52cb2612c6f7544a2d62f4488231a16092376e43ebef03e4a23ca7066d20`. Run 2 writes `litsynth/run2`.
- **Affected files:** `src/climrr/benchmark_items.py`, `scripts/litcollect/litsynth_agent.py`,
  `docs/PILOT_P2B_DESIGN.md`, tests.

## D-056 --- Synthesis run 2 accepted as the pilot item set

- **Date:** 2026-11-02.
- **Status:** **decided** (COORDINATOR, 2026-11-02; work package P2b-ingest-items).
- **Context.** Synthesis run 2 (`litsynth_agent` v3.2, SHA-256 `f5778fbf54ea44794d40086b997a504971812fe8a4481f7fedefae5f6d4b8b5e`,
  system prompt `9c79f45262b1a039e43edb46c928b6d32fa75f903eca34229d32838a734f5715`, format-corrective template
  `919f52cb2612c6f7544a2d62f4488231a16092376e43ebef03e4a23ca7066d20`; Sophia vLLM `openai/gpt-oss-120b`, reasoning low,
  max_tokens 16000; source commit `1f175dac7801b3d27ca7ed1961debe88e22b4dc6`; packets v3a, manifest
  `86b02cd00f333249b91e49bca3d4ce4b40f33d1bea30bb76463875d392b8b84c`), delivered with runs 0 and 1 as
  `litsynth_runs012_evidence.tar.gz` (`00c909340bd08d61331e1eb6515da0b2bf375627b63d7491456c740949ebaac1`): `items.jsonl`
  `b0e0c60ff007ce1542c04534cdb1a89bad36aafe26d95f6cbfa5a6090c308bb8`, `summary.json`
  `8908314133ca38630d2b691e0c503f17e54c9b0b4eb5a48ad1932939fb89b0cc`. 10 items, 10 `deterministic_pass`, 0 leakage flags;
  the format-class corrective turn (D-055b) on 6 items (0001, 0002, 0006, 0008, 0009, 0010), all passing after it.
- **Decision.** Run 2 is the pilot item set. The ten items enter human review (`review.status: human_review`, D-033
  lifecycle). **Rubric and reference edits are human**, made in the item review workbook and recorded in
  `review.final_frozen`; no code rewrites an item. **The synthesis agent is frozen at v3.2 until mentor feedback.**
  Runs 0 (agent v2; number formatting) and 1 (agent v3.1; format checks) stay superseded.
- **Implementation (EXECUTOR).** `scripts/ingest_litsynth.py`, `src/climrr/litsynth_run2.py` ->
  `artifacts/benchmark/items/run2/` (`manifest.json` `c9c6bc9bc1a4f19d94e7a5e9c9514c34c9a3ad18b60dc97a11b87df2b84d60e9`):
  `items.jsonl` byte-identical to the run; `items/<item_id>.json` = the delivered record plus the lifecycle step (status,
  one `human_review` history event; both dispositions and `final_frozen` null), each validated against item schema v2
  and the consistency rules; runs 0 and 1 logs and summaries under `superseded/`; prompts and raw responses hashed, not
  copied. **`checks_reproduced: true`**: each item re-assembled by the pinned agent from its final raw response equals
  the delivered item, post-checks v2.2 on it and its v3a packet (read at the source commit) equal the recorded result,
  and for the six corrective items the first reply's check equals the recorded `first_check`. Rubric lint v1
  (`scripts/lint_item_rubrics.py`, `src/climrr/rubric_lint.py`; report only, no item edited):
  `rubric_lint_v1.json` `5b5cf722f54ad8bc7f790a6591f467f69c3cb963e6d26cec9529835e1d7d8d31`, 25 flags. Review workbook
  `artifacts/benchmark/review/P2b_items_review_v1.xlsx` (gitignored) and `P2b_items_review_v1.csv`
  (`ebcb856b21eddf02e69a2d51a32d689fe2988b1ea77130abfffc47c4c505eb73`; `scripts/build_p2b_items_review.py`,
  `src/climrr/p2b_items_review.py`); the COORDINATOR notes copied byte-identical to
  `artifacts/benchmark/review/P2b_items_coordinator_notes_v1.csv` (`1f4f72c39af8b73ed926dfe889c1784a6229afb11e7f7f7bca0e814ee1e849ea`;
  accept_with_edits 9, regenerate 1 --- 0010).
- **Recorded, for the COORDINATOR.** (1) The log records **two** recovered HTTP retries, not one: `SD2-TP1-02787` HTTP 502 and
  `SD2-TP1-00069` `RemoteDisconnected`; each turn succeeded on its second HTTP attempt. (2) `items.jsonl` is written with
  sorted keys; the per-item files keep the agent's key order, which is the order `checks.texts_traced_to_literature`
  follows, so the reproduction reads the per-item files (equal to the `items.jsonl` lines as objects). (3) The workbook's
  reviewer vocabulary (accept / accept_with_edits / reject / regenerate) is not schema v2's disposition enum (accept /
  accept_after_edit / reject / needs_revision); the package that applies Kaiyuan's pass maps it. (4) The lint's literal
  generation-constraint pattern misses two lines the COORDINATOR notes name in 0007: "Exact *numeric* values are not
  required…" and "…not listed in the allowed numbers" (a space, not `allowed_numbers`); the pattern is kept as written.
- **Affected files:** `src/climrr/litsynth_run2.py`, `src/climrr/rubric_lint.py`, `src/climrr/p2b_items_review.py`,
  `scripts/ingest_litsynth.py`, `scripts/lint_item_rubrics.py`, `scripts/build_p2b_items_review.py`,
  `tests/test_litsynth_run2.py`, `artifacts/benchmark/items/run2/`, `artifacts/benchmark/review/P2b_items_review_v1.csv`,
  `artifacts/benchmark/review/P2b_items_coordinator_notes_v1.csv`, `docs/PILOT_P2B_DESIGN.md`, `docs/PROJECT_STATE.md`,
  `docs/MENTOR_BRIEF.md`, `reports/milestones/PILOT_BENCHMARK_REPORT.md`.

## D-054a --- DR-SEED-RANK-3a: rung-7 caveat slots take scenario-naming groups first

- **Date:** 2026-11-02.
- **Status:** **decided** (COORDINATOR, 2026-11-02; work package P2b-ingest-items). Amends D-054.
- **Context.** Item 0010 (rung 7, Florida) is not a rung-7 item (COORDINATOR review: `regenerate`): its caveat slots held
  measurement caveats, its prompt never asks about scenario dependence or uncertainty, and the scenario-contrast group
  `LG-extreme_heat_v1-pattern-c2-003` (heat-wave duration under RCP8.5 vs RCP4.5) was not attached because it is typed
  `pattern`.
- **Decision.** At rung 7 the caveat slots (up to 4) are filled first by groups of **any** statement type whose member
  statements name an emissions scenario (`RCP|SSP|emissions scenario|high-emissions|moderate`), `claim_about` in
  {hazard_change_mechanism, hazard_definition_or_measurement}, ranked by the v3 order; then by caveat-type groups as
  before. The rung-7 instruction goes in the packet (`model_view.rung_instruction`), not the system prompt, so the agent
  hash is unchanged: ask how the projected change depends on the emissions scenario and what uncertainties or caveats
  apply; the reference states that RCP8.5 is one high-emissions scenario and contrasts it with a moderate scenario where
  the groups support it. Only `PK-SD2-TP1-00075` is rebuilt (packets v3b); the other nine are byte-identical.
- **Recorded (EXECUTOR), for confirmation.** (1) "Member statements" = the members the packet carries (relevant to the
  seed); over all members, "moderate" would also match "a moderate correlation" in the non-relevant member of
  `…-pattern-c1-001`. The regex is used as written (case-sensitive); case-insensitive and hyphen / singular variants give
  the same slots here. (2) A scenario-naming group takes a caveat slot **instead of** a driver or context slot (a group is
  attached once); `exclude_from_rung7` still keeps a group out of every caveat slot (it keeps its ordinary role). (3)
  Schema v2's literature `statement_type` has no `pattern`, and the frozen agent copies the packet's type into the
  item, so a scenario-slot group is carried as `statement_type: caveat` with `statement_type_run` (the run's type) and
  `scenario_slot: true`; without this, an item citing it would fail schema. (4) Version stamps: the rung-7 packet is
  `synthpackets v3b`, rank rule `DR-SEED-RANK-3a`; the other nine keep `v3a` / `DR-SEED-RANK-3` so they stay
  byte-identical; the manifest is v3b. (5) In this packet `…-pattern-c2-003` is **`single_source_supported`**: its two
  relevant members (both us_subregion "eastern United States") come from one paper, `5882914` (its run strength over all
  four members is multi). A reference sentence on the RCP4.5 contrast must be hedged.
- **Result.** Packets v3b `manifest.json` `09ca030a5e4de913b1a6efb29943c84754de796a4a3987f300e72083e7f172c7`;
  `PK-SD2-TP1-00075.json` `9ec338d64e963521d86de13a0ab6c8a40dadad9b69ad5079694abf3b685379ee` (v3a `25229d45…499f`). Caveat
  slots: `LG-extreme_heat_v1-pattern-c2-003` "heat‑wave frequency, intensity and duration are projected to increase"
  (single_source_supported in the packet), `…-caveat-c1-026` "Heat index is used as a primary exposure metric in some
  studies but not universally" (review_supported), `…-caveat-c1-024` "Heat‑index calculation is omitted for apparent
  temperatures below 80 °F, masking those grid cells" (single_source_supported). Drivers and context unchanged
  (8 / 3); excluded list unchanged.
- **Affected files:** `src/climrr/synthpackets.py` (v3b), `scripts/build_synth_packets.py` (`--expect-changed`),
  `artifacts/benchmark/synth_packets/`, `tests/test_synthpackets.py`, `tests/test_litgroups_run2.py`,
  `tests/test_litsynth_agent.py`, `docs/PILOT_P2B_DESIGN.md`.

## D-057 --- Reviewer-verified provenance correction of LS-199098498-04; entailment is a review step

- **Date:** 2026-11-03.
- **Status:** **decided** (COORDINATOR, 2026-11-03; work package "Mentor sheet v2", section A). Verification by Kaiyuan.
- **Context.** The mentor-export sentence-support check (`PILOT_BENCHMARK_REPORT.md` sections 29--30) found that
  `LS-199098498-04` ("large-scale warming, rather than changes in regional atmospheric circulation, is identified as the
  primary driver ...") carried a recorded passage, recovered by prefix anchor, that does not contain the claim ("...
  is beyond the scope of this study."). The statement passed the deterministic pre-check, which verifies that a passage
  exists in the paper, not that it entails the statement. Kaiyuan searched the stored paper JSON on Polaris
  (`sources/full_705k_v2_filtered/98/199098498.json`, 2026-11-03) and found the claim in section "late century results",
  where the paper relays Schoof et al. (2019).
- **Decision.** (1) A reviewer-verified correction is a record in `data/metadata/benchmark/provenance_corrections_v1.yaml`
  (manifest-pinned): statement and paper id, original passage and type as recorded, corrected passage verbatim and its
  type (`cited_finding`) and section key, verifier, method, reason. First record: `LS-199098498-04`. (2) Corrections are an
  overlay (`climrr.litstatements.apply_provenance_corrections`): the statements and groups files stay immutable, and the
  original passage is kept in every overlaid record. (3) The corrected passage must re-slice exactly in the paper text;
  where the paper is not on the machine, `reslice: pending_polaris` and a one-line Polaris check. (4) Items citing a
  corrected statement record `provenance_corrections_applied` in `reference_components`. (5) **For the GUIDANCE packet:**
  "pre-check verifies passage existence, not entailment; a reviewer entailment step is now part of item review."
- **Recorded (EXECUTOR).** Corrections file SHA-256 `ea981346b7fa271da1ee2ecadce125b9502cbac2caee31d74b653653c06282f1`.
  The paper is not on this machine (neither configured corpus root holds it): **`reslice: pending_polaris`**, offsets null;
  the command is in the `climrr.litstatements` docstring and in the overlay output. The original passage type was already
  `cited_finding` (evidence role `cited_candidate`), so the role does not change: `LG-extreme_heat_v1-driver-c1-008`
  stays **`multi_source_supported`** in the group file (core / cited papers 158091651, 199098498, 5838629) and in every
  packet that carries it (0003--0010); in the packets for 0004, 0005, 0006 and 0010 that rests on two cited papers
  (199098498, 5838629), and the "primary driver" claim itself is one paper relaying one cited study --- hence "one
  study, citing earlier CMIP5 work" in the v2 answers. `provenance_corrections_applied` is applied as an overlay too:
  the item files are hash-pinned by their run manifests and the items index, so they are not rewritten; the per-item
  record is `artifacts/litstatements/corrections/provenance_corrections_v1_applied.json` (items 0003--0010) and
  `p2b_mentor_v2.item_with_corrections` returns the overlaid item --- for confirmation.
- **Affected files:** `data/metadata/benchmark/provenance_corrections_v1.yaml`, `data/manifest.json`,
  `src/climrr/litstatements.py`, `src/climrr/p2b_mentor_v2.py`, `scripts/apply_provenance_corrections.py`,
  `docs/PILOT_P2B_DESIGN.md` section 15, tests.

## D-055c --- DR-DESC-1 v2: "rising from rare to common" and negligible regions

- **Date:** 2026-11-03.
- **Status:** **decided** (COORDINATOR, 2026-11-03; work package "Mentor sheet v2", section B). Amends D-055.
- **Context.** DR-DESC-1 v1 described Alabama's 105 °F days (BI-P2B-0006; 1.4 -> 45.2 days, ratio about 33) as "more than
  tripling", literally true and a large understatement; the regional item (0007) called Alaska (+0.0085 days) the
  "smallest increase".
- **Decision.** `descriptor_rules_v2.yaml`: an increase with ratio > 10 or a baseline below 2 days ->
  `magnitude_class: "rising from rare to common"`, `anchor_pair` "from about N day(s) to about M days" (N, M rounded; 1
  is "about 1 day", 0 "essentially none"). A regional contrast's region whose change rounds to 0.0 days ->
  `negligible_regions`, and `smallest` = "essentially no change: <region>". The packets are **not** rebuilt (frozen for
  the pilot); v2 descriptors serve the edited texts and the mentor sheet only.
- **Recorded (EXECUTOR).** Rules v2 SHA-256 `1e5554150b160f994009167d99f4a4afe79645cc55b26829e916c47777ce2ab7` (v1
  unchanged; with v1 rules the code reproduces every packet's `allowed_descriptors`). **0006:** "rising from rare to
  common", "from about 1 day to about 45 days" (ratio 33.5, baseline 1.4 days; v1 "more than tripling"). **0007:**
  `negligible_regions: [Alaska]`, "essentially no change: Alaska" (largest: Southeast). 0001, 0003, 0010 unchanged.
  Readings for confirmation: the v2 class takes precedence over v1's low-baseline phrase (< 1 day) and applies to an
  increase only; "rounds to 0.0" is `round(value, 1)`; several negligible regions are joined in ranking order. **Edge
  case:** "baseline < 2 days" alone also catches a small change from a small baseline (e.g. 1.5 -> 2.0 days), where
  "common" would overstate; no pilot item has one, and no guard was added.
- **Affected files:** `data/metadata/benchmark/descriptor_rules_v2.yaml`, `data/manifest.json`,
  `src/climrr/pattern_descriptors.py`, `docs/PILOT_P2B_DESIGN.md` section 15, tests.

## D-057 (closed) --- Re-slice verified on Polaris; corrected statement; corrections v1a

- **Date:** 2026-11-03.
- **Status:** **closed** (COORDINATOR, 2026-11-03; work package "Mentor sheet v3", section A). Re-slice run by Kaiyuan on
  Polaris.
- **Context.** D-057 left the corrected passage of `LS-199098498-04` at `reslice: pending_polaris` (the paper is not on
  this machine) and kept the agent's paraphrase as the statement text.
- **Decision.** Record in `data/metadata/benchmark/provenance_corrections_v1a.yaml` (v1 kept unchanged; new hash pinned):
  `reslice: exact`, `json_path: "$.late century results"`, `section_idx: 8`, `span_start: 4602`, `span_end: 5001`,
  `occurrences: 1`, `original_reslices: true`, `paper_sha256_match: true`, `verified_on: polaris, 2026-11-03, Kaiyuan`;
  `corrected_statement: "Citing Schoof et al. (2019), the paper reports that large-scale warming, rather than changes in
  regional circulation, is the primary driver of future changes in extreme heat."`, `corrected_statement_type:
  cited_finding` (overlay only; the statements file is immutable). The `*_applied.json` record lists where each overlay is
  used.
- **Recorded (EXECUTOR).** v1a SHA-256 `d56cbe5e0c4feaffd8398126953c8437416967b2fbc382d5da907e88081ebd93`. Consistency
  checked here: the span length is the corrected passage's (399 characters), and it starts one character after the
  original passage's end (4601), in the same section. The overlay takes the recorded re-slice, and on a machine holding the
  paper it would also re-slice locally and require agreement. The corrected statement replaces `statement` (packet members)
  or `proposal.statement` (statement records), the agent's text kept as `provenance_correction.original_statement`.
  **Reading for confirmation:** `corrected_statement_type: cited_finding` is a passage-type value; the statement record's
  `statement_type` (vocabulary mechanism / driver / consensus / caveat / pattern; here `driver`) is **not** changed, and
  the value is carried as `provenance_correction.corrected_statement_type`. `LG-extreme_heat_v1-driver-c1-008` stays
  `multi_source_supported` (group file and all 8 packets). Overlay record
  `artifacts/litstatements/corrections/provenance_corrections_v1a_applied.json` (the v1 record kept as built). Support
  map v3: the `conditional_on` re-slice marks are removed.
- **Affected files:** `data/metadata/benchmark/provenance_corrections_v1a.yaml`, `data/manifest.json`,
  `src/climrr/litstatements.py`, `src/climrr/p2b_mentor_v3.py`, `scripts/apply_provenance_corrections.py`, tests.

## D-058 --- Group label overrides are reviewer overlays

- **Date:** 2026-11-03.
- **Status:** **decided** (COORDINATOR, 2026-11-03; work package "Mentor sheet v3", sections A and D).
- **Context.** The agent's label of `LG-extreme_heat_v1-driver-c1-008`, "Observed increase in heat‑wave and drought
  frequency", does not describe its members (the label check had already flagged `drought`, `frequency`, `observed` as
  words not in the members); after the D-057 correction the group is about drivers of extreme heat.
- **Decision.** A reviewer may override a group's label. The override is an overlay: a `group_label_overrides` section in
  the provenance corrections file (v1a on), each with `group_id`, `label`, `agent_label` (kept) and `origin: reviewer`; the
  groups file, the packets and the item files are unchanged. First override: `LG-extreme_heat_v1-driver-c1-008` ->
  "Large-scale warming and land–atmosphere feedbacks drive increases in extreme heat". The mentor sheet shows the reviewer
  label with "(agent label: ...)" in small text after it.
- **Recorded (EXECUTOR).** Applied by `climrr.litstatements.apply_group_label_overrides` (a group whose label is neither
  the agent label nor the override is refused). Used on the mentor sheet's Paper side only (items 0003, 0006, 0007, 0010);
  the Original passages headings keep the agent label (the work package: passages unchanged), and the review workbook names
  the override on OVERVIEW only. In 0006 and 0010 the group contributes only the 199098498 statement, so the label's
  "land–atmosphere feedbacks" part rests on a member those items do not use.
- **Affected files:** `data/metadata/benchmark/provenance_corrections_v1a.yaml`, `src/climrr/litstatements.py`,
  `src/climrr/p2b_mentor_v2.py`, `src/climrr/p2b_mentor_v3.py`, `src/climrr/p2b_items_review.py`, `src/climrr/xlsxlite.py`,
  tests.

## D-059 --- Items use both sources

- **Date:** 2026-11-13 (mentor); recorded 2026-11-17.
- **Status:** **decided** (mentor 2026-11-13, point 1, relayed by Kaiyuan; COORDINATOR work package P3a, section A).
- **Context.** The pilot carried two rung-1 (pattern-only) items, BI-P2B-0001 (Georgia) and BI-P2B-0002 (Arizona); the
  2026-11-05 sheet asked whether table-only items are acceptable. The mentor: "QAs from two sources only."
- **Decision.** Rung 1 (pattern-only) items are dropped from the benchmark. BI-P2B-0001 and BI-P2B-0002 are
  `rejected_by_design (D-059)`, kept as evidence.
- **Recorded (EXECUTOR).** Item schema v2's `review.status` enum has no `rejected_by_design` value and the item files are
  immutable (pinned by the run-2 manifest and the items index), so the disposition is an overlay:
  `data/metadata/benchmark/item_design_dispositions_v1.yaml` (`3589b2c6…b6ff`, manifest-pinned), read by
  `climrr.item_dispositions.effective_status`; the two item files keep `human_review` and their SHA-256 is recorded in the
  overlay. Item seeds v3 drop rung 1 from every seed's applicable rungs. **For confirmation:** the overlay in place of a
  schema change.
- **Affected files:** `data/metadata/benchmark/item_design_dispositions_v1.yaml`, `data/manifest.json`,
  `src/climrr/item_dispositions.py`, `src/climrr/itemseeds_v3.py`, tests.

## D-060 --- Generality of question and answer text

- **Date:** 2026-11-13 (mentor); recorded 2026-11-17.
- **Status:** **decided** (mentor 2026-11-13, point 2; COORDINATOR work package P3a, sections A and B).
- **Context.** The mentor: no concrete details such as "RCP8.5" or "95 °F" in questions or answers --- general plain
  words, or omit.
- **Decision.** Graded text names no RCP label, no threshold number, no years. Scenario -> "under a high-emissions
  future"; horizon -> "by mid-century" / "by late this century"; quantity -> a plain phrase defined per family in
  `data/metadata/benchmark/plain_language_v1.yaml` (heat index: "days hot and humid enough to be dangerous" / "dangerous
  heat-index days"; FWI: "fire-weather danger" --- never fire occurrence); magnitude words from DR-DESC-1 v2 (digits allowed
  only in the coarse anchor pair, e.g. "from about 16 to about 45 days a summer" --- kept optional). Exact threshold,
  scenario, windows and values stay in provenance. One threshold per place per item set.
- **Recorded (EXECUTOR).** `plain_language_v1.yaml` (`03bca7f4…bf5f`) and DR-DESC-1 v3 `descriptor_rules_v3.yaml`
  (`fd32f4ba…47d9`), both manifest-pinned; v1 and v2 rules unchanged and still reproduce the v3 packets and the 2026-11-05
  sheet. Post-checks **v3** forbid the work package's pattern `RCP|\d{2,}\s?°?F|\b(19|20)\d{2}\b|one study|a single study`
  in the prompt, the reference texts and every rubric list (on the normalised text; the two phrases case-insensitively). The
  packets v4 render the pattern in the plain phrases and no longer allow the threshold or the window years as numbers.
  EXECUTOR readings, for confirmation: the FWI quantity has no short form other than "fire-weather danger"; an index value
  has no countable unit, so FWI patterns get no anchor pair and no day-count classes (rare to common, low baseline) --- the
  ratio classes only ("a slight increase" for both FWI sample seeds); the anchor pair's season unit is "a summer" (every
  sample pattern is summer). **"One threshold per place" is not met by the work package's own sample list:** BI-P3-0005
  and BI-P3-0006 cover all NCA5 regions at mid-century at 95 °F and 105 °F --- built as listed, reported in the packet
  manifest (`threshold_conflicts`) and in `pilot_selection_v2.yaml`, for the COORDINATOR and Kaiyuan before the run.
- **Affected files:** `data/metadata/benchmark/plain_language_v1.yaml`, `data/metadata/benchmark/descriptor_rules_v3.yaml`,
  `data/manifest.json`, `src/climrr/plain_language.py`, `src/climrr/pattern_descriptors.py`, `src/climrr/synthpackets.py`,
  `src/climrr/synthpackets_v4.py`, `src/climrr/benchmark_items.py`, `scripts/litcollect/litsynth_agent.py`, tests.

## D-061 --- Scenario is table-side provenance only

- **Date:** 2026-11-13 (mentor); recorded 2026-11-17.
- **Status:** **decided** (mentor 2026-11-13, point 3; COORDINATOR work package P3a, sections A and B).
- **Context.** The mentor: do not try to match the paper side to a specific RCP --- such details seldom appear in papers;
  focus on the matched pattern.
- **Decision.** Literature statements are attached by family, geography, direction and claim type; scenario naming is not
  required and not matched. Rung 7 is retired for now; `scenario_check` fields remain recorded.
- **Recorded (EXECUTOR).** Item seeds v3 drop rung 7 from every seed's applicable rungs; packets v4 refuse rungs other than
  3 and 4 and carry no rung instruction; DR-SEED-RANK-3a (the rung-7 scenario caveats) is not used. The group attachment
  rules (DR-SEED-RANK-3; relevance by family, direction and geography; roles by claim type) never matched scenarios and are
  unchanged. The v4 guardrail reads "A high-emissions future is one plausible future, not a forecast and not the only
  plausible future" (no RCP label). The rung-7 item BI-P2B-0010 is not carried into selection v2.
- **Affected files:** `src/climrr/itemseeds_v3.py`, `src/climrr/synthpackets_v4.py`, `scripts/litcollect/litsynth_agent.py`,
  `data/metadata/benchmark/pilot_selection_v2.yaml`, tests.

## D-062 --- Hedge wording

- **Date:** 2026-11-13 (mentor); recorded 2026-11-17.
- **Status:** **decided** (mentor 2026-11-13, point 4; COORDINATOR work package P3a, sections A and B).
- **Context.** The mentor: avoid "one study"; general wording such as "recent research shows" is acceptable.
- **Decision.** In graded text: strength >= 2 independent papers or review -> "research shows / has shown"; one paper ->
  "research suggests"; never "one study", "a single study". The strength label is unchanged in provenance and rubric
  (`single_source_supported` points stay optional).
- **Recorded (EXECUTOR).** `plain_language_v1.yaml` `hedges`; every group in a packet v4 carries its `hedge`; the
  synthesis agent v4 asks for it; post-checks v3 report a mismatch (`hedge_by_strength`: a sentence citing only
  single-source groups without "suggests", or one citing a multi-source / review group with "suggests" but no "shows") ---
  report, not failure, as the work package says; v2.2's hedge requirement for single-source sentences still fails an item
  (and "suggests" satisfies it).
- **Affected files:** `data/metadata/benchmark/plain_language_v1.yaml`, `src/climrr/benchmark_items.py`,
  `src/climrr/synthpackets_v4.py`, `scripts/litcollect/litsynth_agent.py`, tests.

## D-063 --- Readability polish step

- **Date:** 2026-11-13 (mentor); recorded 2026-11-17.
- **Status:** **decided** (mentor 2026-11-13, point 5; COORDINATOR work package P3a, section C).
- **Context.** The mentor: the current questions are hard to read; polish the wording for readability without changing
  the meaning; two linked questions with one answer is acceptable.
- **Decision.** A separate agent rewrites question and answer for readability only; the pre-polish text is kept as
  `pre_polish`; deterministic invariance checks; the human review sees both.
- **Recorded (EXECUTOR).** `scripts/litcollect/litpolish_agent.py` v1 (`901e3954…10dc`; system prompt verbatim from the work
  package, `42537289…43b9`), checks `src/climrr/polish_checks.py` v1 with the synonym list
  `data/metadata/benchmark/polish_synonyms_v1.yaml` (`8236d5eb…a549`, manifest-pinned). Per field (question, answer):
  identical sets of numbers, place / region names (states and NCA5 regions of the pinned map, "United States", "U.S.") and
  hedge words; no new source word and no new leakage or generality flag; length 0.6--1.2x; every mechanism keyword (a
  content word of a cited group's label) kept or replaced by a listed synonym. A failed rewrite leaves the text unchanged
  (`polish_rejected`). `pre_polish` lives in a `polish` event in `review.history` (schema v2 has no top-level field for it,
  and no polish review status: the status is unchanged). EXECUTOR readings, for confirmation: the synonym list and its
  stopwords (generic causal words --- "drive", "change", "effect" --- are not mechanism keywords, so "what drives it?" may
  become "why?"); sets, not counts, for numbers, places and hedges; the polish runs on `deterministic_pass` items only. Like
  the other Polaris tools it writes no run record: its `agent.log`, per-item files, `polished.jsonl` and `summary.json` are
  the run evidence (CLAUDE.md, rule change flagged for the GUIDANCE packet). The mentor sheet v2 takes a polished item when
  present and shows the pre-polish text beside it.
- **Affected files:** `scripts/litcollect/litpolish_agent.py`, `src/climrr/polish_checks.py`,
  `data/metadata/benchmark/polish_synonyms_v1.yaml`, `data/manifest.json`, `src/climrr/mentor_sheet_v2.py`,
  `scripts/build_mentor_sheet.py`, `CLAUDE.md`, tests.

## D-064 --- Working assumptions for inferred columns authorized by the data owner

- **Date:** 2026-11-13 (mentor via Kaiyuan); recorded 2026-11-17.
- **Status:** **decided** (mentor 2026-11-13, point 6; COORDINATOR work package P3a, section A).
- **Context.** The FWI-summer columns (IC-006 -- IC-010) blocked every FWI-summer pattern; `State` / `NAME` (IC-011, IC-012),
  the FWI percent-change scenario and the unweighted cell mean were standing confirmation requests. The mentor: for the
  meaning of other columns, go with our assumptions based on the table and related files; no further confirmation needed.
- **Decision.** Resolution records in `data/metadata/resolutions.yaml` with status `owner_authorized_working_assumption`
  --- defined in CLAUDE.md: the owner has directed the project to proceed on the project's documented reading without
  confirming it; it is not `verified_from_dictionary` and not `owner_confirmed`; every artifact relying on it says so --- for
  IC-006 -- IC-010 (FWI summer 189--193: seasonal FWI, RCP8.5 for 190--193, differences for 192/193), IC-012 (`State`),
  IC-011 (`NAME`), the FWI percent-change scenario (RCP8.5 assumed) and the unweighted cell-mean aggregation rule. FWI
  patterns' `acceptance_blockers` are replaced by `working_assumptions: [...]`; they become eligible. Items carry
  `working_assumptions_relied_on`.
- **Recorded (EXECUTOR).** Five records **R-004 -- R-008** (`resolutions.yaml` `d86e1cd4…869a`), each with a
  `working_assumption` block {status, covers, columns_relied_on, reading, relied_on_by: WA-FWI-SUMMER, WA-STATE-LABEL,
  WA-NAME-LABEL, WA-FWI-PCT-SCENARIO, WA-UNWEIGHTED-MEAN}. **The working assumption is not a column status:** the records
  have `effect: null` and name no columns (the validator, `dictionary.validate_working_assumption`, refuses anything else),
  so columns 2, 3 and 189--193 stay `inferred_candidate` and the M1 status machinery is untouched. The coverage report and
  the status diff were regenerated (columns identical; only the resolution metadata changed) and the table-pattern
  extraction re-run to check that the patterns, summary and examples reproduce byte-identically (they do; the doc's
  coverage hash line updated). Item seeds v3 (`04602e1b…d9a5`): 352 FWI-summer seeds replace the IC-006 -- IC-010 blocker
  with WA-FWI-SUMMER and become eligible (2,720 eligible: heat 1,316, FWI 1,404); the seed's pattern copy reads
  `acceptance_blocked: false`, keeps `acceptance_blocked_by_original`, carries `working_assumptions`; the non-blocking
  IC-012 marker is replaced by WA-STATE-LABEL; `table_patterns_v1.jsonl` unchanged. The FWI-summer reading of 192 / 193 is
  written as the project's code uses it (future minus historical, the per-cell ranges); the dictionary does not fix the sign.
  Items record the working assumptions in each table-pattern record (`working_assumptions`) and in
  `review.history[0].working_assumptions_relied_on` (schema v2 has no top-level field). `METADATA_QUESTIONS.md`: the
  FWI-summer and `State` / `NAME` questions are `closed_by_owner_direction (D-064)`; nothing was confirmed.
- **Affected files:** `data/metadata/resolutions.yaml`, `src/climrr/dictionary.py`, `artifacts/profiles/dictionary_coverage.json`,
  `artifacts/profiles/status_diff.md`, `docs/TABLE_PATTERNS_V1.md`, `src/climrr/itemseeds_v3.py`,
  `scripts/build_item_seeds_v3.py`, `artifacts/benchmark/item_seeds_v3_summary.json`, `docs/METADATA_QUESTIONS.md`,
  `CLAUDE.md`, tests.

## D-065 --- NCA5 region map recorded as the project's grouping

- **Date:** 2026-11-13 (mentor); recorded 2026-11-17.
- **Status:** **decided** (mentor 2026-11-13, point 7; COORDINATOR work package P3a, section A).
- **Context.** `nca_regions_v1.yaml` carries `source_verification: pending_kaiyuan`. The mentor: climate regions are good;
  record our grouping for future checking.
- **Decision.** `nca_regions_v1.yaml` keeps `source_verification: pending` and gains `owner_disposition:
  accepted_as_project_grouping (2026-11-13)`; every regional item references its hash.
- **Recorded (EXECUTOR).** The map is a manifest-pinned immutable object ("a change is a new version, never an edit") whose
  hash the table patterns, seeds and packets name, so the disposition is a sidecar,
  `data/metadata/geography/nca_regions_v1_disposition.yaml` (`a0c390a8…1ae9`, manifest-pinned), naming the map by its SHA-256; the map's
  bytes are unchanged. Every packet v4 names `nca_map` and `nca_regions_disposition` in `inputs_sha256`, which the
  synthesis agent copies into each item's `generation.inputs_sha256`. **For confirmation:** the sidecar in place of an
  edit.
- **Affected files:** `data/metadata/geography/nca_regions_v1_disposition.yaml`, `data/manifest.json`,
  `src/climrr/synthpackets_v4.py`, tests.

## D-053b --- Fire-arm group dispositions v1; BI-P3-0006 dropped; packets v4a; fire-weather wording

- **Date:** 2026-11-17 (COORDINATOR proposal, confirmed by Kaiyuan); recorded 2026-11-18.
- **Status:** **decided** (COORDINATOR, P3a hotfix; Kaiyuan-confirmed 2026-11-17). Amends D-053 / D-053a (extends the
  rule set to the fire arm), D-060 (sample set) and the P3a plain-language phrases.
- **Context.** Packets v4 attached 14 fire-arm groups to each FWI packet by the agent's claim tag, never human-reviewed
  (`fire_groups_unreviewed: true`); several were about fire occurrence, severity, burned area or ignition. BI-P3-0005 and
  BI-P3-0006 read the same once the graded text names no threshold (D-060).
- **Decision.** (1) Fire-arm dispositions v1, 21 groups: 10 accept, 8 relabel, 3 not_about_family, applied with the
  existing rule set (relabel changes the claim tag; not_about_family excludes from every fire packet; the no-disposition
  rule now covers the fire arm --- an undisposed fire group that would otherwise be attached is excluded and not refilled
  with another undisposed group; listed as `undisposed_candidates` for the next review round); disposed groups
  `review_state: reviewer_tagged`. (2) BI-P3-0006 dropped (duplicate question under D-060); seven items, ids kept; the
  two FWI seeds `selected_by: Kaiyuan, 2026-11-17`. (3) FWI plain phrase "fire-weather danger (how hot, dry and windy
  conditions favour fire)"; never "wildfire", "fires", "burned area" in graded text (post-checks v3, a failure); "fire"
  alone reported, not failed.
- **Recorded (EXECUTOR).** `group_dispositions_fire_v1.csv` (`94a88f5d…907a`, byte-identical to the COORDINATOR's file,
  CRLF, `kaiyuan_disposition` empty so the proposal applies), `pilot_selection_v2a.yaml`, `plain_language_v1a.yaml`, all
  manifest-pinned; v1 / v2 files kept as the evidence for packets v4. **For confirmation:** (a) the phrase went into a new
  file `plain_language_v1a.yaml`, not an edit of the pinned v1 (its storage policy: a change is a new file); `quantity`
  takes the new phrase, `quantity_short` stays "fire-weather danger"; (b) the FWI words fail in the prompt, reference
  texts and rubric **except** `rubric.disallowed_claims` and `rubric.fatal_errors`, which must be able to name the
  fire-occurrence misreading (the agent v4 prompt asks for "FWI as fire" fatal errors); hits there are reported; (c) the
  failure is not format-class (no corrective turn); (d) the polish checks (v1a) also refuse a rewrite that adds one of
  the three words; (e) the packets carry the words in `model_view.plain_language.never_write` and `checks_input.family`
  / `plain_quantity`, so the pinned agent v4 runs unchanged. Packets v4a: California 11 groups (8 drivers, 3 context),
  Minnesota 9 (6, 3); 8 undisposed fire candidates (the same 8 in both). Accepted context group
  `LG-fire_weather_v1-driver-c1-005` has the label "fire weather indices (FWI and components) predict burned area": the
  model sees "burned area" in a packet whose graded text may not use it.
- **Affected files:** `data/metadata/benchmark/group_dispositions_fire_v1.csv`, `pilot_selection_v2a.yaml`,
  `plain_language_v1a.yaml`, `data/manifest.json`, `src/climrr/synthpackets_v4.py`, `pilot_selection.py`,
  `plain_language.py`, `benchmark_items.py`, `polish_checks.py`, `scripts/build_synth_packets_v4a.py`,
  `artifacts/benchmark/synth_packets_v4a/`, tests.

## D-066 --- Descriptor forms and the rare rule (DR-DESC-1 v4)

- **Date:** 2026-11-18.
- **Status:** **decided** (COORDINATOR work package P3b, section B).
- **Context.** Synthesis run 4 (agent v4, packets v4a) copied the single v3 magnitude phrase into sentences where it did
  not fit ("increase by a slight increase", BI-P3-0008; "increase a slight increase", BI-P3-0007), wrote the tercile as
  "ranking large" / "moderate relative tercile", and called Washington's 0.04 -> 0.82 days "rising from rare to common" (the
  v3 rule: ratio > 10 or baseline < 2 days).
- **Decision.** (1) Every magnitude class lists `allowed_forms` the agent may use interchangeably; the checker accepts any
  listed form. (2) "Rising from rare to common" only when the baseline is below 2 days **and** the future at least 10
  days; below 10 days the class is "remaining rare" (forms "remain rare", "stay rare", "remaining rare"), anchor "from
  essentially none to about N day(s) a summer". (3) The tercile in forms: lower "a smaller change than in most states" /
  "among the states with the smallest changes"; middle "a change similar to most states" / "in the middle of the range
  among states"; upper "a larger change than in most states" / "among the states with the largest changes"; never "ranking
  large", "moderate relative tercile", "upper tercile" in graded text. (4) FWI: ratio classes only, with the forms; quantity
  from plain language v1a.
- **Recorded (EXECUTOR).** `data/metadata/benchmark/descriptor_rules_v4.yaml` (`dbfa8fd8…282d`, manifest-pinned; v3 kept
  for packets v4 / v4a); `pattern_descriptors.descriptors_v4` (v1 -- v3 output unchanged); packets v4b; post-checks v3.1
  fail "tercile" / "ranking small|moderate|large" and a doubled magnitude phrase in graded text (format-class). **For
  confirmation:** (a) the forms of "roughly tripling" and "more than tripling" (by analogy) and the extra forms "rise
  slightly" / "rise moderately" (polish run 1 wrote "rise slightly" for "increase slightly"); forms for "rising from rare
  to common" ("going from rare to common", "from rare to common"); (b) the remaining-rare start is rendered like the
  rare-to-common ends ("essentially none" when the baseline rounds to 0, else "about N day(s)"), so a baseline of 1.6 days
  is not "essentially none"; (c) the ratio > 10 path is dropped (a baseline >= 2 days takes a ratio class); (d) **no
  decrease class**: the work package asks for decrease forms "likewise", but no decrease threshold has been ruled and v3
  emitted none; no pilot packet has a decrease --- **escalated**; (e) `magnitude_class` keeps the class name ("a moderate
  increase", no longer "... (about half again as many)"), the forms are `magnitude_forms`; `tercile` is null and the
  comparison is `tercile_class` / `tercile_forms`.
- **Affected files:** `data/metadata/benchmark/descriptor_rules_v4.yaml`, `data/manifest.json`,
  `src/climrr/pattern_descriptors.py`, `src/climrr/synthpackets_v4.py`, `src/climrr/benchmark_items.py`,
  `scripts/build_synth_packets_v4b.py`, `artifacts/benchmark/synth_packets_v4b/`, `scripts/litcollect/litsynth_agent.py`,
  tests.

## D-067 --- Context groups are never written as drivers

- **Date:** 2026-11-18.
- **Status:** **decided** (COORDINATOR work package P3b, section C).
- **Context.** In synthesis run 4 the answers of BI-P3-0004 and 0005 listed "the fact that the heat index captures combined
  temperature-humidity stress" among the drivers of the increase; the group behind it (`…-mechanism-c1-021`) is a context
  group (claim type definition / measurement). BI-P3-0005's question asked which drivers "explain the regional contrast
  between the Southeast and Alaska", though no cited group names either region.
- **Decision.** A context group may appear only as an explanatory aside ("because the heat index combines temperature and
  humidity ..."), never in a list of drivers or causes. Post-check v3.1: a sentence tagged only with context groups must
  not contain "driven by | driver | cause | because of" in the same clause as the context phrase (`context_as_driver`, a
  failure). For a regional item, the literature sentence may not claim to explain the regional contrast unless a cited
  group names the regions: the question asks for the drivers of the increase and the ranking; the answer says the ranking
  comes from the projection and the drivers are general.
- **Recorded (EXECUTOR).** Synthesis agent v4.1 (`litsynth_agent.py`, prompt section CONTEXT GROUPS and REGIONAL
  CONTRASTS); post-checks v3.1 (`benchmark_items.readability_reasons` / `readability_reports`); packets v4b carry
  `checks_input.group_role` and `regions`. **For confirmation:** (a) "the context phrase" read as the content words of the
  cited context groups' labels (first six letters compared); clauses split at `, ; :` and spaced dashes; "drives" /
  "caused" / "causing" added to the driver words; (b) `context_as_driver` is format-class (one corrective turn); (c) two
  **reports, not failures**: a sentence of the table-pattern text or the integrated paragraph with a driver word and a
  term of a cited context group that no cited driver group shares (this is where run 4 made the error: the literature
  sentence for the context group was correct, the paragraph listed it as a driver); a sentence of the question, a
  literature sentence or the paragraph claiming to explain a contrast / ranking while a region it names (none named: the
  largest and the smallest) is named by no cited group. Both reports fire on run 4's 0004 / 0005 and on nothing else.
- **Affected files:** `scripts/litcollect/litsynth_agent.py`, `src/climrr/benchmark_items.py`,
  `src/climrr/synthpackets_v4.py`, `artifacts/benchmark/synth_packets_v4b/`, tests.

## D-068 --- Synthesis run 5 is the sample set

- **Date:** 2026-11-18.
- **Status:** **decided** (COORDINATOR, 2026-11-18; recorded in work package P3c).
- **Context.** Synthesis run 5 (`litsynth_agent` v4.1, packets v4b, source `f6f7543`) and polish run 2 (`litpolish_agent`
  v1.1, checks v2) ran on Polaris on 2026-11-19 UTC. All seven items passed post-checks v3.1, BI-P3-0007 on a second
  attempt: the first attempt was rejected ("fires" in a literature sentence, exact values in optional points) and, after
  the file was moved aside, regenerated with `--only`. Polish run 2 passed five rewrites and rejected two (0001, 0008).
- **Decision.** Run 5 is the sample set for the mentor: the seven items enter `human_review`, and the mentor sample sheet
  (2026-11-19) shows each item's display text (the polished prompt / answer where the polish passed, else the synthesis
  text). The first 0007 attempt is kept as a `superseded_attempt`, not as an item.
- **Recorded (EXECUTOR).** `artifacts/benchmark/items/run5/` and `artifacts/benchmark/polish/run2/` (manifests; post-checks
  v3.1 and polish checks v2 reproduced); `display_source` on each item's `human_review` event; the two HTTP-401 failures of
  a start before the run proper are recorded as `pre_run_auth_failures: 2`, not as item failures. **For confirmation:**
  (a) regenerating a rejected item and keeping the second draw is a selection step: at temperature 0 the second call gave a
  different text, and only the passing draw is shown; recorded as such in the manifest; (b) the display text is the item's
  `prompt` / `reference_answer.integrated` as the polish agent wrote them; the rubric and the tagged answer stay the
  synthesis run's; (c) the review flags (report only, `P3_review_flags_v1.json`) include EXECUTOR readings of the polished
  texts that polish checks v2 do not catch --- hedge scope lost in four answers, "will" in two --- for the COORDINATOR before
  any item is accepted.
- **Affected files:** `src/climrr/litsynth_run5.py`, `scripts/ingest_litsynth_run5.py`, `src/climrr/mentor_sheet_v2b.py`,
  `scripts/build_mentor_sheet.py`, `src/climrr/p3_items_review.py`, `scripts/build_p3_items_review.py`,
  `artifacts/benchmark/items/run5/`, `artifacts/benchmark/polish/run2/`, `artifacts/benchmark/review/`, tests.

## D-069 --- Scope marking of literature sentences

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR, 2026-11-23; implements the concern of the group meeting of 2026-11-23, point 1).
- **Context.** The mentor (shared with Alvi's graph--text work): in a combined question the first half is answered by the
  table (place-specific) and the second by the papers (general mechanisms); the combination makes general mechanisms look
  location-specific; too strict a mapping leaves nothing --- be careful, not strict.
- **Decision.** Each literature sentence in a reference answer opens with a scope phrase chosen by code from the best
  geography class among its cited members: `state` -> "Research on <State> shows/suggests ..."; `nca` -> "Research on the
  <Region> shows ..."; `us_subregion` / `us_national` -> "Research on the United States shows ..."; `global` / `other` /
  `unknown` -> "In general, research shows ...". If no cited group is `state` or `nca` for the item's place, the
  literature part ends with: "These are general drivers of <hazard phrase>, not findings specific to <Place>." The rubric
  never requires a place-specific mechanism; a place-specific group earns an optional point. The scope phrase is computed
  into the packet (`scope_phrase` per group) and checked (post-checks v3.2).
- **Recorded (EXECUTOR, P5a).** `src/climrr/synthpackets_v5.py`, packets v5 (`artifacts/benchmark/synth_packets_v5/`),
  `benchmark_items.scope_checks` (post-checks v3.2), `litsynth_agent.py` v5 (prompt section SCOPE). **For confirmation:**
  (a) "cited members" = the members an item's literature statement cites as `supports` (core / cited candidates and
  `review_synthesis` passages); a background member never sets the scope; (b) the member class is the relevance basis the
  packets already store (litgeo v2: state > nca_region > us_subregion > us_national > global), else its `region_class`;
  (c) the verb follows D-062 in every class ("shows" / "has shown" for a multi-source or review group, "suggests" for
  single-source), although D-069 writes only "shows" for `nca` and the U.S.; (d) a sentence citing groups of different
  scope opens with the most specific phrase (D-069's "best class"); the prompt asks for one sentence per scope and
  `mixed_scope_report` lists the exceptions (report only); (e) the closing clause is a literature entry of its own with no
  group id (exempt from "cites no group id") and also ends the integrated paragraph; it is a failure when required and
  missing, and when present although a cited group is state- or NCA-specific; (f) every integrated-paragraph sentence that
  names "research" must open with a cited scope phrase; (g) hazard phrase = the plain-language `quantity_short`; Place = the
  state, or "any one region" for a regional contrast; "the" is dropped before Alaska and Hawai'i; (h) every v3.2 failure is
  format-class (one corrective turn). **Escalation (scientific, for the COORDINATOR):** "best class" makes a group
  place-specific on a single member: in packets v5, 5 group attachments take `state` / `nca` from a minority of their
  cited members (e.g. BI-P3-0001 `driver-c1-008` -> "Research on the Southwest shows" on 1 of 3 cited members; BI-P3-0007
  `driver-c1-005` -> "Research on California shows" on 1 of 5), and "shows" then rests on papers most of which are not
  about the place --- the manifest lists them (`place_specific_class_from_minority_of_cited`). Implemented as written; not
  changed.
- **Affected files:** `src/climrr/synthpackets_v5.py`, `scripts/build_synth_packets_v5.py`, `src/climrr/benchmark_items.py`,
  `scripts/litcollect/litsynth_agent.py`, `artifacts/benchmark/synth_packets_v5/`, `tests/test_p5a.py`.

## D-070 --- LITCORPUS-03: the critical-infrastructure corpus

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR, 2026-11-23).
- **Decision.** `critical_infrastructure_judged_relevant.tar.gz`, SHA-256
  `6c6e21c2b07cfa0ef6a4098b19a0335949d3bf68a9a97d9f16b5f7904791ec76`, 750 MB, 89,497 JSON papers under
  `kept/<last two digits>/<id>.json`, same schema as the 186k set (section-keyed text + `_araiadoc_tags`); supplied by Alvi
  2026-11-23; relevance to critical infrastructure judged by JL's agentic pipeline (model-judged; criteria not available to
  us; recorded as `selection: external_model_judged`). Stored on Eagle at `climrr-litcollect/sources/critical_infrastructure_v1/`;
  never in Git. Provenance doc `docs/LITCORPUS03_PROVENANCE.md`.
- **Recorded (EXECUTOR, P5a).** The provenance doc (every figure "as supplied", none verified yet); `climrr.p5a.LITCORPUS03`;
  `scripts/litcollect/inventory_corpus.py` (the inventory to run on Polaris). **For confirmation:** (a) the hash, size and
  file count are the supplier's until Kaiyuan verifies them on Eagle; a different hash or count is an escalation; (b) if
  `_araiadoc_tags` is a string, `build_index.py` indexes it as a section and the lexicon / hazard terms can match tag text
  --- the inventory reports its type before the index is queried; (c) no `data/manifest.json` `external_corpora` entry
  until the inventory is ingested.
- **Affected files:** `docs/LITCORPUS03_PROVENANCE.md`, `src/climrr/p5a.py`, `scripts/litcollect/inventory_corpus.py`.

## D-071 --- Rung 8 opened: hazard -> infrastructure impact items

- **Date:** 2026-11-23.
- **Status:** **decided** (mentor / Alvi direction, group meeting 2026-11-23; COORDINATOR).
- **Decision.** Item type: table pattern (hazard change at place) + literature statements of type `impact` (hazard
  condition -> infrastructure asset class -> impact mechanism / outcome) + general drivers where available. The guardrail
  "hazard != exposure != risk" becomes a wording rule: the answer states the hazard change as projected, the impact pathway
  as what research shows about such conditions, and never claims a specific asset at the place will fail. Scope marking
  (D-069) applies with extra force: impact statements are almost always general.
- **Recorded (EXECUTOR, P5a).** Question form QF-08 (rung 8); the design `docs/P5_INFRA_IMPACT_DESIGN.md`. No rung-8
  packet, prompt or check yet: they need the extraction run's statements. **For confirmation:** the rung-8 wording rule is
  not yet a deterministic check (planned with the rung-8 packets).
- **Affected files:** `data/metadata/benchmark/question_forms_v1.yaml`, `docs/P5_INFRA_IMPACT_DESIGN.md`.

## D-072 --- Knowledge-graph exploration: survey first

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR; meeting point 4).
- **Decision.** A satellite literature survey and design note first (prompt issued 2026-11-23); no graph construction
  until the mentors have read it and CONTROL has ruled.
- **Recorded (EXECUTOR, P5a).** Nothing built. Status in `PROJECT_STATE.md` (satellite, in progress).

## D-073 --- Statement type `impact`

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR).
- **Decision.** Added to the extraction schema for LITCORPUS-03 runs: fields `hazard_term` (from the governed hazard
  vocabularies or the plain-language phrases), `asset_class` (from the infrastructure lexicon), `impact_mechanism` (free
  text, one clause), `impact_outcome` (free text), plus the existing passage / provenance fields. Same pre-checks
  (verbatim passage, passage type, no numeric specifics unless `specific_result`).
- **Recorded (EXECUTOR, P5a).** `litstatement_agent.py` v4 (`--arm infra_impact_v1`; the work package called it v5, but the
  tracked agent was v3, so the next version is v4), infra system prompt hashed in every record; mandatory pre-check
  `impact_fields_pass`; `infrastructure_lexicon_v1.yaml`. **For confirmation:** (a) `hazard_term` is an enum: the eight
  governed concept-map terms of the two families and the four plain-language quantity phrases, compared case-insensitively;
  the prompt tells the model to return no impact statement for a hazard outside the list ("heat wave", "extreme heat",
  "wildfire") --- strict, and protective of cautions 2 and 3 of `CLAUDE.md` (an FWI is never fire occurrence; "extreme
  heat" is not the heat index), but it will cut yield on an infrastructure corpus, whose papers mostly use those words;
  widening the list is a COORDINATOR decision, not taken here; (b) the D-073 fields are required on `impact` statements
  only; other types keep the v3 schema; (c) `asset_class` = one of the 16 CISA ids or "other".
- **Affected files:** `scripts/litcollect/litstatement_agent.py`, `data/metadata/litstatements/infrastructure_lexicon_v1.yaml`,
  `src/climrr/infra_lexicon.py`, `tests/test_p5a.py`, `tests/test_litstatement_agent.py` (v3 now from its held bytes).

## D-069a --- Scope phrase by the majority of cited members

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR, P5a hotfix work package, section A; answers the D-069 escalation of P5a).
- **Decision.** The scope phrase of a group follows the majority geography class among its **cited** members; ties ->
  general ("In general, research"). Minority place mentions become an optional clause ", including work on <State>".
  Post-checks v3.2 updated; packets v5 -> v5a.
- **Recorded (EXECUTOR, P5a hotfix).** `synthpackets_v5.build(variant="v5a")` (`majority_class`, `group_scope(rule=
  "majority")`), `scripts/build_synth_packets_v5a.py`, `artifacts/benchmark/synth_packets_v5a/` (packets v5 kept, rebuilt
  byte-identically); `benchmark_items.scope_openings` / `SCOPE_CLASS_ORDER` (post-checks v3.2, changed in place before
  any run); `litsynth_agent.py` v5.1 (SCOPE). On the seven packets: **11 group attachments change** --- the 5 minority cases
  (0001 / 0005 `driver-c1-008` -> "Research on the United States, including work on the Southwest, shows"; 0007
  `mechanism-c1-003`, `driver-c1-002`, `driver-c1-005` -> "In general, research, including work on California, shows") and
  6 others --- five 1 : 1 ties now `mixed`, "In general, research" (0001 `mechanism-c1-021` and 0007 `mechanism-c1-007`,
  both California before, now with the California clause; 0007 `driver-c1-006`, 0008 `mechanism-c1-003`, `driver-c1-006`,
  "the United States" before) and 0008 `driver-c1-005` (1 U.S. member of 4 cited: "the United States" -> "In general"; a
  U.S. minority the v5 manifest did not list, as it listed state / NCA only). BI-P3-0005 now needs the closing general
  clause (its only NCA group became `us_national`).
  **For confirmation:** (a) "majority" = plurality over the seven member classes (the class with the most cited members),
  not a strict majority over half; a tie for the most -> the new class `mixed` ("In general, research"); a group with no
  cited member is `mixed` too (v5: `unknown`; same stem); (b) the vote is over the member classes, not over the four stems
  (`us_subregion` and `us_national` vote separately; so do `global`, `other`, `unknown`); on the seven packets the two
  readings give the same result; (c) the optional clause names the cited members of a place-specific class (`state`,
  `nca`) MORE specific than the group's class --- the state for `state` members, the NCA5 region (the stem's naming rule)
  for `nca` members --- so a `state`-majority group never gets a region clause; (d) the clause sits between the stem and
  the verb ("<stem>, including work on <Place>, <verb>"); it is optional, never required, and post-checks v3.2 accept both
  openings; (e) the sentence-level rule of D-069 is unchanged (a sentence citing groups of different scope opens with the
  most specific group's phrase). **Gap made wider (report, not changed):** an integrated-paragraph sentence may open with
  one group's place phrase and go on to name mechanisms of general groups; v3.2 checks only the opening (P5a reading (h)).
- **Affected files:** `src/climrr/synthpackets_v5.py`, `scripts/build_synth_packets_v5a.py`, `src/climrr/benchmark_items.py`,
  `scripts/litcollect/litsynth_agent.py`, `artifacts/benchmark/synth_packets_v5a/`, `tests/test_p5a_hotfix.py`.

## D-070a --- Sector tags from the corpus; candidate rule DR-CAND-INFRA-2

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR, P5a hotfix work package, section C; the id D-070a is the EXECUTOR's, the work
  package gives none).
- **Context.** The LITCORPUS-03 inventory (Polaris, 2026-11-24 00:33 UTC, `inventory_corpus v1`; facts in
  `LITCORPUS03_PROVENANCE.md` §4): `_araiadoc_tags` is an object on every file, with a `critical_infrastructure` entry
  carrying `matched_groups[]`, `sectors[] {sector, subsectors[]}` and `tags[]` (CISA sector names).
- **Decision.** Parse `_araiadoc_tags.critical_infrastructure.sectors[]` into `asset_sector_tag` (list of
  `sector/subsector`, `origin: external_model (JL pipeline)`); map CISA sector names to the lexicon classes by name and
  report unmapped names. DR-CAND-INFRA-2: a paper is a candidate if (a) a section contains a hazard term (governed or
  proxy) and an asset term of the lexicon, or (b) a section contains a hazard term and the paper carries a sector tag; rank
  by number of qualifying sections, then (a) before (b); record `in_186k_set`; cap 300 per hazard family for the pilot;
  full distribution reported; `candidates.json` gives the basis per paper.
- **Recorded (EXECUTOR, P5a hotfix).** `inventory_corpus.py` v1.1 (`--tags-out`; the report's `sector_tags` with the
  mapping), `run_query.py` v4.1 (`--rule DR-CAND-INFRA-2 --proxy-lexicon --sector-tags --in-set-ids`; DR-CAND-INFRA-1
  stays the default, its code path unchanged), `climrr.infra_lexicon` (`map_sector_name`, `derive_candidates_2`,
  `verify_candidates_2`). **For confirmation:** (a) the tags reach `run_query.py` through the inventory's per-paper file,
  because `build_index.py` stores string sections only (the object is not in the index; so tag text can never match a
  lexical query --- D-070 (b) settled); each line's SHA-256 must equal the index's for that paper, else the run stops;
  (b) a sector without subsectors gives the tag `sector` alone; (c) "by name" = equal after normalisation (lowercase,
  "&" -> "and", punctuation -> space, a trailing "Sector" dropped), else a unique leading-word prefix of one CISA name
  ("Transportation" -> `transportation_systems`, "Water" -> `water_and_wastewater`); anything else unmapped (e.g. the
  pre-2013 name "Government Facilities"); the mapping annotates and reports only --- rule (b) needs a tag, not a mapped one;
  (d) a qualifying section = a section with a hazard term of the family and an asset form, or any hazard section of a
  tagged paper; basis `a` when the paper has at least one section of kind (a), else `b`; rank = (number of qualifying
  sections desc, basis a before b, paper id); so a tagged paper counts all its hazard sections, and on a corpus where
  nearly every paper is tagged the rank is close to "number of hazard sections"; (e) `in_186k_set` from
  `--in-set-ids` (the 186k index `manifest.csv`), null without it; (f) each candidate also records `hazard_relation`
  (`governed_term` when a qualifying section holds a governed term, else `broader_hazard`). The mapping of the corpus's
  actual sector names is known only when inventory v1.1 runs on Polaris; from the facts supplied, Transportation (prefix),
  Communications and Energy (exact) map.
- **Affected files:** `scripts/litcollect/inventory_corpus.py`, `scripts/litcollect/run_query.py`, `src/climrr/infra_lexicon.py`,
  `tests/test_p5a.py`, `tests/test_p5a_hotfix.py`, `docs/P5_INFRA_IMPACT_DESIGN.md`, `docs/LITCORPUS03_PROVENANCE.md`.

## D-072a --- The knowledge-graph note goes to the mentors as is

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR, 2026-11-23).
- **Decision.** The note (`docs/KG_SURVEY_AND_DESIGN_NOTE.md`, SHA-256
  `d6c00df7a356559c1bf727e8d74af9738ac615711430203f77392c38994bb871`, verbatim) goes to the mentors as is; nothing is built
  until they answer its three questions; P5 artifacts keep statement-level provenance, scope relation and support counts so
  they can load into the thin graph later.
- **Recorded (EXECUTOR, P5a hotfix).** The note copied byte-identically; `docs/REFERENCES.md` entry with its SHA-256; its
  three decisions added to `MENTOR_BRIEF.md` as questions. Nothing built. The fields D-072a names already travel with the P5
  artifacts: statement-level provenance (passage, offsets, paper hash in every statement record), scope (`scope_class`,
  `scope_phrase`, `scope_optional_clause`, `cited_by_class` per group in packets v5a), support counts (`strength_in_packet`
  and the members per group); `hazard_relation` is added per impact statement (D-073a). **For confirmation:** "scope
  relation" is read as the per-group scope class and its member counts; no pattern-to-mechanism relation type is stored yet.
- **Affected files:** `docs/KG_SURVEY_AND_DESIGN_NOTE.md`, `docs/REFERENCES.md`, `docs/MENTOR_BRIEF.md`.

## D-073a --- Hazard-proxy lexicon: broader hazard terms for infrastructure papers

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR, P5a hotfix work package, section B; **our reading**; GUIDANCE to be notified).
  Answers the D-073 (a) yield escalation of P5a.
- **Decision.** `data/metadata/litstatements/hazard_proxy_lexicon_v1.yaml` (hash pinned): heat_index <- {"extreme heat",
  "heat wave", "heat waves", "heatwave", "heatwaves", "high temperatures", "hot days", "humid heat"}, relation
  `broader_hazard`; fire_weather_index <- {"fire weather", "fire danger", "fire-weather", "wildfire", "wildfires",
  "wildland fire"}, relation `broader_hazard` (wildfire terms: wording rule "conditions that favour wildfire", never fire
  itself); each term `source: EXECUTOR (common usage)`, `authorization: our_reading`, `use: literature classification only;
  never table matching`. The extraction agent (infra arm) records `hazard_term` and `hazard_relation` in {`governed_term`,
  `broader_hazard`}; the synthesis prompt phrases broader-hazard support as "extreme heat, of which dangerous heat-index days
  are one measure" (the phrase stored per family).
- **Recorded (EXECUTOR, P5a hotfix).** The lexicon (`2da6895e232f57c9c6c254e42710002d00c6aa3a51afa2ec88c5fc03d9ab9d08`,
  `climrr.infra_lexicon.validate_proxy`); `litstatement_agent.py` v4.1 (`INFRA_PROXY_TERMS`, `hazard_relation_of`; the
  record carries `hazard_relation` and `hazard_family`); `run_query.py` v4.1 (proxy terms in DR-CAND-INFRA-2);
  `plain_language_v1b.yaml` (`60598527bf21a9dbc5a68e31cb60ec76d75b95d5ede7411181c323f56832b140`); packets v5a carry
  `plain_language.broader_hazard_phrase`; `litsynth_agent.py` v5.1 (BROADER HAZARD). **For confirmation:** (a) the phrase is
  stored in a new file `plain_language_v1b.yaml`, not in `plain_language_v1a.yaml` as the work package says: v1a is
  hash-pinned, its header says a change is a new file, and its hash is embedded in packets v4a / v4b / v5, whose rebuilds
  the tests check; (b) the fire-weather phrase is the EXECUTOR's, in the heat phrase's form: "conditions that favour
  wildfire, of which fire-weather danger is one measure"; (c) `hazard_relation` is computed by code from the term (the
  model is not asked for it); (d) a section holding "fire weather index" also matches the proxy "fire weather"; it counts
  as `governed_term`. **Escalation (for the COORDINATOR, not resolved):** the D-073a wording rule puts "wildfire" in graded
  text, but plain language v1a / v1b `never_write` and post-checks v3+ (`FWI_FORBIDDEN_RE`, a failure) forbid "wildfire" in
  a fire-weather item's graded text (P3a hotfix). An item using the fire-weather phrase would fail. Nothing trips today (no
  packet group carries `broader_hazard`); a ruling is needed before the rung-8 packets: exempt the exact phrase, or another
  phrase.
- **Affected files:** `data/metadata/litstatements/hazard_proxy_lexicon_v1.yaml`, `data/metadata/benchmark/plain_language_v1b.yaml`,
  `data/manifest.json`, `src/climrr/infra_lexicon.py`, `src/climrr/plain_language.py`, `scripts/litcollect/litstatement_agent.py`,
  `scripts/litcollect/run_query.py`, `scripts/litcollect/litsynth_agent.py`, `tests/test_p5a.py`, `tests/test_p5a_hotfix.py`.

## D-070b --- Candidate rule DR-CAND-INFRA-3: conditional "high temperatures", basis (a) only, impact first

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR, work package P5a hotfix 2). Supersedes DR-CAND-INFRA-2 (D-070a) for the pilot;
  INFRA-2 stays available and is the v2 diagnostic.
- **Context.** The v2 query (Polaris, `runs/infra_lexicon_v2`, 2026-11-24 04:30 UTC, run_query v4.1, DR-CAND-INFRA-2;
  numbers in `P5_INFRA_IMPACT_DESIGN.md` §3b): heat_index admitted 3,107, of which 3,068 proxy-only and 2,520 on "high
  temperatures" alone; 216 of 346 heat candidates rest only on "high temperatures" (e.g. a palm-oil process section with
  "electricity"); basis (b) admitted 69 candidates.
- **Decision.** (1) "high temperatures" is a conditional proxy: it qualifies a section only if the same section also holds a
  term of `climate_coterms_v1` ("climate", "climate change", "warming", "global warming", "weather", "summer", "heat
  wave(s)", "heatwave(s)", "extreme heat", "projected", "projection(s)"); marked `conditional: true` in
  `hazard_proxy_lexicon_v1` -> v1a (new file, hash pinned). (2) Basis (a) only; basis (b) papers listed in
  `basis_b_only.json`, not candidates. (3) Rank: `impact: true` (an impact term anywhere in the paper) first, then the number
  of co-occurrence sections, then governed over proxy, then doc id; cap 300 per family; a paper may be a candidate for both
  families. (4) Report per family: admitted, qualifying, candidates, governed-term papers, `impact: true`, in the 186k set,
  and the heat count after the conditional rule vs before.
- **Recorded (EXECUTOR).** `data/metadata/litstatements/hazard_proxy_lexicon_v1a.yaml`
  (`018e5e69cb5c3700dc026ed87a672c81edd6b17efe3b660a34c9b9cf6d94b5f8`; v1 unchanged; `climrr.infra_lexicon.validate_proxy_v1a`);
  `run_query.py` v4.2 (`--rule DR-CAND-INFRA-3`; the INFRA-1 / INFRA-2 outputs equal v4.1's on the test corpus; v4.1 held at
  `9890a00`, `climrr.p5a.held_bytes_hotfix2`); `climrr.infra_lexicon.derive_candidates_3` / `verify_candidates_3`.
  **For confirmation:** (a) the co-term list is stored in the v1a file (`coterm_lists.climate_coterms_v1`), with "heat
  wave(s)", "heatwave(s)", "projection(s)" written out as singular and plural (the matcher does not stem; "summers" is not
  "summer"); (b) a co-term only licenses the conditional term; "climate" etc. are never hazard terms; (c) the conditional rule
  applies per section, so a section dropped by it is neither a hazard nor a qualifying section; (d) "basis (b) papers" = tagged
  papers with at least one hazard section of the family after the conditional rule and none with an asset form; (e)
  "governed over proxy" = `hazard_relation` over the qualifying sections (`governed_term` if one holds a governed term); (f)
  "admitted before" = the v4.1 document-level count (comparable with the v2 3,107), "after" = papers with a hazard section
  after the rule; (g) `candidates.json` keeps the v4.1 shape (every `basis` a; `n_cooc_sections` = `n_qualifying_sections`)
  plus `impact` per candidate, `report` per family and `basis_b_only_sha256`; (h) INFRA-3 refuses a proxy lexicon without a
  conditional term (so v1 cannot be passed by mistake); (i) the work package's extraction command reads `candidates.json` on
  Eagle directly, not a copy pinned in the repository first (§6 of the design had planned the pinned copy).
- **Affected files:** `data/metadata/litstatements/hazard_proxy_lexicon_v1a.yaml`, `data/manifest.json`,
  `scripts/litcollect/run_query.py`, `src/climrr/infra_lexicon.py`, `src/climrr/p5a.py`, `tests/test_p5a_hotfix2.py`,
  `tests/test_p5a.py`, `tests/test_litcollect_tools.py`, `docs/P5_INFRA_IMPACT_DESIGN.md`, `CLAUDE.md`.

## D-073b --- "wildfire" only inside "conditions that favour wildfire"

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR, work package P5b, section C; cited there as D-073b, recorded here by the EXECUTOR).
  Resolves the escalation of the P5a hotfix (D-073a, report section 61).
- **Decision.** In a fire-weather item's graded text "wildfire" is written only inside the exact phrase "conditions that
  favour wildfire" (as in the broader-hazard phrase "conditions that favour wildfire, of which fire-weather danger is one
  measure"); "wildfire" anywhere else, "fires" and "burned area" stay forbidden.
- **Recorded (EXECUTOR).** `synthesis_post_checks` v3.3 (`benchmark_items.mask_wildfire_phrase`, `WILDFIRE_ALLOWED_PHRASE`):
  the exact phrase is masked before `FWI_FORBIDDEN_RE`; v3.2 and earlier are unchanged; `litsynth_agent.py` v5.2 (WILDFIRE
  section). **For confirmation:** (a) the exact British spelling only ("favor" does not qualify), as the plain-language phrase
  is written; (b) `plain_language_v1b.yaml` keeps "wildfire" in `never_write` (the file is pinned; a change is a new file):
  the prompt says the exception holds even when a packet's `must_not_use` lists "wildfire", and the rung-8 packet builder
  (P5c) should leave it out of `must_not_use`.
- **Affected files:** `src/climrr/benchmark_items.py`, `scripts/litcollect/litsynth_agent.py`, `tests/test_p5b.py`.

## D-074 --- Infra run 1 accepted as the impact-statement evidence

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR, work package P5b).
- **Context.** `litstatement_agent.py` v4.1, arm `infra_impact_v1`, Sophia `openai/gpt-oss-120b`, reasoning low, max_tokens
  6000, source commit `157e49d`, over the 572 DR-CAND-INFRA-3 candidates (`runs/infra_lexicon_v3`); delivered as
  `infra_run1_evidence.tar.gz` (`218a9a43…ad5a`).
- **Decision.** Infra run 1 is the LITCORPUS-03 impact-statement evidence for the rung-8 pilot.
- **Recorded (EXECUTOR, ingest).** Every stated fact reproduced from the delivered files (`climrr.litstatements_infra1.
  verify_source`): 572 papers, 0 errors, 0 over limit, 31 truncated; 407 statements (impact 264, driver 79, mechanism 38,
  pattern 14, caveat 5, consensus 5, background 2), 210 `deterministic_pass`, 197 rejected; 407 papers with no statement
  (165 productive); recovery exact 213 / prefix_anchor 83 / normalized 30 / not_found 81; asset classes energy 120,
  transportation 49, water 24, healthcare 21, emergency 13, other 22 (and communications 6, food 3, dams 2, commercial 2,
  transmission_systems 1, blank 1); hazard relation broader 242, governed 12, none 10 (all ten rejected; hazard terms
  outside both lexicons: "fire" x3, "fire hazard", "marine heat waves" x3, "low temperatures", "high wind loads", blank).
  The v3 candidates re-derive from `paper_hits.jsonl` (`verify_candidates_3`) and are pinned as
  `data/metadata/softqa/infra_candidates_v1.json`; both query runs (v2 diagnostic, v3) recorded in
  `artifacts/literature/litcorpus03/` (absolute Eagle paths redacted in four files, both hashes in `redactions.json`).
  Statement ids `LS3-<paper>-<nn>`; evidence roles as run 2 plus `impact_candidate: true` on the 151 passing impact
  statements; independence (D-046) over the 572 papers: one possible-duplicate title pair (571 canonical papers).
  **For confirmation:** (a) `impact_candidate` is a flag beside the evidence role, not a fifth role (so D-045 strength still
  reads the role); (b) a non-impact statement's family = the family of its `hazard_term` (the agent's lookup), else the
  paper's only candidate family (17 passing statements), else none (0); (c) the inventory's corpus-wide duplicate groups list
  only the first ten (NFKC normalisation), so independence uses the D-046 rule on the 572 papers' own hashes and titles.
- **Affected files:** `src/climrr/litstatements_infra1.py`, `scripts/ingest_litstatements_infra1.py`,
  `artifacts/litstatements/infra_run1/`, `artifacts/literature/litcorpus03/`, `data/metadata/softqa/infra_candidates_v1.json`,
  `data/manifest.json`, `.gitattributes`, `tests/test_p5b.py`.

## D-075 --- DR-SEED-INFRA-1, the impact grouping partitions and the rung-8 wording

- **Date:** 2026-11-23.
- **Status:** **decided** (COORDINATOR, work package P5b). Implemented, not run: the grouping run is next on Polaris; the
  seeds, the selection and the packets follow in P5c.
- **Decision.** (1) Grouping partitions = hazard family x asset class over the passing impact statements (classes with < 8
  statements merged into `other_assets`), plus the passing driver / mechanism statements in their own partitions by family;
  <= 40 per chunk; the grouping agent's impact prompt variant groups by the same (hazard condition -> asset -> impact
  mechanism / outcome), `claim_about` gains `hazard_impact_on_asset`, the label names the asset class and the impact; group
  records carry `impact_outcome` and `impact_mechanism`. (2) DR-SEED-INFRA-1: a rung-8 seed = (table pattern for family F at
  place P) + impact groups of F for asset class A (geography relevance place-named > US > general; general allowed under
  D-069 with the closing clause mandatory) + the family's driver groups as in rung 3; one seed per (pattern, asset class)
  with >= 1 impact group; rank by evidence strength then n_papers. (3) Pilot selection: 8 seeds, heat x {energy,
  transportation, water, healthcare}, fire weather x {energy, transportation, emergency services, communications}, each at
  the state with the largest table change among states with a place-named impact statement for that class, else
  California. (4) Rung-8 answer shape and wording (synthesis prompt v5.2, post-checks v3.3); question forms QF-08 plus two
  new forms (QF-09, QF-10).
- **Recorded (EXECUTOR).** `partitions_infra_v1.jsonl` (`0d8f3229…9b50`): 11 partitions (7 impact, 4 driver / mechanism),
  198 statements, 12 chunks; `litgroup_agent.py` v3.1 (impact template `70018280…3925`; the v3 template unchanged; v3 held at
  `157e49d`, `climrr.p5b`); `climrr.seeds_infra` (DR-SEED-INFRA-1, the selection) and `scripts/build_seeds_infra.py`;
  `litsynth_agent.py` v5.2 (prompt `0753023c…578a`; v5.1, never run, held at `157e49d`); `synthesis_post_checks` v3.3;
  `question_forms_v2.yaml` (`520aafa0…283e`). **For confirmation:** (a) the 12 passing pattern / consensus / caveat statements
  are not partitioned (the work package names impact, driver and mechanism only); (b) the agent's own `other` asset class
  goes into `other_assets` regardless of its size; (c) the grouping prompt's family phrase: "extreme heat and humid heat (of
  which the heat index is one measure)" / "fire weather and fire danger (conditions that favour wildfire)"; the model still
  sees ids and sentences only (the impact fields travel in `meta`); (d) an impact group is "of asset class A" when at least
  one of its passing members has class A (matters for the merged `other_assets` groups, from which the pilot's water,
  emergency-services and communications cells draw); (e) place-named = a member whose geography-v2 class is state and names
  P; an NCA5-region, U.S.-subregion, U.S.-national or other-state member is "US"; everything else general; (f) "largest
  table change" needs a table setting the work package does not fix: `seeds_infra.TABLE_SETTING` = the rung-3 pilot's
  (days above 95 F; summer seasonal FWI; absolute change; mid-century) --- **to confirm before P5c**; (g) "place-named impact
  statement" in the selection = a passing impact statement of the family and class whose geography-v2 class is state (today:
  heat energy California, Virginia; heat transportation Arizona; heat healthcare Arizona; fire energy Arizona, California,
  Idaho, Nevada; fire transportation California, Montana; heat water, fire emergency services and fire communications none ->
  California); (h) seeds rank by the best impact group's strength, then independent papers over the seed's impact groups;
  (i) post-checks v3.3 check the shape deterministically: a sentence citing an impact group opens with its scope phrase +
  "that", names the packet's asset-class phrase, and the broader-hazard phrase when a cited impact group rests on a broader
  hazard term (else a plain quantity phrase); asset-failure wording ("will fail", "is / are at risk", "vulnerable", "will be
  damaged") fails outside the wrong-answer lists; "this implies more exposure to" needs a cited place-named impact group;
  (j) QF-09 / QF-10 carry no horizon slot (the work package's wording has none).
- **Affected files:** `src/climrr/litgroups_infra.py`, `scripts/build_group_partitions_infra.py`,
  `artifacts/litgroups/partitions_infra_v1*.json*`, `scripts/litcollect/litgroup_agent.py`, `src/climrr/p5b.py`,
  `src/climrr/litgroups_run2.py`, `src/climrr/seeds_infra.py`, `scripts/build_seeds_infra.py`,
  `scripts/litcollect/litsynth_agent.py`, `src/climrr/benchmark_items.py`, `data/metadata/benchmark/question_forms_v2.yaml`,
  `data/manifest.json`, `tests/test_p5b.py`, `tests/test_litgroup_agent.py`, `tests/test_litgroups_run2.py`,
  `tests/test_p5a.py`, `tests/test_p5a_hotfix.py`, `docs/P5_INFRA_IMPACT_DESIGN.md`, `CLAUDE.md`.

## D-076 --- Infra grouping run 1 accepted

- **Date:** 2026-11-24.
- **Status:** **decided** (COORDINATOR, work package P5c).
- **Context.** `litgroup_agent.py` v3.1 (impact template `70018280…3925`), Sophia `openai/gpt-oss-120b`, reasoning low,
  max_tokens 16000, chunk 40, source commit `7699412`, over `partitions_infra_v1.jsonl`; delivered as
  `litgroups_infra_run1_evidence.tar.gz` (`14797dc7…9f65`).
- **Decision.** The infra grouping run 1 is the impact-group evidence for the rung-8 pilot. Its impact groups go to the
  COORDINATOR for dispositions before any synthesis run; the rung-8 seeds, selection and packets built now are provisional
  (`review_state: impact_groups_unreviewed`) and are rebuilt by the P5c-hotfix once the dispositions are applied.
- **Recorded (EXECUTOR, ingest).** Every stated fact reproduced (`climrr.litgroups_infra_run1.verify_source`): 11 partitions, 12
  chunks (8 impact_v1, 4 v3), 12 pass, 4 corrective turns, 84 groups + 59 singletons over 198 statements each exactly once;
  strength multi 20 / review 2 / single 121; group claim tags hazard_impact_on_asset 59, hazard_change_mechanism 8, definition
  1, impact_or_exposure 13, method 3. The agent's strengths equal D-046 recomputed over the infra papers. 59 of the 84 labelled
  groups have one member; 14 of the 59 hazard_impact_on_asset groups have a member of geography class state. Review list
  `artifacts/benchmark/review/P5_impact_groups_review_v1.csv` (103 records; keyword label screens: 31 of 59 labels flagged).
  Seeds `item_seeds_infra_v1.jsonl` (637); selection `pilot_selection_infra_v1.yaml` (7 of 8 cells; item ids by cell position);
  packets `synth_packets_infra_v1/` (7).
- **Escalated (not resolved).** (1) Item schema v2 (frozen) has no literature statement type `impact`: every rung-8 item citing
  an impact group would fail `schema_errors` with a non-format reason, so the synthesis run cannot pass as things stand (a new
  schema file or an agent-side mapping is a decision). (2) Cell fire weather x emergency services (BI-P5-0007) has no seed: none
  of its four passing statements is tagged hazard_impact_on_asset. (3) Of the fire-weather impact labels 23 of 30 name fire
  occurrence as the hazard (screen (i)); D-073b governs the wording, but whether such groups may stand behind an FWI item is
  the COORDINATOR's call in the dispositions.
- **For confirmation:** (a) impact groups per packet capped at 10 (the DR-SEED-RANK-3 driver cap); (b) rung-3 context groups
  not attached to a rung-8 packet (DR-SEED-INFRA-1 names driver groups); (c) the asset-class phrases; (d) the QF-09 / QF-10 slot
  fills ("projected increase"; "the number of <quantity>"); (e) "wildfire" left out of a fire-weather packet's `must_not_use`
  (D-073b (b)), the fire words added to a heat packet's; (f) an impact member naming another U.S. state scopes as `unknown`
  ("In general, research") under the v5a rule, while DR-SEED-INFRA-1 ranks it `us`; (g) the selection file is YAML, as the
  work package names it (P5b's code named a JSON file, never written).
- **Affected files:** `src/climrr/litgroups_infra_run1.py`, `scripts/ingest_litgroups_infra1.py`, `artifacts/litgroups/infra_run1/`,
  `artifacts/benchmark/review/P5_impact_groups_review_v1.csv`, `src/climrr/seeds_infra.py`, `scripts/build_seeds_infra.py`,
  `artifacts/benchmark/item_seeds_infra_v1*`, `artifacts/benchmark/pilot_selection_infra_v1.yaml`,
  `src/climrr/synthpackets_infra.py`, `scripts/build_synth_packets_infra.py`, `artifacts/benchmark/synth_packets_infra_v1/`,
  `src/climrr/mentor_sheet_alvi.py`, `scripts/build_mentor_sheet.py`, `tests/test_p5c.py`, `docs/P5_INFRA_IMPACT_DESIGN.md`.

## D-073c --- Two-hop fire wording

- **Date:** 2026-11-24.
- **Status:** **decided** (COORDINATOR, work package P5c hotfix).
- **Context.** Of the fire-weather impact groups most rest on fire occurrence (wildfire near lines, smoke on PV, wildfire on water
  infrastructure), not on fire-weather danger itself (D-076 escalation (3)). The COORDINATOR accepted 13 of them as
  `accept_two_hop` (D-078): usable behind an item only with a wording that keeps the two hops apart.
- **Decision.** A sentence resting on an `accept_two_hop` group takes the form "<scope opener> that when wildfires occur, they
  <impact> <asset class>" or "… that wildfires can <impact> <asset class>" (the heat -> ignition group: "… that extreme heat and wind
  raise the chance of ignitions near power lines"); the item's table sentence states the fire-weather change; the integrated
  paragraph contains, once, the bridge clause "fire-weather danger describes conditions that favour wildfire; it is not fire
  occurrence". A sentence citing a two-hop group without "when wildfires occur | wildfires can | raise the chance of ignition"
  fails (format class, one corrective turn). `accept` fire groups need no bridge. Into synthesis prompt v5.3 and post-checks v3.4.
- **Recorded (EXECUTOR).** `litsynth_agent.py` v5.3 (system prompt `1157f732…5ea5`; v5.2, never run, held at `a549ea9`,
  `climrr.p5c`); post-checks v3.4 (`TWO_HOP_RE`, `bridge_count`; the two phrases masked in a fire-weather item's graded text
  outside the prompt; a two-hop sentence exempt from the hazard-phrase rule).
- **For confirmation:** (a) the bridge clause is required only in fire-weather items (it names fire-weather danger); the two
  heat two-hop groups (heat -> ignition in BI-P5-0001; "heat-driven vegetation fires threaten railway corridors" in BI-P5-0002) get
  the sentence form only, and "wildfire" leaves those heat packets' `must_not_use`; (b) a two-hop sentence does not carry the
  broader-hazard phrase; (c) "raise the chance of ignition" matches "ignitions".
- **Affected files:** `scripts/litcollect/litsynth_agent.py`, `src/climrr/benchmark_items.py`, `src/climrr/synthpackets_infra.py`,
  `src/climrr/p5c.py`, `tests/test_p5c_hotfix.py`, `tests/test_p5b.py`, `docs/P5_INFRA_IMPACT_DESIGN.md` §19.

## D-077 --- Item schema v2a: literature statement type `impact`

- **Date:** 2026-11-24.
- **Status:** **decided** (COORDINATOR, work package P5c hotfix; resolves D-076 escalation (1)).
- **Decision.** `item_schema_v2a.json` = schema v2 plus the literature statement type `impact` with required `asset_class`
  (lexicon class), `impact_mechanism`, `impact_outcome`, `hazard_relation` ∈ {governed_term, broader_hazard}, `two_hop` (bool);
  `schema_version: benchmark_item_v2a`. The validator accepts both; v2 items are unchanged; rung-8 items validate against v2a.
  Hash pinned.
- **Recorded (EXECUTOR).** `deca317c…d2d8` (in `data/manifest.json`); `benchmark_items.schema_for` dispatches on
  `schema_version`; the conditional requirement is an `if` / `then`, now evaluated by `climrr.softqa._check`; v2 still refuses
  `impact`.
- **For confirmation:** the field types (strings for mechanism / outcome, the 16-class enum for `asset_class`); mechanism / outcome
  = the members' distinct values joined by "; ", the group label where the members carry none (`impact_fields_source:
  group_label`; one attached group, the relabelled heat driver group in BI-P5-0001).
- **Affected files:** `data/metadata/benchmark/item_schema_v2a.json`, `data/manifest.json`, `src/climrr/benchmark_items.py`,
  `src/climrr/softqa.py`, `scripts/litcollect/litsynth_agent.py`, `tests/test_p5c_hotfix.py`.

## D-078 --- Infra impact-group dispositions v1

- **Date:** 2026-11-24.
- **Status:** **decided** (COORDINATOR 2026-11-24, confirmed by Kaiyuan; resolves D-076 escalations (2) and (3)).
- **Decision.** `group_dispositions_infra_v1.csv` (103 rows, one per review-list record) is applied before the rung-8 seeds,
  selection and packets are rebuilt: `accept`, `accept_two_hop` (D-073c wording only), `relabel:<claim_about>`,
  `merge_with:<group_id>`, `not_about_family`, `reject`, `keep_excluded`; `asset_class_override` reassigns the class where filled;
  Kaiyuan's column overrides where filled; no-disposition groups excluded (`no_disposition`), as before. Packets carry
  `review_state: impact_groups_reviewed`.
- **Recorded (EXECUTOR).** File `9b94e028…1bef` (byte copy, CRLF; in `data/manifest.json`); `climrr.dispositions_infra`. Counts:
  accept 41, accept_two_hop 13, relabel 10 (6 into hazard_impact_on_asset, 4 into impact_or_exposure), merge_with 1, not_about_family 9,
  reject 15, keep_excluded 14; 17 overrides; Kaiyuan's column empty; 40 run records without a row excluded. 60 usable impact groups
  (13 two-hop). Seeds v1a 686, selection v1a 8 of 8 cells, packets `synth_packets_infra_v1a/` (manifest `829d80cf…5bf2`). BI-P5-0007
  filled by the relabelled standby-cost singleton; BI-P5-0004 falls back to California, general; BI-P5-0005 moves Arizona ->
  California (every place-named fire x energy group rejected); BI-P5-0006 evidence becomes `none`.
- **For confirmation:** (a) the selection's candidate states are read through the dispositions (a state counts only when a cited
  member of a usable impact group names it), which moves BI-P5-0004 and BI-P5-0005 to the California fallback; (b) a relabel into
  hazard_impact_on_asset makes a driver-partition group an impact group (two records); (c) the override `other` (not a lexicon class)
  accepted on `LG-infra_heat_index-driver-c1-005` (no pilot cell uses it).
- **Affected files:** `data/metadata/benchmark/group_dispositions_infra_v1.csv`, `src/climrr/dispositions_infra.py`,
  `src/climrr/seeds_infra.py`, `scripts/build_seeds_infra.py`, `src/climrr/synthpackets_infra.py`,
  `scripts/build_synth_packets_infra.py`, `artifacts/litgroups/infra_run1/groups_dispositioned_v1.jsonl`,
  `artifacts/litgroups/infra_run1/dispositions_v1_applied.json`, `artifacts/benchmark/item_seeds_infra_v1a*`,
  `artifacts/benchmark/pilot_selection_infra_v1a.yaml`, `artifacts/benchmark/synth_packets_infra_v1a/`, `tests/test_p5c_hotfix.py`,
  `docs/P5_INFRA_IMPACT_DESIGN.md` §18, §20.

## D-075a --- Rung-8 answer shape v2; synthesis run 1 superseded

- **Date:** 2026-11-24.
- **Status:** **decided** (COORDINATOR, work package litsynth v5.4).
- **Context.** Synthesis run 1 (Polaris `litsynth/infra_run1`, agent v5.3, packets v1a, 2026-11-24 22:56 UTC): 8 packets, 2
  deterministic_pass (BI-P5-0001, BI-P5-0003), 6 rejected_pre_review, every failure template conformance (scope opener a word off;
  a per-sentence broader-hazard phrase or asset name missing; the bridge clause written with U+2011 and a lower-case start, so
  "found 0"). The text read badly: the broader-hazard phrase up to four times, five to six driver sentences before any impact,
  "that that when wildfires occur", a garbled "this implies more exposure" sentence. Facts as relayed; the run's files are not in
  the repository. **Run 1 is superseded.**
- **Decision.** (1) Length budget: table sentence (1) + driver sentences (<= 2, by strength) + impact sentences (2 -- 3, by strength
  then place) + closing clause (1) + bridge clause for FWI items (1); nothing else; rubric unchanged in structure. (2) The
  broader-hazard phrase exactly once, in the first impact sentence; later impact sentences say "such heat" / "such conditions"; the
  asset class named once, then optionally by a stored short form. (3) Same-scope sentences merged under one opener; place-named
  sentences keep theirs; the checker verifies openers per sentence as before, the prompt asks for at most three. (4) Two-hop:
  "… that when wildfires occur, they <impact>"; the checker forbids "that that". (5) The "this implies more exposure" sentence is
  dropped for the pilot (prompt and checks). (6) Bridge clause as the second sentence, capitalised; every phrase check after Unicode
  normalisation (U+2011 / U+2010 / U+2012 -> "-", NFKC) and case-insensitive. (7) Corrective turn: format class. (8) Packets v1a
  unchanged except `answer_shape: rung8_v2` and the short-form asset names (packets v1b).
- **Recorded (EXECUTOR).** `litsynth_agent.py` v5.4 (system prompt `1a023c1e…3ade`, format corrective `a21eb42a…10e8`; v5.3, which
  ran, held at `b860658`, `climrr.p5c2`); post-checks v3.5 (`SYNTH_CHECK_VERSION_V35`, `phrase_norm`, `phrase_key`, `DOUBLE_THAT_RE`,
  `rung8_budget`, `ANSWER_SHAPE_V2`); `asset_short_forms_v1.yaml` (`de28eaa2…444d`, in `data/manifest.json`); packets
  `synth_packets_infra_v1b/` (manifest `b4cbbdb3…a3e`). The shape-v2 rules apply only to a packet with `answer_shape: rung8_v2`;
  for v1a-built items v3.5 adds normalisation and the "that that" failure to v3.4 and reports the budget without failing it.
- **For confirmation:** (a) the budget unit is the claim (a "that"-clause), so a merged sentence counts each claim; the impact
  floor is `min(2, impact groups in the packet)` (BI-P5-0007, BI-P5-0008 carry one); (b) the hazard is named in the first *direct*
  impact sentence; the broader-hazard phrase at most once in the integrated paragraph; (c) a later impact sentence must name the
  asset (full or short form); (d) the short-form table (the work package's three examples assigned to energy, transportation and
  healthcare; the other entries the EXECUTOR's); (e) "remove from checks" read as removing the allowance --- the exposure sentence
  is a format failure under shape v2; (f) the bridge clause's position is reported, not failed; (g) the bridge is still required
  only where packets v1a require it (a fire-weather item citing a two-hop group: BI-P5-0005, BI-P5-0006), not in every FWI item;
  (h) the packets' rung instruction is rewritten for shape v2 (the v1a text allowed the exposure sentence); (i) the "run-1 passes
  still pass v3.5" test is a synthetic stand-in (the owner chose to proceed without the run's files); (j) "that that" fails in
  every v3.5 item, not only rung 8.
- **Affected files:** `scripts/litcollect/litsynth_agent.py`, `src/climrr/benchmark_items.py`, `src/climrr/synthpackets_infra.py`,
  `scripts/build_synth_packets_infra.py`, `src/climrr/p5c2.py`, `data/metadata/benchmark/asset_short_forms_v1.yaml`,
  `data/manifest.json`, `artifacts/benchmark/synth_packets_infra_v1b/`, `tests/test_litsynth_v54.py`, `tests/test_p5c_hotfix.py`,
  `docs/P5_INFRA_IMPACT_DESIGN.md` §22 -- §24.

## D-079 --- Display text: polished only if post-checks pass on it

- **Date:** 2026-11-24.
- **Status:** **decided** (COORDINATOR, work package P5d).
- **Context.** D-068 showed the polished text wherever the polish passed. Polish checks v2 test invariance (numbers, places,
  hedges, descriptors), not the rung-8 rules: in polish infra run 2 three of four passing rewrites split sentences past the
  answer-shape budget or dropped the "In general," scope opener.
- **Decision.** The display text is the polished text **only if** it passes post-checks v3.5 re-run on the polished text;
  otherwise the original. `display_source` and the re-check result are recorded per item.
- **Recorded (EXECUTOR).** `litsynth_infra_run2.display_decision` / `display_text`: polished only when the polish status is
  `polished` **and** the re-check (the polished question and answer against the item's v1b packet; tagged sentences and rubric
  the run's) passes; the `human_review` event carries `display_source`, `display_recheck` (run on the rewrite whatever the polish
  status) and `display_text`. Infra run 2: BI-P5-0002 polished; 0001, 0004, 0006, 0007, 0008 original (`P5_INFRA_IMPACT_DESIGN.md`
  §26). The COORDINATOR display edits apply after this rule.
- **For confirmation:** (a) a polish-rejected rewrite is re-checked and recorded but never shown (both conditions); (b) the re-check
  replaces only the question and the integrated answer (the tagged sentences are not re-derived from the rewrite).
- **Affected files:** `src/climrr/litsynth_infra_run2.py`, `artifacts/benchmark/items/infra_run2/`, `tests/test_p5d.py`,
  `docs/P5_INFRA_IMPACT_DESIGN.md` §26.
- **P5d hotfix (COORDINATOR 2026-11-25): closing-clause wording deferred.** The display edit rewording the closing clause ("These
  are general research findings, not findings specific to <Place>.") is removed from `P5_display_edits_v1.yaml`: it failed
  post-checks v3.5 (the packets' pinned `general_clause` and the D-069 paragraph-opener rule, the new wording naming "research").
  The generated clause stays on BI-P5-0001, 0002, 0004. **The wording change is deferred to prompt v5.5:** "These are general
  findings about <hazard phrase>, not findings specific to <Place>", with the pinned clause (packets) and the opener rule
  (post-checks) updated together. The other display edits are kept; leakage v2.3 and post-checks v3.5 on all six display texts: 0
  failures (`P5_display_edits_v1_checks.json`).

## D-080 --- Infra run 2 accepted as the impact sample set

- **Date:** 2026-11-24.
- **Status:** **decided** (COORDINATOR, work package P5d).
- **Decision.** Infra synthesis run 2 (agent v5.4, packets v1b, source `bf69970`) with polish infra run 2 is the impact sample set:
  the six passing items (BI-P5-0001, 0002, 0004, 0006, 0007, 0008) enter human review and go to Alvi on the sample sheet of
  2026-11-25; BI-P5-0003 and 0005 are `rejected_pre_review` after a second attempt (`redraws: 2`) and are not redrawn again. Infra
  run 1 (v5.3, packets v1a) and its polish run are superseded evidence.
- **Recorded (EXECUTOR).** Ingest `scripts/ingest_litsynth_infra_run2.py` (tarball `1ab28929…3f7`; items.jsonl `ce23c904…4b2b`;
  polish summary `4e66b248…c0d`); all checks reproduced; the run-1 passing items pinned as the regression fixture (pass v3.5 on
  v1a, budget reported). COORDINATOR display edits `P5_display_edits_v1.yaml`: leakage v2.3 0 failures; post-checks v3.5 3
  failures, each only the reworded closing clause (0 with it put back) --- escalated (report section 72). Nothing accepted, nothing
  frozen.
- **Affected files:** `src/climrr/litsynth_infra_run2.py`, `scripts/ingest_litsynth_infra_run2.py`, `artifacts/benchmark/items/infra_run1/`,
  `artifacts/benchmark/items/infra_run2/`, `artifacts/benchmark/polish/infra_run1/`, `artifacts/benchmark/polish/infra_run2/`,
  `src/climrr/mentor_sheet_alvi.py`, `scripts/build_mentor_sheet.py`, `artifacts/benchmark/review/P5_display_edits_v1.yaml`,
  `artifacts/benchmark/review/P5_display_edits_v1_checks.json`, `artifacts/benchmark/review/ALVI_SAMPLE_ITEMS_2026-11-25.md`,
  `artifacts/benchmark/review/ALVI_SAMPLE_ITEMS_2026-11-25_notes.md`, `tests/test_p5d.py`, `tests/test_p5c.py`,
  `docs/P5_INFRA_IMPACT_DESIGN.md` §25 -- §28.

## D-081 --- Own benchmark-generation pipeline paused; joint KG-based benchmark with Alvi's group

- **Date:** 2026-12-13 (as given in work package P7a; the work package places the meeting on 2026-12-14 --- see *For
  confirmation*).
- **Status:** **decided** (owner: Kaiyuan, 2026-12-13).
- **Decision.** The project's own benchmark-generation pipeline is paused after the 2026-12-14 group meeting. The final target
  is a hazard -> infrastructure benchmark built jointly with Alvi's group using a knowledge-graph based method. The project's
  near-term role is supporting that method: paper curation now (P7a, D-082), possibly testing published KG-construction methods
  later. Items P2 to P5 remain unmerged on `work/meeting-2026-10-22` pending GUIDANCE review.
- **Recorded (EXECUTOR, P7a).** Work moves to `work/kg-paper-curation` (from `dcd884e`). Nothing about the benchmark items,
  packets or synthesis agents is changed. `docs/PROJECT_STATE.md` and `docs/MENTOR_BRIEF.md` (a placeholder line for the
  meeting, "to be confirmed by Kaiyuan").
- **For confirmation:** the decision date (2026-12-13) precedes the meeting date it refers to (2026-12-14); both recorded as
  given.
- **Affected files:** `docs/PROJECT_STATE.md`, `docs/MENTOR_BRIEF.md`.

## D-082 --- KG paper curation criteria

- **Date:** 2026-12-13.
- **Status:** **decided** (CONTROL, work package P7a).
- **Decision.** At most 50 papers from LITCORPUS-03 for Alvi's group, on four subtopics (power: equipment overheat; equipment
  failure or power outage; water / wastewater: pump failure; pump failure due to power outage), by the criteria of
  `docs/KG_PAPER_CURATION.md`: lexicon pools (core + context term per section; 300-character proximity for pump + power
  outage), deterministic quality metrics with hard cuts and a quality score, a shortlist of 40 per subtopic by
  `0.5 topical + 0.4 quality + 0.1 sector_boost`, one model pass (`openai/gpt-oss-120b`, no tuning), selection by Kaiyuan
  from the ranked sheets. Sector labels (JL's pipeline) boost only, never gate.
- **Recorded (EXECUTOR, P7a).** `data/metadata/kg_curation/topic_lexicon_v1.yaml` (the lists verbatim, plurals in separate
  `*_inflections` lists); `scripts/litcollect/curate_kg_papers.py` v1.0 (`pool`, `quality`, `shortlist`, `judge`, `rank`,
  `package`; each stage's `summary.json` is the run evidence, as for the other Polaris tools); `tests/test_curate_kg_papers.py`.
  The index stores the section text, so the proximity rule runs from the index (no fallback to the source JSON needed).
- **For confirmation:** the implementation readings (a) -- (f) of `docs/KG_PAPER_CURATION.md` §5: reference sections do not
  count for the pool; line ratios over non-empty body lines; sector-label matching by normalised name or leading-word prefix;
  final ranking per subtopic over that subtopic's shortlist only; the judge's abstract capped at 3,000 characters; replies cut
  by the 1500 output limit handled by the corrective turn, then `judge_failed`.
- **Affected files:** `data/metadata/kg_curation/topic_lexicon_v1.yaml`, `scripts/litcollect/curate_kg_papers.py`,
  `tests/test_curate_kg_papers.py`, `docs/KG_PAPER_CURATION.md`, `CLAUDE.md` (run-evidence line), `.gitattributes`.
