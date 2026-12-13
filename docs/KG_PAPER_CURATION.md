# KG paper curation (work package P7a; D-081, D-082)

**Status: tool, lexicon and tests built; Polaris run pending.** No paper has been read, opened for content or selected.

## 1. Purpose

After the group meeting of 2026-12-14 the project pauses its own benchmark-generation pipeline (D-081). The final target is a
hazard -> infrastructure benchmark built jointly with Alvi's group, whose method is knowledge-graph based. The first
contribution is a **curated set of at most 50 papers** from LITCORPUS-03 (`critical_infrastructure_v1`, 89,497 JSON files;
`docs/LITCORPUS03_PROVENANCE.md`) that Alvi's group will use to test published KG-construction methods. Nothing about the
benchmark items, packets or synthesis agents is touched.

Requirements from Alvi's group (in substance): the paper is **about** one of the subtopics (its focus, not a passing
mention); **complete** (full body, not a fragment); **minimum noise** (no unrelated content, unreadable notation, OCR garbage
or table debris); **at most 50 papers** in total.

## 2. The four subtopics

| Subtopic | Core (one must match) | Context (one must co-occur in the same section) |
| --- | --- | --- |
| `power_overheat` | overheating, thermal overload / limit / rating, hot-spot / conductor / transformer temperature, derating, cooling failure, ampacity | transformer, substation, line, conductor, generator, power plant, switchgear, cable, power grid, electricity |
| `power_failure_outage` | power outage, blackout, equipment / transformer / grid / power failure, line trip(ping), cascading failure / outage, load shedding, forced outage, loss of supply | transformer, substation, transmission, distribution, generator, power plant, power grid, electricity, utility |
| `water_pump_failure` | pump failure(s), pump(ing) / lift station failure, pump outage / breakdown / trip, pumps failed, failure of (the) pump(s) | water supply / distribution, wastewater, sewage, sewer, treatment plant, pumping / lift station, drinking water, water utility |
| `water_pump_power_outage` | pump(s), pumping station, lift station | power outage, blackout, loss of power, power failure / loss, electricity supply, backup / standby generator, backup power --- **within 300 characters** of the core term |

The exact lists are in `data/metadata/kg_curation/topic_lexicon_v1.yaml`: the work package's lists verbatim, plus plural forms
of listed terms in separate `*_inflections` lists (auditable). `water_pump_power_outage` is the ideal case for Alvi's group and
is expected to be rare; plain pump failure is acceptable. Sector labels (`_araiadoc_tags`, written by JL's pipeline: an
external model, not the paper's words) add a boost to the rank score; they are **never a gate**.

## 3. Stage design

One pass per stage, no tuning loops; counts at every stage in each stage's `summary.json`. Tool:
`scripts/litcollect/curate_kg_papers.py` v1.0; each stage writes its own directory under `--out` and refuses a non-empty one
(except `judge`, restartable).

1. **`pool`** (deterministic, from the index). DuckDB prefilters the sections that hold a core and a context term (the
   `run_query.py` v4.2 matcher: whole word, case-insensitive, no stemming, per section); Python counts the hits on the section
   text the index stores. A section **qualifies** with >= 1 core and >= 1 context hit (for `water_pump_power_outage`: a core and
   a context match at most 300 characters apart, measured as the gap between the two spans). Reference / acknowledgement
   sections and keys starting with `_` never qualify; the title is a section like any other. A paper enters the pool with one
   qualifying section; it may be in several pools. The source JSON of each pooled paper is opened (its SHA-256 checked against
   the index) for title, year and sector labels. Output `pool_<subtopic>.jsonl`.
2. **`quality`** (deterministic, from the source JSON of every paper in the union of the pools). Metrics over the body
   (every string section except references, acknowledgements and front-matter keys such as title, authors, keywords, funding,
   declarations): `body_words`, sections, abstract / introduction / conclusion present (key or a heading-like line;
   "background" counts as introduction, "summary" and "discussion" as conclusion), non-ASCII, symbol and digit ratios, short
   and duplicate line ratios, reference-leak ratio, English share (a built-in list of about 300 common words), mean sentence
   length. Hard cuts are recorded with their reasons; the row is kept. Output `quality.csv`.
3. **`shortlist`** (deterministic). Per subtopic, hard-cut papers dropped,
   `rank_score = 0.5 topical + 0.4 quality + 0.1 sector_boost`,
   `topical = min(1, n_core_hits / 5) * 0.6 + min(1, n_sections_matched / 3) * 0.4`; the top **40** per subtopic; the union
   deduplicated (`shortlist_all.csv`, a `subtopics` column).
4. **`judge`** (one model pass). `openai/gpt-oss-120b` on Sophia, reasoning effort low, max 1500 output units, sleep 2,
   restartable. Input: title, abstract (or the first 1500 characters of the first section), up to three matched sections
   (most core hits first) truncated to 2500 characters each. Strict JSON: fit 0--3 per subtopic, primary focus, paper type,
   readability 0--3, completeness impression 0--3, a one-line summary and concerns. One corrective turn, then `judge_failed`.
5. **`rank`** (deterministic). Per subtopic, the shortlisted papers sorted by the judge's fit for that subtopic, then
   readability, then quality; `final_rank_<subtopic>.csv` and `REVIEW_SHEET.md` (top 25 per subtopic).
6. **Human selection** (Kaiyuan): at most 50 papers from the review sheets into `data/metadata/kg_curation/selection_v1.yaml`
   (a list of `paper_id`, `subtopic`, optional `note`).
7. **`package`**: refuses more than 50 entries, an id not in `judged.csv`, a duplicate or an unknown subtopic; copies each
   source JSON unchanged (SHA-256 checked) into `papers/<subtopic>/`; writes `MANIFEST.csv`, `ABSTRACTS.md`, `README.md`; tars
   the folder.

## 4. Thresholds

| Hard cut | Value |
| --- | --- |
| `body_words` | < 2,500 or > 15,000 |
| `non_ascii_ratio` | > 0.02 |
| `symbol_ratio` (outside letters, digits, common punctuation, whitespace) | > 0.05 |
| `short_line_ratio` (non-empty lines with fewer than 4 words) | > 0.35 |
| `dup_line_ratio` (repeated non-empty lines) | > 0.05 |
| `ref_leak_ratio` (body lines starting `[n]` or `n. Surname, I.`, or holding `doi:` / `https://doi.org`) | > 0.03 |
| `english_ratio` | < 0.25 |
| neither introduction nor abstract | cut |

Quality score of a survivor (0--1): the equal-weight mean of six goodness values: body length (1 on 4,000--9,000 words,
falling linearly to 0 at 2,500 and 15,000), `1 - ratio / cut` for non-ASCII, symbols, short lines and reference leaks, and
section completeness (abstract, introduction, conclusion, one third each).

## 5. Implementation readings (for the COORDINATOR)

Points the work package left open, resolved as follows and open to correction:

- (a) **Reference sections do not count for the pool** (a reference list that names "power outage" would otherwise make a
  paper topical); the title does count.
- (b) **Lines** for `short_line_ratio`, `dup_line_ratio` and `ref_leak_ratio` are the non-empty lines of the body (blank lines
  would otherwise count as short lines).
- (c) **Sector boost** matches a sector name to the lexicon's label after normalisation (case, punctuation, a trailing
  "Sector"), allowing one to be a leading-word prefix of the other ("Water and Wastewater" ~ "Water and Wastewater Systems").
  The pool summary lists every sector name seen, so a mismatch is visible.
- (d) **The final ranking per subtopic covers that subtopic's shortlist only**; a paper the judge rates as fitting another
  subtopic appears in that subtopic's list only if it was shortlisted there.
- (e) **Abstract for the judge** is truncated at 3,000 characters (the work package gave no cap).
- (f) **Max output 1500** with reasoning: gpt-oss counts its reasoning against the limit; a truncated reply gets the
  corrective turn and otherwise becomes `judge_failed` (the count is in the judge summary). No re-run with a larger limit
  without a decision (one pass, no tuning).

## 6. Polaris commands

From the execution clone on Eagle checked out at the pinned commit (`docs/SOPHIA_RUNBOOK.md`); outputs under the litcollect
root, never in the clone; the ALCF credential in the environment for `judge`. Check first: `python -c "import yaml, duckdb"`.

    bash "$CLIMRR_REPO/scripts/sophia_pull_pinned.sh" <PINNED_SHA>
    export LITCOLLECT="${LITCOLLECT:-$LITCOLLECT_ROOT_POLARIS}"
    K="$LITCOLLECT/sources/critical_infrastructure_v1/kept"
    I="$LITCOLLECT/index/critical_infrastructure_v1"
    O="$LITCOLLECT/kg_curation/run1"
    T="$CLIMRR_REPO/scripts/litcollect/curate_kg_papers.py"
    PYTHONPATH="$CLIMRR_REPO/src" python "$T" pool      --source-root "$K" --index-root "$I" --out "$O"
    PYTHONPATH="$CLIMRR_REPO/src" python "$T" quality   --source-root "$K" --index-root "$I" --out "$O"
    PYTHONPATH="$CLIMRR_REPO/src" python "$T" shortlist --source-root "$K" --index-root "$I" --out "$O"
    PYTHONPATH="$CLIMRR_REPO/src" python "$T" judge     --source-root "$K" --index-root "$I" --out "$O" \
        --base-url https://inference-api.alcf.anl.gov/resource_server/sophia/vllm/v1 \
        --model openai/gpt-oss-120b --reasoning-effort low --max-tokens 1500 --sleep 2
    PYTHONPATH="$CLIMRR_REPO/src" python "$T" rank      --source-root "$K" --index-root "$I" --out "$O"

After Kaiyuan's selection is committed:

    PYTHONPATH="$CLIMRR_REPO/src" python "$T" package   --source-root "$K" --index-root "$I" --out "$O" \
        --selection "$CLIMRR_REPO/data/metadata/kg_curation/selection_v1.yaml"

Run evidence: each stage's `summary.json` (and the judge's `agent.log`, `results/`, `raw/`, `judged.jsonl`); ship back the
summaries, `shortlist_*.csv`, `judged.csv`, `final_rank_*.csv` and `REVIEW_SHEET.md`.

## 7. Results

**Pending Polaris run.**
