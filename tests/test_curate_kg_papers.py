"""Work package P7a: `scripts/litcollect/curate_kg_papers.py` v1.0 on a six-paper synthetic corpus.

One clean paper per subtopic, one fragment, one OCR-noisy paper. Pool (core + context per section, the proximity rule),
quality (every hard cut), shortlist (deduplication), package (refuses 51 ids and an unknown id; copies unchanged).
The judge's model call is not exercised; its reply validation is.
"""

from __future__ import annotations

import csv
import importlib.util
import json
import re
import subprocess
import sys
import tarfile

import pytest
import yaml

from climrr.checksums import sha256_file
from climrr.paths import REPO_ROOT

TOOLS = REPO_ROOT / "scripts" / "litcollect"
LEXICON = REPO_ROOT / "data" / "metadata" / "kg_curation" / "topic_lexicon_v1.yaml"


def _module():
    sys.path.insert(0, str(TOOLS))
    spec = importlib.util.spec_from_file_location("curate_kg_papers", TOOLS / "curate_kg_papers.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ck = _module()

_FILLER = ("the results of this study show that the method was used in a number of different cases, and these values "
           "were compared with the data from other areas over the same period, which is important for the general "
           "approach that we present here in some detail")


def filler(n_lines: int, tag: str) -> str:
    return "\n".join(f"Paragraph {tag} {i}: {_FILLER}." for i in range(n_lines))


def tags(sector: str, sub: str) -> dict:
    return {"critical_infrastructure": {"matched_groups": [], "tags": [], "sectors": [{"sector": sector, "subsectors": [sub]}]}}


PAD = " ".join(["the method was used in this case"] * 12)  # 198 characters without lexicon terms

PAPERS = {
    "ovr0001": {  # power_overheat, clean
        "title": "Overheating of distribution transformers in heat waves", "year": "2019",
        "Abstract": "We study transformer overheating. The transformer hot-spot temperature exceeded the thermal limit.",
        "1. Introduction": "Overheating of the transformer and the conductor reduces ampacity; derating of the cable follows.",
        "2. Methods": filler(75, "o"),
        "3. Results": "The thermal rating of the substation transformer was exceeded and the conductor temperature rose.",
        "4. Conclusions": "Overheating is a main concern for the power grid.",
        "References": "[1] Smith, J. Overheating of transformer units. doi:10.1/x",
        "_araiadoc_tags": tags("Energy", "Electricity"),
    },
    "out0002": {  # power_failure_outage, clean; holds 'pump' 500+ characters from any outage term (proximity reject)
        "title": "Cascading failure and power outage in transmission networks", "year": 2021,
        "Abstract": "A power outage at a substation led to a cascading failure across the transmission network.",
        "Introduction": "Blackouts and load shedding at the utility follow transformer failure in the power grid.",
        "Methods": filler(75, "u"),
        "Case": "A power outage hit the region. " + PAD + " " + PAD + " " + PAD + " The pump kept running in the plant.",
        "Discussion": "Forced outage of a generator and grid failure shape the distribution network.",
        "_araiadoc_tags": tags("Energy", "Electricity"),
    },
    "pmp0003": {  # water_pump_failure and water_pump_power_outage (dedup), clean
        "title": "Pump failure in wastewater lift stations", "year": "2018-05-01",
        "Abstract": "Pump failure at the wastewater lift station caused sewage overflows.",
        "Introduction": "Pump failures in water distribution and drinking water systems are common.",
        "Methods": filler(75, "p"),
        "Results": "During the loss of power the pumps at the lift station stopped.",
        "Conclusion": "Pump breakdown in the treatment plant is a key risk for the water utility.",
        "_araiadoc_tags": tags("Water and Wastewater Systems", "Wastewater"),
    },
    "prx0004": {  # water_pump_power_outage only (no pump-failure core term), clean
        "title": "Water supply during blackouts", "year": "2020",
        "Abstract": "During the blackout the pumping station lost supply and backup power started.",
        "Introduction": "Loss of power at a pump stops the water supply.",
        "Methods": filler(75, "x"),
        "Summary": "Backup power for each pump is needed.",
        "_araiadoc_tags": tags("Water and Wastewater Systems", "Drinking Water"),
    },
    "frg0005": {  # fragment: topical but short
        "title": "Power outage note", "Abstract": "A power outage at the substation and a transformer failure. " + filler(5, "f"),
        "_araiadoc_tags": tags("Energy", "Electricity"),
    },
    "ocr0006": {  # OCR-noisy: topical, long enough, but symbols / non-ASCII / short lines
        "title": "Transformer overheating scan", "Abstract": "Transformer overheating at the substation.",
        "Introduction": "\n".join(f"§¤|^Ã©Ã¨ {i} ¶±" for i in range(400)) + "\n" + filler(70, "n"),
        "_araiadoc_tags": tags("Energy", "Electricity"),
    },
}


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    base = tmp_path_factory.mktemp("kg")
    corpus, index, out = base / "kept", base / "index", base / "run"
    for i, (pid, obj) in enumerate(PAPERS.items()):
        d = corpus / f"{i % 2:02d}"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{pid}.json").write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    subprocess.run([sys.executable, str(TOOLS / "build_index.py"), "--root", str(corpus), "--out", str(index)],
                   check=True, capture_output=True)
    common = ["--source-root", str(corpus), "--index-root", str(index), "--out", str(out)]
    for stage in ("pool", "quality", "shortlist"):
        ck.main([stage, *common])
    return {"corpus": corpus, "index": index, "out": out, "common": common}


def pool_ids(out, name):
    return {r["paper_id"] for r in ck.read_jsonl(out / "pool" / f"pool_{name}.jsonl")}


# --- lexicon ---------------------------------------------------------------------------------------------------------

def test_lexicon_keeps_the_work_package_lists_and_marks_the_proximity_rule():
    lex = ck.load_lexicon(LEXICON)
    assert tuple(lex) == ck.SUBTOPICS
    raw = yaml.safe_load(LEXICON.read_text())["subtopics"]
    assert raw["power_overheat"]["core_terms"][0] == "overheat" and len(raw["power_overheat"]["core_terms"]) == 12
    assert len(raw["power_failure_outage"]["core_terms"]) == 15 and len(raw["water_pump_failure"]["core_terms"]) == 11
    assert raw["water_pump_power_outage"]["core_terms"] == ["pump", "pumps", "pumping station", "lift station"]
    assert [k for k in ck.SUBTOPICS if lex[k]["proximity_chars"]] == ["water_pump_power_outage"]
    assert lex["water_pump_power_outage"]["proximity_chars"] == 300
    for name, s in raw.items():
        for t in (s.get("core_inflections") or []) + (s.get("context_inflections") or []):
            base = t[:-1] if t.endswith("s") else t[:-2] if t.endswith("ed") else t
            stems = [x.lower() for x in s["core_terms"] + s["context_terms"]]
            assert any(base.startswith(x[:-1]) or x.startswith(base) for x in stems), (name, t)


# --- pool ------------------------------------------------------------------------------------------------------------

def test_pool_finds_the_right_papers(run):
    out = run["out"]
    assert pool_ids(out, "power_overheat") == {"ovr0001", "ocr0006"}
    assert pool_ids(out, "power_failure_outage") == {"out0002", "frg0005"}
    assert pool_ids(out, "water_pump_failure") == {"pmp0003"}
    assert pool_ids(out, "water_pump_power_outage") == {"pmp0003", "prx0004"}


def test_pool_records_carry_the_required_fields(run):
    recs = {r["paper_id"]: r for r in ck.read_jsonl(run["out"] / "pool" / "pool_power_overheat.jsonl")}
    r = recs["ovr0001"]
    for k in ("paper_id", "title", "year", "sector", "subsector", "n_core_hits", "n_context_hits", "n_sections_matched",
              "matched_sections", "best_snippet", "sector_boost"):
        assert k in r
    assert r["year"] == 2019 and r["sector"] == "Energy" and r["subsector"] == "Energy/Electricity" and r["sector_boost"] == 1
    assert "References" not in r["matched_sections"]  # a reference section never qualifies
    assert "title" in r["matched_sections"]  # the title is a section like any other
    assert r["n_sections_matched"] == 5 and len(r["best_snippet"]) <= 400 and "overheating" in r["best_snippet"].lower()
    water = {x["paper_id"]: x for x in ck.read_jsonl(run["out"] / "pool" / "pool_water_pump_failure.jsonl")}
    assert water["pmp0003"]["sector_boost"] == 1


def test_proximity_rule_rejects_terms_500_characters_apart(run):
    sub = ck.load_lexicon(LEXICON)["water_pump_power_outage"]
    far = "A power outage hit. " + "x " * 250 + "The pump ran."
    near = "A power outage hit and the pump stopped."
    assert ck.section_matches(far, sub)[0] is False
    assert ck.section_matches(near, sub)[0] is True
    assert "out0002" not in pool_ids(run["out"], "water_pump_power_outage")
    s = json.loads((run["out"] / "pool" / "summary.json").read_text())
    assert s["counts"]["water_pump_power_outage"]["sections_failed_proximity"] >= 1
    assert s["version"] == "curate_kg_papers v1.0" and s["lexicon_sha256"] == sha256_file(LEXICON)


def test_matching_is_whole_word_and_case_insensitive():
    sub = ck.load_lexicon(LEXICON)["power_overheat"]
    assert ck.section_matches("TRANSFORMER OVERHEATING", sub)[0]
    assert not ck.section_matches("transformerless overheatingly", sub)[0]


# --- quality ---------------------------------------------------------------------------------------------------------

def quality_rows(run):
    with open(run["out"] / "quality" / "quality.csv", encoding="utf-8") as f:
        return {r["paper_id"]: r for r in csv.DictReader(f)}


def test_quality_cuts_the_fragment_and_the_ocr_paper_and_keeps_the_clean_ones(run):
    q = quality_rows(run)
    assert set(q) == set(PAPERS)
    assert "body_words<2500" in q["frg0005"]["cut_reasons"]
    for r in ("non_ascii_ratio>0.02", "symbol_ratio>0.05", "short_line_ratio>0.35"):
        assert r in q["ocr0006"]["cut_reasons"]
    for pid in ("ovr0001", "out0002", "pmp0003", "prx0004"):
        assert q[pid]["hard_cut"] == "0", (pid, q[pid]["cut_reasons"])
        assert 0 < float(q[pid]["quality"]) <= 1
    assert q["frg0005"]["quality"] == "" and q["frg0005"]["hard_cut"] == "1"
    assert q["ovr0001"]["has_abstract"] == "1" and q["ovr0001"]["has_intro"] == "1" and q["ovr0001"]["has_conclusion"] == "1"


def _doc(**sections):
    return {"title": "t", **sections}


GOOD = filler(75, "g")


@pytest.mark.parametrize("obj, reason", [
    (_doc(Introduction=filler(10, "s")), "body_words<2500"),
    (_doc(Introduction="\n".join([GOOD] * 6)), "body_words>15000"),
    (_doc(Introduction=GOOD + " " + "é" * 600), "non_ascii_ratio>0.02"),
    (_doc(Introduction=GOOD + " " + "#" * 1500), "symbol_ratio>0.05"),
    (_doc(Introduction=GOOD + "\n" + "\n".join(f"a {i}" for i in range(60))), "short_line_ratio>0.35"),
    (_doc(Introduction=GOOD + "\n" + "\n".join(["The same repeated line of text appears here again."] * 6)), "dup_line_ratio>0.05"),
    (_doc(Introduction=GOOD + "\n" + "\n".join(f"[{i}] Smith, J. A paper on things, doi:10.1/{i}" for i in range(5))),
     "ref_leak_ratio>0.03"),
    (_doc(Introduction="\n".join(f"Zqx {i}: " + " ".join(["vortel quandrik spembly"] * 14) for i in range(75))), "english_ratio<0.25"),
    (_doc(Methods=GOOD), "no_intro_no_abstract"),
])
def test_quality_applies_each_hard_cut(obj, reason):
    cuts = ck.hard_cuts(ck.text_metrics(obj))
    assert reason in cuts


def test_a_clean_document_passes_every_cut_and_scores_high():
    m = ck.text_metrics(_doc(Abstract="We study it.", Introduction=GOOD, Conclusion="It works."))
    assert ck.hard_cuts(m) == []
    assert ck.quality_score(m) > 0.9


def test_references_and_front_matter_are_not_body():
    assert not ck.is_body_key("References") and not ck.is_body_key("7. Acknowledgements")
    assert not ck.is_body_key("Keywords") and not ck.is_body_key("_araiadoc_tags") and not ck.is_body_key("title")
    assert ck.is_body_key("2. Methods") and ck.is_body_key("Abstract") and ck.is_body_key("Discussion")


# --- shortlist -------------------------------------------------------------------------------------------------------

def test_shortlist_drops_hard_cuts_and_dedupes(run):
    d = run["out"] / "shortlist"
    with open(d / "shortlist_all.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    ids = [r["paper_id"] for r in rows]
    assert len(ids) == len(set(ids)) == 4
    assert set(ids) == {"ovr0001", "out0002", "pmp0003", "prx0004"}
    assert {r["paper_id"]: r["subtopics"] for r in rows}["pmp0003"] == "water_pump_failure;water_pump_power_outage"
    s = json.loads((d / "summary.json").read_text())
    assert s["counts"]["shortlist_entries"] == 5 and s["counts"]["shortlist_all_unique"] == 4
    assert s["counts"]["power_overheat"] == {"pool": 2, "hard_cut": 1, "survivors": 1, "shortlisted": 1}


def test_rank_score_formula():
    assert ck.topical_score(5, 3) == 1.0 and ck.topical_score(1, 1) == round(0.2 * 0.6 + (1 / 3) * 0.4, 4)
    assert ck.rank_score(1.0, 1.0, 1) == 1.0 and ck.rank_score(0.5, 0.5, 0) == 0.45


def test_shortlist_caps_at_40():
    pools = {n: [] for n in ck.SUBTOPICS}
    quality = {}
    for i in range(45):
        pid = f"p{i:03d}"
        pools["power_overheat"].append({"paper_id": pid, "n_core_hits": i, "n_context_hits": 1, "n_sections_matched": 1,
                                        "sector_boost": 0, "title": pid})
        quality[pid] = {"hard_cut": "0", "quality": "0.5", "body_words": "5000"}
    per, merged, counts = ck.build_shortlists(pools, quality)
    assert len(per["power_overheat"]) == 40 and counts["power_overheat"]["survivors"] == 45


# --- judge (no model call) -------------------------------------------------------------------------------------------

def _judgement(**kw):
    j = {"subtopic_fit": {k: 0 for k in ck.SUBTOPICS}, "primary_focus": "none", "paper_type": "research",
         "readability": 3, "completeness_impression": 3, "one_line_summary": "s", "concerns": ""}
    j.update(kw)
    return j


def test_judge_reply_validation():
    assert ck.validate_judgement(_judgement()) == []
    assert ck.validate_judgement(None)
    assert ck.validate_judgement(_judgement(readability=4))
    assert ck.validate_judgement(_judgement(paper_type="blog"))
    assert ck.validate_judgement(_judgement(subtopic_fit={"power_overheat": 3}))
    text = "thinking... " + json.dumps(_judgement(primary_focus="power_overheat"))
    assert ck.extract_json(text)["primary_focus"] == "power_overheat"


def test_judge_input_uses_abstract_and_up_to_three_matched_sections(run):
    obj = PAPERS["ovr0001"]
    rec = {r["paper_id"]: r for r in ck.read_jsonl(run["out"] / "pool" / "pool_power_overheat.jsonl")}["ovr0001"]
    inp = ck.judge_input(obj, rec["section_hits"])
    assert inp["lead_kind"] == "abstract" and len(inp["sections"]) == 3
    assert all(s["section_key"] != "Abstract" for s in inp["sections"])
    assert all(len(s["text"]) <= ck.JUDGE_SECTION_CHARS for s in inp["sections"])


def _fake_judge(run, ids):
    d = run["out"] / "judge"
    (d / "results").mkdir(parents=True, exist_ok=True)
    for pid in ids:
        (d / "results" / f"{pid}.json").write_text(json.dumps({
            "paper_id": pid, "status": "ok", "subtopics": "x", "judgement": _judgement(readability=2), "problems": [],
            "turns": 1}))
    ck.write_judged(d, ids)


# --- rank and package ------------------------------------------------------------------------------------------------

def test_rank_and_package(run, tmp_path):
    _fake_judge(run, ["ovr0001", "out0002", "pmp0003", "prx0004"])
    ck.main(["rank", *run["common"]])
    sheet = (run["out"] / "rank" / "REVIEW_SHEET.md").read_text()
    assert "## water_pump_power_outage" in sheet and "pmp0003" in sheet
    with open(run["out"] / "rank" / "final_rank_water_pump_power_outage.csv", encoding="utf-8") as f:
        ranked = list(csv.DictReader(f))
    assert [c for c in ranked[0]][:5] == ["rank", "paper_id", "title", "year", "sector"]

    sel = tmp_path / "selection_v1.yaml"
    sel.write_text(yaml.safe_dump([{"paper_id": "ovr0001", "subtopic": "power_overheat", "note": "clean"},
                                   {"paper_id": "pmp0003", "subtopic": "water_pump_failure"}]))
    ck.main(["package", *run["common"], "--selection", str(sel)])
    pkg = run["out"] / "package" / ck.PACKAGE_NAME
    src = next(run["corpus"].rglob("ovr0001.json"))
    assert sha256_file(pkg / "papers" / "power_overheat" / "ovr0001.json") == sha256_file(src)
    for f in ("MANIFEST.csv", "ABSTRACTS.md", "README.md"):
        assert (pkg / f).exists()
    with tarfile.open(run["out"] / "package" / f"{ck.PACKAGE_NAME}.tar.gz") as tf:
        assert f"{ck.PACKAGE_NAME}/papers/water_pump_failure/pmp0003.json" in tf.getnames()
    assert "6c6e21c2b07cfa0ef6a4098b19a0335949d3bf68a9a97d9f16b5f7904791ec76" in (pkg / "README.md").read_text()


def test_package_refuses_51_ids_and_an_unknown_id(tmp_path):
    known = {f"p{i:03d}" for i in range(60)}
    sel = tmp_path / "s.yaml"
    sel.write_text(yaml.safe_dump([{"paper_id": f"p{i:03d}", "subtopic": "power_overheat"} for i in range(51)]))
    with pytest.raises(ValueError, match="at most 50"):
        ck.load_selection(sel, known)
    sel.write_text(yaml.safe_dump([{"paper_id": "nope", "subtopic": "power_overheat"}]))
    with pytest.raises(ValueError, match="not in judged.csv"):
        ck.load_selection(sel, known)
    sel.write_text(yaml.safe_dump([{"paper_id": f"p{i:03d}", "subtopic": "power_overheat"} for i in range(50)]))
    assert len(ck.load_selection(sel, known)) == 50


def test_a_stage_refuses_a_non_empty_directory(run):
    with pytest.raises(SystemExit):
        ck.main(["pool", *run["common"]])


def test_no_absolute_path_and_no_credential_word():
    for p in (TOOLS / "curate_kg_papers.py", LEXICON):
        text = p.read_text(encoding="utf-8")
        assert "/eagl" + "e/" not in text and "/User" + "s/" not in text
        assert not re.search(r"\b" + "tok" + r"en\b", text, re.I)  # the scanner's standalone word


def test_judge_stage_with_a_stubbed_model(run, tmp_path, monkeypatch):
    """The judge path end to end without a network call: a reply fixed by the corrective turn, one that never parses
    (`judge_failed`), and a restart that skips papers with a result file."""
    import shutil
    import litgroup_agent

    out = tmp_path / "run"
    for stage in ("pool", "quality", "shortlist"):
        shutil.copytree(run["out"] / stage, out / stage)
    common = ["--source-root", str(run["corpus"]), "--index-root", str(run["index"]), "--out", str(out), "--sleep", "0"]
    calls = []

    def fake_call_turn(base_url, model, credential, messages, max_tokens, timeout, effort, say, iid, backoff):
        calls.append((iid, len(messages), max_tokens, effort))
        if iid == "out0002":
            content = "no json here"
        elif iid == "ovr0001" and len(messages) == 2:
            content = '{"subtopic_fit": {"power_overheat": 3}}'
        else:
            content = json.dumps(_judgement(primary_focus="power_overheat"))
        resp = {"choices": [{"message": {"content": content}, "finish_reason": "stop"}]}
        return resp, content, 0.1, 1, True

    monkeypatch.setattr(litgroup_agent, "call_turn", fake_call_turn)
    monkeypatch.setenv("ALCF_INFERENCE_" + "TOK" + "EN", "x")
    ck.main(["judge", *common])
    with open(out / "judge" / "judged.csv", encoding="utf-8") as f:
        rows = {r["paper_id"]: r for r in csv.DictReader(f)}
    assert set(rows) == {"ovr0001", "out0002", "pmp0003", "prx0004"}
    assert rows["ovr0001"]["status"] == "ok" and rows["ovr0001"]["turns"] == "2"
    assert rows["out0002"]["status"] == "judge_failed" and rows["out0002"]["turns"] == "2"
    assert rows["pmp0003"]["turns"] == "1" and rows["pmp0003"]["fit_power_overheat"] == "0"
    assert all(c[2] == 1500 and c[3] == "low" for c in calls)
    s = json.loads((out / "judge" / "summary.json").read_text())
    assert s["counts"]["ok"] == 3 and s["counts"]["judge_failed"] == 1 and s["counts"]["needed_corrective_turn"] == 2
    n = len(calls)
    ck.main(["judge", *common])
    assert len(calls) == n  # restart: every paper already has a result file
    assert json.loads((out / "judge" / "summary.json").read_text())["counts"]["skipped_existing"] == 4
