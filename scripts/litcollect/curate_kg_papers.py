#!/usr/bin/env python3
"""KG paper curation v1.0 (work package P7a; D-081, D-082): at most 50 papers of LITCORPUS-03 for Alvi's group.

Four subtopics (`data/metadata/kg_curation/topic_lexicon_v1.yaml`): power_overheat, power_failure_outage,
water_pump_failure, water_pump_power_outage. One pass per stage, no tuning loops. Stages (subcommands), each writing its
own directory under `--out` (refused when it already holds files, except `judge`, which is restartable) with a
`summary.json` (counts, script version, lexicon SHA-256, the index's content identity):

  pool       <out>/pool/       pool_<subtopic>.jsonl. From the build_index.py index (`--index-root`): DuckDB prefilters
                               the sections holding a core AND a context term of the subtopic (the run_query.py v4.2
                               matcher: `regexp_matches(text, '\\b' || term || '\\b', 'i')`); Python (`re`, IGNORECASE |
                               ASCII, the same pattern) then counts the hits on the section text the index stores. A
                               section QUALIFIES when it holds >= 1 core and >= 1 context hit (water_pump_power_outage:
                               a core and a context match at most `proximity_chars` = 300 characters apart, the gap
                               between the two spans). Reference / acknowledgement keys and keys starting with '_' never
                               qualify. A paper enters the pool with >= 1 qualifying section; it may be in several pools.
                               The source JSON of each pooled paper is opened (SHA-256 checked against the index) for the
                               title, the year and the sector labels (`_araiadoc_tags`, JL's pipeline: a boost, never a
                               gate).
  quality    <out>/quality/    quality.csv: text metrics from the source JSON of every paper in the union of the pools,
                               hard cuts (recorded with their reasons, never deleted) and a 0--1 quality score.
  shortlist  <out>/shortlist/  shortlist_<subtopic>.csv (top 40 of rank_score = 0.5 topical + 0.4 quality + 0.1 boost,
                               hard-cut papers dropped), shortlist_all.csv (deduplicated, `subtopics`).
  judge      <out>/judge/      one model pass over shortlist_all.csv (strict JSON; one corrective turn, then
                               `judge_failed`); results/<paper_id>.json, judged.jsonl, judged.csv. Restartable.
  rank       <out>/rank/       final_rank_<subtopic>.csv, REVIEW_SHEET.md (top 25 per subtopic) for Kaiyuan's selection.
  package    <out>/package/    after `--selection` (data/metadata/kg_curation/selection_v1.yaml, <= 50 entries) exists:
                               the source JSONs copied unchanged into kg_curation_papers_v1/papers/<subtopic>/, MANIFEST.csv,
                               ABSTRACTS.md, README.md, and the folder as a .tar.gz.

Every source JSON read is checked against the SHA-256 the index recorded; a mismatch stops the run. Nothing is written
under the corpus or the index. Paths come from arguments or `$LITCOLLECT` (`--index-root` defaults to
`$LITCOLLECT/index/critical_infrastructure_v1`; `--source-root` defaults to the index's recorded root). The summaries
record root basenames only.

Polaris invocation: see docs/KG_PAPER_CURATION.md section 6. The judge reads the ALCF credential from the environment as
the other litcollect agents do.
"""
import argparse, csv, hashlib, json, os, re, shutil, sys, tarfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

VERSION = "curate_kg_papers v1.0"
SUBTOPICS = ("power_overheat", "power_failure_outage", "water_pump_failure", "water_pump_power_outage")
DEFAULT_LEXICON = HERE.parents[1] / "data" / "metadata" / "kg_curation" / "topic_lexicon_v1.yaml"
DEFAULT_SELECTION = HERE.parents[1] / "data" / "metadata" / "kg_curation" / "selection_v1.yaml"
INDEX_NAME = "critical_infrastructure_v1"
CORPUS_ID = "LITCORPUS-03"
CORPUS_TARBALL_SHA256 = "6c6e21c2b07cfa0ef6a4098b19a0335949d3bf68a9a97d9f16b5f7904791ec76"  # as supplied (provenance §1)
CI_KEY = "critical_infrastructure"
SNIPPET_CHARS = 400
SHORTLIST_N = 40
REVIEW_N = 25
MAX_SELECTION = 50
PACKAGE_NAME = "kg_curation_papers_v1"

# --- quality thresholds (hard cuts) and the body-length peak ---------------------------------------------------------
CUTS = {"body_words_min": 2500, "body_words_max": 15000, "non_ascii_ratio": 0.02, "symbol_ratio": 0.05,
        "short_line_ratio": 0.35, "dup_line_ratio": 0.05, "ref_leak_ratio": 0.03, "english_ratio_min": 0.25}
BODY_PEAK = (4000, 9000)

# --- judge -----------------------------------------------------------------------------------------------------------
JUDGE_ABSTRACT_CHARS = 3000
JUDGE_FIRST_SECTION_CHARS = 1500
JUDGE_SECTION_CHARS = 2500
JUDGE_SECTIONS = 3
PAPER_TYPES = ("research", "review", "case_study", "report", "thesis_or_other")
JUDGE_SYSTEM_PROMPT = """You assess whether a scientific paper is suitable for testing knowledge-graph construction methods on infrastructure failures. You see the title, the abstract (or the start of the paper) and up to three sections where topic words occur.

Subtopics:
- power_overheat: overheating or thermal limits of electric power equipment (transformers, lines, conductors, cables, generators, substations).
- power_failure_outage: failure of electric power equipment or power outages (blackouts, cascading failures, load shedding, forced outages).
- water_pump_failure: failure of pumps or pumping stations in water supply, drinking water or wastewater systems.
- water_pump_power_outage: water or wastewater pumps or pumping stations failing because of a power outage or loss of power.

Fit scale for each subtopic: 0 not about it; 1 mentioned; 2 a substantial part of the paper; 3 the main subject. Judge what the paper is about, not single words.
readability: 3 clean prose; 2 minor noise; 1 much noise (garbled notation, table debris, broken text); 0 unreadable.
completeness_impression: 3 a full paper; 2 mostly complete; 1 a fragment; 0 cannot tell or almost nothing.

Return ONLY this JSON object, nothing else:
{"subtopic_fit": {"power_overheat": 0-3, "power_failure_outage": 0-3, "water_pump_failure": 0-3, "water_pump_power_outage": 0-3},
 "primary_focus": "<one of the four subtopics or none>",
 "paper_type": "research|review|case_study|report|thesis_or_other",
 "readability": 0-3,
 "completeness_impression": 0-3,
 "one_line_summary": "<=25 words",
 "concerns": "<=25 words or empty"}"""
JUDGE_CORRECTIVE_PROMPT = ("Your reply was not the required JSON object ({problem}). Return only the complete JSON object with "
                           "the keys subtopic_fit, primary_focus, paper_type, readability, completeness_impression, "
                           "one_line_summary and concerns.")
JUDGE_KEYS = ("subtopic_fit", "primary_focus", "paper_type", "readability", "completeness_impression", "one_line_summary",
              "concerns")

# --- section keys ----------------------------------------------------------------------------------------------------
_NUM_PREFIX = r"^\s*(?:(?:\d+(?:\.\d+)*|[ivxIVX]+)[\.\)]?\s+)?"
REFERENCE_KEY_RE = re.compile(_NUM_PREFIX + r"(?:references?|bibliography|literature cited|works cited|cited literature|"
                              r"reference list|acknowledge?ments?|acknowledge?ment)\b", re.I)
FRONT_MATTER_KEY_RE = re.compile(
    _NUM_PREFIX + r"(?:title|authors?|author contributions?|author information|authors'? contributions?|affiliations?|"
    r"keywords?|key words|funding(?: information| sources?)?|conflicts? of interest|competing interests?|declarations?|"
    r"declaration of competing interests?|data availability|code availability|availability of data and materials|"
    r"ethics(?: statement)?|copyright|licen[cs]e|doi|journal|publisher|date|year|publication date|correspondence|"
    r"e-?mail|orcid|abbreviations|nomenclature|supplementary (?:material|information|data))\s*:?\s*$", re.I)
HEADING_RES = {
    "abstract": re.compile(r"\babstract\b", re.I),
    "intro": re.compile(r"\b(?:introduction|background)\b", re.I),
    "conclusion": re.compile(r"\b(?:conclusions?|summary|discussion)\b", re.I),
}
_HEADING_LINE = {k: re.compile(_NUM_PREFIX + r"(?:[a-z ]{0,30}\s)?" + v.pattern + r"[a-z ]{0,30}:?\s*$", re.I)
                 for k, v in HEADING_RES.items()}
YEAR_KEYS = ("year", "publication_year", "pub_year", "publication_date", "published", "publish_date", "date")
_YEAR = re.compile(r"\b(1[89]\d\d|20\d\d)\b")

# --- text metrics ----------------------------------------------------------------------------------------------------
COMMON_PUNCT = set(".,;:!?'\"()[]{}-/%&‘’“”–—…")
#: A line leaks the reference list when it starts like a citation entry or holds a DOI.
REF_LINE_START = (re.compile(r"^\[\d+\]"), re.compile(r"^\d+\.\s+[A-Z][a-z]+,\s+[A-Z]\."))
REF_LINE_ANY = re.compile(r"doi:|https://doi\.org", re.I)
_SENT_SPLIT = re.compile(r"[.!?]+(?:\s+|$)")
_WORD = re.compile(r"\S+")
_STRIP = ".,;:!?'\"()[]{}‘’“”"
#: About 300 frequent English function and common words (lower case); `english_ratio` is the share of whitespace-
#: separated words (punctuation stripped, lower-cased) found here.
ENGLISH_WORDS = frozenset("""
a about above across after again against all almost along already also although always am among an and another any
are around as at away back be became because become becomes been before being below between both but by can cannot
could did do does doing done down due during each either else enough even ever every few first for found from further
general given had has have having he her here high however i if in include included including into is it its itself
just large last less like likely long low made main make many may might more most much must my near need never new
next no nor not now of off often on once one only or other others otherwise our out over own part per possible rather
same second several shall she should show shown shows significant similar since small so some such than that the their
them themselves then there therefore these they this those though three through thus to together too total two under
until up upon us use used uses using very was we well were what when where whether which while who whom whose why will
with within without would yet you your based case cases different effect effects example form further important level
levels method methods number order point present problem process result results study system systems time value values
way work data model models analysis approach area areas average change changes condition conditions control during
energy higher increase increased lower maximum minimum observed paper period power rate risk section shown since
specific table figure terms total type types various water first second third respectively compared considered
associated obtained provide provides provided required related shown studies research proposed performance
""".split())


_TOOL_MODULES = {}


def litcollect_tool(name: str):
    """A sibling tool under scripts/litcollect/, loaded by its path under a private module name (a bare `import
    inventory_corpus` can resolve to a different scripts/inventory_corpus.py already imported)."""
    if name not in _TOOL_MODULES:
        import importlib.util
        spec = importlib.util.spec_from_file_location(f"_curate_kg_{name}", HERE / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _TOOL_MODULES[name] = mod
    return _TOOL_MODULES[name]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(Path(p).read_bytes())


def is_reference_key(key: str) -> bool:
    return key.startswith("_") or bool(REFERENCE_KEY_RE.match(key))


def is_body_key(key: str) -> bool:
    return not (is_reference_key(key) or FRONT_MATTER_KEY_RE.match(key))


# === lexicon ==========================================================================================================

def load_lexicon(path) -> dict:
    import yaml
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    subs = raw.get("subtopics") or {}
    if tuple(subs) != SUBTOPICS:
        raise ValueError(f"lexicon subtopics {tuple(subs)} != {SUBTOPICS}")
    lex = {}
    for name, s in subs.items():
        core = list(dict.fromkeys(t.strip().lower() for t in (s["core_terms"] + (s.get("core_inflections") or []))))
        ctx = list(dict.fromkeys(t.strip().lower() for t in (s["context_terms"] + (s.get("context_inflections") or []))))
        if not core or not ctx:
            raise ValueError(f"{name}: empty core or context list")
        prox = s.get("proximity_chars")
        lex[name] = {"core": core, "context": ctx, "sector_boost": list(s.get("sector_boost") or []),
                     "proximity_chars": int(prox) if prox is not None else None,
                     "core_re": term_regex(core), "context_re": term_regex(ctx)}
    return lex


def term_pattern(terms) -> str:
    """Whole-word alternation, longest term first (so a longer phrase wins over its prefix at one position)."""
    alts = sorted({re.escape(t) for t in terms}, key=lambda x: (-len(x), x))
    return r"\b(?:" + "|".join(alts) + r")\b"


def term_regex(terms):
    return re.compile(term_pattern(terms), re.I | re.A)


def span_gap(a, b) -> int:
    """Characters between two spans (0 when they touch or overlap)."""
    return max(0, max(a[0], b[0]) - min(a[1], b[1]))


def section_matches(text: str, sub: dict):
    """(qualifies, core_matches, context_matches, anchor) for one section. anchor = the core match the snippet is
    centred on: the first core match, or (proximity rule) the first core match with a context match within range."""
    core = [(m.start(), m.end()) for m in sub["core_re"].finditer(text)]
    if not core:
        return False, core, [], None
    ctx = [(m.start(), m.end()) for m in sub["context_re"].finditer(text)]
    if not ctx:
        return False, core, ctx, None
    prox = sub["proximity_chars"]
    if prox is None:
        return True, core, ctx, core[0]
    for c in core:
        if any(span_gap(c, x) <= prox for x in ctx):
            return True, core, ctx, c
    return False, core, ctx, None


def snippet(text: str, span, n: int = SNIPPET_CHARS) -> str:
    s, e = span
    pad = max(0, (n - (e - s)) // 2)
    start = max(0, s - pad)
    out = " ".join(text[start:start + n].split())
    return out[:n]


# === source documents =================================================================================================

def env_root(name: str):
    v = os.environ.get("LITCOLLECT") or os.environ.get("LITCOLLECT_ROOT_POLARIS")
    return Path(v) / name if v else None


def index_identity(index_root: Path) -> dict:
    p = index_root / "index_summary.json"
    if not p.exists():
        return {"content_identity_sha256": None, "root": None, "files": None}
    s = json.loads(p.read_text())
    return {"content_identity_sha256": s.get("content_identity_sha256"), "root": s.get("root"), "files": s.get("files")}


def resolve_roots(a):
    index_root = Path(a.index_root) if a.index_root else env_root(f"index/{INDEX_NAME}")
    if index_root is None:
        sys.exit("--index-root not given and $LITCOLLECT not set")
    ident = index_identity(index_root)
    source_root = Path(a.source_root) if a.source_root else (Path(ident["root"]) if ident["root"] else None)
    if source_root is None:
        sys.exit("--source-root not given and the index records no root")
    return index_root, source_root, ident


def load_doc_table(index_root: Path) -> dict:
    """doc_id -> {rel_path, sha256} from the index's docs parquet."""
    import duckdb
    con = duckdb.connect()
    rows = con.execute(f"SELECT doc_id, rel_path, sha256 FROM read_parquet('{(index_root / 'docs').as_posix()}/*.parquet')").fetchall()
    return {d: {"rel_path": r, "sha256": s} for d, r, s in rows}


class HashMismatch(Exception):
    pass


def read_source(source_root: Path, rel_path: str, expected_sha: str | None):
    """(object, raw bytes). Stops on a SHA-256 that differs from the index's."""
    raw = (source_root / rel_path).read_bytes()
    if expected_sha and sha256_bytes(raw) != expected_sha:
        raise HashMismatch(f"{rel_path}: SHA-256 differs from the index")
    obj = json.loads(raw.decode("utf-8"))
    if not isinstance(obj, dict):
        raise ValueError(f"{rel_path}: top level is not an object")
    return obj, raw


def string_sections(obj: dict):
    return [(i, k, v) for i, (k, v) in enumerate(obj.items()) if isinstance(v, str)]


def title_of(obj: dict):
    return next((v.strip() for k, v in obj.items() if isinstance(v, str) and k.strip().lower() == "title"), None)


def year_of(obj: dict):
    for k, v in obj.items():
        if k.strip().lower() in YEAR_KEYS and isinstance(v, (str, int)) and not isinstance(v, bool):
            m = _YEAR.search(str(v))
            if m:
                return int(m.group(1))
    return None


def sector_labels(obj: dict):
    """(sector names, subsector labels 'sector/subsector') from `_araiadoc_tags.critical_infrastructure.sectors[]`.
    The inventory_corpus.py v1.1 parsing; nothing repaired, malformed entries skipped."""
    tags, names, _ = litcollect_tool("inventory_corpus").sector_tags(obj.get("_araiadoc_tags"))
    subs = [t for t in tags if "/" in t]
    return names, subs


def boost_matches(names, boost) -> bool:
    """A sector name equals a boost label after normalisation, or one is a leading-word prefix of the other."""
    norm_sector = litcollect_tool("inventory_corpus").norm_sector
    for n in names:
        a = norm_sector(n).split()
        for b in boost:
            bw = norm_sector(b).split()
            k = min(len(a), len(bw))
            if a and bw and a[:k] == bw[:k]:
                return True
    return False


# === stage directories and summaries ==================================================================================

def stage_dir(out: Path, stage: str, restartable: bool = False) -> Path:
    d = Path(out) / stage
    if d.exists() and any(d.iterdir()) and not restartable:
        sys.exit(f"refusing to write into non-empty {d}")
    d.mkdir(parents=True, exist_ok=True)
    return d


def write_summary(d: Path, stage: str, a, ident: dict, lexicon_path, counts: dict, t0: float, extra=None):
    s = {"version": VERSION, "stage": stage, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
         "elapsed_seconds": round(time.time() - t0, 1), "corpus_id": CORPUS_ID,
         "index_content_identity_sha256": ident.get("content_identity_sha256"),
         "index_root_basename": Path(a.index_root).name if a.index_root else INDEX_NAME,
         "source_root_basename": Path(a.source_root or ident.get("root") or "").name or None,
         "lexicon": Path(lexicon_path).name, "lexicon_sha256": sha256_file(lexicon_path),
         "script_sha256": sha256_file(Path(__file__)), "counts": counts}
    if extra:
        s.update(extra)
    (d / "summary.json").write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return s


def write_csv(path: Path, cols, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: ("" if r.get(c) is None else r.get(c)) for c in cols})


def read_csv(path: Path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read_jsonl(path: Path):
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


# === pool =============================================================================================================

def pool_sections(index_root: Path, sub: dict, threads=4, memory_limit="4GB"):
    """Sections holding a core and a context term (DuckDB prefilter, the run_query.py matcher)."""
    import duckdb
    duckdb_str = litcollect_tool("run_query").duckdb_str
    con = duckdb.connect()
    con.execute(f"SET threads={threads}"); con.execute(f"SET memory_limit='{memory_limit}'")
    glob = f"{(index_root / 'sections').as_posix()}/*.parquet"
    sql = (f"SELECT doc_id, rel_path, section_idx, section_key, text FROM read_parquet('{glob}') "
           f"WHERE regexp_matches(text, {duckdb_str(term_pattern(sub['core']))}, 'i') "
           f"AND regexp_matches(text, {duckdb_str(term_pattern(sub['context']))}, 'i') ORDER BY doc_id, section_idx")
    return con.execute(sql).fetchall()


def pool_records(rows, sub: dict):
    """paper_id -> partial record from the prefiltered section rows (Python decides)."""
    papers = {}
    stats = {"sections_prefiltered": len(rows), "sections_reference_key": 0, "sections_failed_proximity": 0,
             "sections_qualifying": 0}
    for doc_id, rel, idx, key, text in rows:
        if is_reference_key(key):
            stats["sections_reference_key"] += 1
            continue
        ok, core, ctx, anchor = section_matches(text, sub)
        if not ok:
            if core and ctx:
                stats["sections_failed_proximity"] += 1
            continue
        stats["sections_qualifying"] += 1
        p = papers.setdefault(doc_id, {"paper_id": doc_id, "rel_path": rel, "n_core_hits": 0, "n_context_hits": 0,
                                       "n_sections_matched": 0, "matched_sections": [], "section_hits": [],
                                       "best_snippet": None, "core_terms_found": set()})
        p["n_core_hits"] += len(core)
        p["n_context_hits"] += len(ctx)
        p["n_sections_matched"] += 1
        p["matched_sections"].append(key)
        p["section_hits"].append({"section_idx": idx, "section_key": key, "n_core": len(core), "n_context": len(ctx)})
        p["core_terms_found"].update(text[s:e].lower() for s, e in core)
        if p["best_snippet"] is None:
            p["best_snippet"] = snippet(text, anchor)
    for p in papers.values():
        p["core_terms_found"] = sorted(p["core_terms_found"])
    return papers, stats


def cmd_pool(a):
    t0 = time.time()
    index_root, source_root, ident = resolve_roots(a)
    lex = load_lexicon(a.lexicon)
    d = stage_dir(a.out, "pool")
    docs = load_doc_table(index_root)
    meta_cache, counts, sector_names_seen = {}, {}, {}
    for name in SUBTOPICS:
        sub = lex[name]
        papers, stats = pool_records(pool_sections(index_root, sub, a.threads, a.memory_limit), sub)
        n_boost = 0
        with open(d / f"pool_{name}.jsonl", "w", encoding="utf-8") as f:
            for pid in sorted(papers):
                p = papers[pid]
                if pid not in meta_cache:
                    obj, _ = read_source(source_root, docs[pid]["rel_path"], docs[pid]["sha256"])
                    names, subs = sector_labels(obj)
                    meta_cache[pid] = {"title": title_of(obj), "year": year_of(obj), "sector_names": names,
                                       "subsector_labels": subs}
                m = meta_cache[pid]
                boost = int(boost_matches(m["sector_names"], sub["sector_boost"]))
                n_boost += boost
                for n in m["sector_names"]:
                    sector_names_seen[n] = sector_names_seen.get(n, 0) + 1
                rec = {"paper_id": pid, "title": m["title"], "year": m["year"], "sector": "; ".join(m["sector_names"]),
                       "subsector": "; ".join(m["subsector_labels"]), "n_core_hits": p["n_core_hits"],
                       "n_context_hits": p["n_context_hits"], "n_sections_matched": p["n_sections_matched"],
                       "matched_sections": p["matched_sections"], "best_snippet": p["best_snippet"], "sector_boost": boost,
                       "subtopic": name, "core_terms_found": p["core_terms_found"], "section_hits": p["section_hits"],
                       "rel_path": docs[pid]["rel_path"], "sha256": docs[pid]["sha256"]}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        counts[name] = {"papers": len(papers), "sector_boost_1": n_boost, **stats}
    counts["union_papers"] = len(meta_cache)
    s = write_summary(d, "pool", a, ident, a.lexicon, counts, t0,
                      {"sector_names_in_pool_papers": dict(sorted(sector_names_seen.items(), key=lambda x: (-x[1], x[0]))),
                       "proximity_rule": {k: lex[k]["proximity_chars"] for k in SUBTOPICS if lex[k]["proximity_chars"]}})
    print(json.dumps(s["counts"], indent=2))


# === quality ==========================================================================================================

def heading_flags(sections) -> dict:
    """has_abstract / has_intro / has_conclusion: a section key, or a heading-like line in a section's text."""
    flags = {"abstract": False, "intro": False, "conclusion": False}
    for _, key, text in sections:
        for k, rx in HEADING_RES.items():
            if not flags[k] and rx.search(key):
                flags[k] = True
        for line in text.split("\n"):
            s = line.strip()
            if not s or len(s) > 80:
                continue
            for k, rx in _HEADING_LINE.items():
                if not flags[k] and rx.match(s):
                    flags[k] = True
    return flags


def text_metrics(obj: dict) -> dict:
    secs = string_sections(obj)
    body = [(i, k, v) for i, k, v in secs if is_body_key(k)]
    text = "\n".join(v for _, _, v in body)
    words = _WORD.findall(text)
    n_chars = len(text) or 1
    non_ascii = sum(1 for c in text if ord(c) > 127)
    symbols = sum(1 for c in text if not (c.isalpha() or c.isdigit() or c.isspace() or c in COMMON_PUNCT))
    digits = sum(1 for c in text if c.isdigit())
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    n_lines = len(lines) or 1
    short = sum(1 for l in lines if len(l.split()) < 4)
    dup = len(lines) - len(set(lines))
    ref_leak = sum(1 for l in lines if any(rx.match(l) for rx in REF_LINE_START) or REF_LINE_ANY.search(l))
    lowered = [w.strip(_STRIP).lower() for w in words]
    english = sum(1 for t in lowered if t in ENGLISH_WORDS)
    sentences = [s for s in _SENT_SPLIT.split(text) if s.strip()]
    flags = heading_flags(secs)
    return {"body_words": len(words), "n_sections": len(secs), "n_body_sections": len(body),
            "has_abstract": flags["abstract"], "has_intro": flags["intro"], "has_conclusion": flags["conclusion"],
            "non_ascii_ratio": round(non_ascii / n_chars, 5), "symbol_ratio": round(symbols / n_chars, 5),
            "digit_ratio": round(digits / n_chars, 5), "short_line_ratio": round(short / n_lines, 5),
            "dup_line_ratio": round(dup / n_lines, 5), "ref_leak_ratio": round(ref_leak / n_lines, 5),
            "english_ratio": round(english / (len(lowered) or 1), 5),
            "mean_sentence_len": round(len(words) / (len(sentences) or 1), 2), "n_lines": len(lines)}


def hard_cuts(m: dict) -> list:
    r = []
    if m["body_words"] < CUTS["body_words_min"]: r.append("body_words<2500")
    if m["body_words"] > CUTS["body_words_max"]: r.append("body_words>15000")
    if m["non_ascii_ratio"] > CUTS["non_ascii_ratio"]: r.append("non_ascii_ratio>0.02")
    if m["symbol_ratio"] > CUTS["symbol_ratio"]: r.append("symbol_ratio>0.05")
    if m["short_line_ratio"] > CUTS["short_line_ratio"]: r.append("short_line_ratio>0.35")
    if m["dup_line_ratio"] > CUTS["dup_line_ratio"]: r.append("dup_line_ratio>0.05")
    if m["ref_leak_ratio"] > CUTS["ref_leak_ratio"]: r.append("ref_leak_ratio>0.03")
    if m["english_ratio"] < CUTS["english_ratio_min"]: r.append("english_ratio<0.25")
    if not m["has_intro"] and not m["has_abstract"]: r.append("no_intro_no_abstract")
    return r


def _clip(x):
    return max(0.0, min(1.0, x))


def quality_score(m: dict) -> float:
    """Equal-weight mean of six goodness values in [0, 1]: body length (1 on 4000--9000 words, linear to 0 at the cuts
    2500 and 15000), 1 - ratio/cut for non-ASCII, symbols, short lines and reference leaks, and section completeness
    (abstract, intro, conclusion, one third each)."""
    w, (lo, hi) = m["body_words"], BODY_PEAK
    if w < lo:
        g_len = _clip((w - CUTS["body_words_min"]) / (lo - CUTS["body_words_min"]))
    elif w > hi:
        g_len = _clip((CUTS["body_words_max"] - w) / (CUTS["body_words_max"] - hi))
    else:
        g_len = 1.0
    parts = [g_len,
             _clip(1 - m["non_ascii_ratio"] / CUTS["non_ascii_ratio"]),
             _clip(1 - m["symbol_ratio"] / CUTS["symbol_ratio"]),
             _clip(1 - m["short_line_ratio"] / CUTS["short_line_ratio"]),
             _clip(1 - m["ref_leak_ratio"] / CUTS["ref_leak_ratio"]),
             (int(m["has_abstract"]) + int(m["has_intro"]) + int(m["has_conclusion"])) / 3]
    return round(sum(parts) / len(parts), 4)


QUALITY_COLS = ("paper_id", "rel_path", "sha256", "body_words", "n_sections", "n_body_sections", "has_abstract", "has_intro",
                "has_conclusion", "non_ascii_ratio", "symbol_ratio", "digit_ratio", "short_line_ratio", "dup_line_ratio",
                "ref_leak_ratio", "english_ratio", "mean_sentence_len", "n_lines", "hard_cut", "cut_reasons", "quality")


def pool_union(out: Path) -> dict:
    """paper_id -> {rel_path, sha256} over every pool file."""
    u = {}
    for name in SUBTOPICS:
        p = Path(out) / "pool" / f"pool_{name}.jsonl"
        if not p.exists():
            sys.exit(f"missing {p}: run `pool` first")
        for r in read_jsonl(p):
            u.setdefault(r["paper_id"], {"rel_path": r["rel_path"], "sha256": r["sha256"]})
    return u


def cmd_quality(a):
    t0 = time.time()
    index_root, source_root, ident = resolve_roots(a)
    union = pool_union(a.out)
    d = stage_dir(a.out, "quality")
    rows, reasons = [], {}
    for pid in sorted(union):
        obj, _ = read_source(source_root, union[pid]["rel_path"], union[pid]["sha256"])
        m = text_metrics(obj)
        cut = hard_cuts(m)
        for r in cut:
            reasons[r] = reasons.get(r, 0) + 1
        rows.append({"paper_id": pid, **union[pid], **{k: (int(v) if isinstance(v, bool) else v) for k, v in m.items()},
                     "hard_cut": int(bool(cut)), "cut_reasons": ";".join(cut), "quality": None if cut else quality_score(m)})
    write_csv(d / "quality.csv", QUALITY_COLS, rows)
    counts = {"papers": len(rows), "hard_cut": sum(r["hard_cut"] for r in rows),
              "survivors": sum(1 for r in rows if not r["hard_cut"]), "cut_reasons": dict(sorted(reasons.items()))}
    s = write_summary(d, "quality", a, ident, a.lexicon, counts, t0, {"thresholds": CUTS, "body_peak": BODY_PEAK})
    print(json.dumps(s["counts"], indent=2))


# === shortlist ========================================================================================================

def topical_score(n_core: int, n_sections: int) -> float:
    return round(min(1, n_core / 5) * 0.6 + min(1, n_sections / 3) * 0.4, 4)


def rank_score(topical: float, quality: float, boost: int) -> float:
    return round(0.5 * topical + 0.4 * quality + 0.1 * boost, 4)


SHORTLIST_COLS = ("subtopic", "rank", "paper_id", "title", "year", "sector", "subsector", "rank_score", "topical", "quality",
                  "sector_boost", "n_core_hits", "n_context_hits", "n_sections_matched", "body_words", "rel_path", "sha256")
SHORTLIST_ALL_COLS = ("paper_id", "title", "year", "sector", "subsector", "subtopics", "best_rank_score", "quality",
                      "body_words", "rel_path", "sha256")


def build_shortlists(pools: dict, quality: dict, n: int = SHORTLIST_N):
    """pools: subtopic -> list of pool records; quality: paper_id -> quality.csv row. Returns (per-subtopic lists,
    deduplicated list, counts)."""
    per, counts, allp = {}, {}, {}
    for name in SUBTOPICS:
        recs = pools.get(name, [])
        surv = []
        for r in recs:
            q = quality.get(r["paper_id"])
            if q is None or str(q["hard_cut"]) == "1":
                continue
            top = topical_score(r["n_core_hits"], r["n_sections_matched"])
            qual = float(q["quality"])
            surv.append({**r, "topical": top, "quality": qual, "body_words": int(q["body_words"]),
                         "rank_score": rank_score(top, qual, int(r["sector_boost"]))})
        surv.sort(key=lambda r: (-r["rank_score"], r["paper_id"]))
        top_n = surv[:n]
        for i, r in enumerate(top_n, 1):
            r["rank"] = i
            e = allp.setdefault(r["paper_id"], {**r, "subtopics": [], "best_rank_score": r["rank_score"]})
            e["subtopics"].append(name)
            e["best_rank_score"] = max(e["best_rank_score"], r["rank_score"])
        per[name] = top_n
        counts[name] = {"pool": len(recs), "hard_cut": len(recs) - len(surv), "survivors": len(surv), "shortlisted": len(top_n)}
    merged = []
    for pid in sorted(allp):
        e = allp[pid]
        merged.append({**{k: e[k] for k in SHORTLIST_ALL_COLS if k in e}, "subtopics": ";".join(e["subtopics"])})
    counts["shortlist_all_unique"] = len(merged)
    counts["shortlist_entries"] = sum(len(v) for v in per.values())
    return per, merged, counts


def load_pools(out: Path) -> dict:
    return {name: read_jsonl(Path(out) / "pool" / f"pool_{name}.jsonl") for name in SUBTOPICS}


def cmd_shortlist(a):
    t0 = time.time()
    _, _, ident = resolve_roots(a)
    pools = load_pools(a.out)
    qp = Path(a.out) / "quality" / "quality.csv"
    if not qp.exists():
        sys.exit(f"missing {qp}: run `quality` first")
    quality = {r["paper_id"]: r for r in read_csv(qp)}
    d = stage_dir(a.out, "shortlist")
    per, merged, counts = build_shortlists(pools, quality)
    for name in SUBTOPICS:
        write_csv(d / f"shortlist_{name}.csv", SHORTLIST_COLS, per[name])
    write_csv(d / "shortlist_all.csv", SHORTLIST_ALL_COLS, merged)
    s = write_summary(d, "shortlist", a, ident, a.lexicon, counts, t0,
                      {"rank_score": "0.5*topical + 0.4*quality + 0.1*sector_boost",
                       "topical": "min(1, n_core_hits/5)*0.6 + min(1, n_sections_matched/3)*0.4", "top_n": SHORTLIST_N})
    print(json.dumps(s["counts"], indent=2))


# === judge ============================================================================================================

def judge_input(obj: dict, section_hits: list) -> dict:
    """Title, abstract (or the start of the first body section) and up to three matched sections (most core hits
    first, then document order), each truncated."""
    secs = string_sections(obj)
    title = title_of(obj) or ""
    abstract = next(((i, k, v) for i, k, v in secs if HEADING_RES["abstract"].search(k)), None)
    if abstract:
        lead_kind, lead_idx, lead = "abstract", abstract[0], abstract[2][:JUDGE_ABSTRACT_CHARS]
    else:
        first = next(((i, k, v) for i, k, v in secs if is_body_key(k)), None)
        lead_kind, lead_idx, lead = "first_section", (first[0] if first else None), (first[2][:JUDGE_FIRST_SECTION_CHARS] if first else "")
    by_idx = {i: (k, v) for i, k, v in secs}
    chosen, seen = [], {lead_idx}
    for h in sorted(section_hits, key=lambda h: (-h["n_core"], h["section_idx"])):
        if h["section_idx"] in seen or h["section_idx"] not in by_idx:
            continue
        seen.add(h["section_idx"])
        k, v = by_idx[h["section_idx"]]
        chosen.append({"section_idx": h["section_idx"], "section_key": k, "text": v[:JUDGE_SECTION_CHARS]})
        if len(chosen) == JUDGE_SECTIONS:
            break
    return {"title": title, "lead_kind": lead_kind, "lead": lead, "sections": chosen}


def judge_user_prompt(inp: dict) -> str:
    parts = [f"TITLE: {inp['title'] or '(none)'}",
             ("ABSTRACT: " if inp["lead_kind"] == "abstract" else "START OF THE PAPER: ") + inp["lead"]]
    for n, s in enumerate(inp["sections"], 1):
        parts.append(f"MATCHED SECTION {n} [{s['section_key']}]:\n{s['text']}")
    return "\n\n".join(parts)


def extract_json(content: str):
    """The last JSON object in the reply that holds 'subtopic_fit'."""
    best = None
    for m in re.finditer(r"\{", content or ""):
        depth, i = 0, m.start()
        while i < len(content):
            if content[i] == "{":
                depth += 1
            elif content[i] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        obj = json.loads(content[m.start():i + 1])
                        if isinstance(obj, dict) and "subtopic_fit" in obj:
                            best = obj
                    except Exception:  # noqa: BLE001
                        pass
                    break
            i += 1
    return best


def _score(v):
    return isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 3


def validate_judgement(obj) -> list:
    """Problems with a judge reply ([] = valid)."""
    if not isinstance(obj, dict):
        return ["no JSON object holding subtopic_fit"]
    p = [f"missing {k}" for k in JUDGE_KEYS if k not in obj]
    fit = obj.get("subtopic_fit")
    if not isinstance(fit, dict) or set(fit) != set(SUBTOPICS) or not all(_score(fit[k]) for k in SUBTOPICS):
        p.append("subtopic_fit must give an integer 0-3 for each of the four subtopics")
    if obj.get("primary_focus") not in SUBTOPICS + ("none",):
        p.append("primary_focus must be one of the four subtopics or none")
    if obj.get("paper_type") not in PAPER_TYPES:
        p.append(f"paper_type must be one of {'|'.join(PAPER_TYPES)}")
    for k in ("readability", "completeness_impression"):
        if k in obj and not _score(obj[k]):
            p.append(f"{k} must be an integer 0-3")
    for k in ("one_line_summary", "concerns"):
        if k in obj and not isinstance(obj[k], str):
            p.append(f"{k} must be a string")
    return p


JUDGED_COLS = ("paper_id", "status", "subtopics", "fit_power_overheat", "fit_power_failure_outage", "fit_water_pump_failure",
               "fit_water_pump_power_outage", "primary_focus", "paper_type", "readability", "completeness_impression",
               "one_line_summary", "concerns", "turns")


def judged_row(res: dict) -> dict:
    j = res.get("judgement") or {}
    fit = j.get("subtopic_fit") or {}
    return {"paper_id": res["paper_id"], "status": res["status"], "subtopics": res.get("subtopics"),
            **{f"fit_{k}": fit.get(k) for k in SUBTOPICS}, "primary_focus": j.get("primary_focus"),
            "paper_type": j.get("paper_type"), "readability": j.get("readability"),
            "completeness_impression": j.get("completeness_impression"), "one_line_summary": j.get("one_line_summary"),
            "concerns": j.get("concerns"), "turns": res.get("turns")}


def write_judged(d: Path, order: list):
    results = []
    for pid in order:
        p = d / "results" / f"{pid}.json"
        if p.exists():
            results.append(json.loads(p.read_text(encoding="utf-8")))
    with open(d / "judged.jsonl", "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps({k: r[k] for k in ("paper_id", "status", "subtopics", "judgement", "problems", "turns")},
                               ensure_ascii=False) + "\n")
    write_csv(d / "judged.csv", JUDGED_COLS, [judged_row(r) for r in results])
    return results


def cmd_judge(a):
    t0 = time.time()
    index_root, source_root, ident = resolve_roots(a)
    sp = Path(a.out) / "shortlist" / "shortlist_all.csv"
    if not sp.exists():
        sys.exit(f"missing {sp}: run `shortlist` first")
    short = read_csv(sp)
    pools = load_pools(a.out)
    hits = {}
    for name in SUBTOPICS:
        for r in pools[name]:
            hits.setdefault(r["paper_id"], {})
            for h in r["section_hits"]:
                cur = hits[r["paper_id"]].get(h["section_idx"])
                if cur is None or h["n_core"] > cur["n_core"]:
                    hits[r["paper_id"]][h["section_idx"]] = h
    d = stage_dir(a.out, "judge", restartable=True)
    (d / "results").mkdir(exist_ok=True)
    from litstatement_agent import BACKOFF_SECONDS, CREDENTIAL_ENV, ModelCallFailed, endpoint_label, sha  # noqa: E402
    from litgroup_agent import call_turn, turn_stats  # noqa: E402
    credential = next((os.environ[v] for v in CREDENTIAL_ENV if os.environ.get(v)), None)
    if not credential:
        sys.exit("no ALCF credential in the environment (the variables the litcollect agents read)")
    log = open(d / "agent.log", "a", encoding="utf-8")

    def say(msg):
        line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}"
        print(line, flush=True); log.write(line + "\n"); log.flush()

    say(f"START {VERSION} papers={len(short)} endpoint_label={endpoint_label(a.base_url)} model={a.model} "
        f"reasoning_effort={a.reasoning_effort} max_tokens={a.max_tokens} system_sha={sha(JUDGE_SYSTEM_PROMPT)[:12]}")
    done = skipped = 0
    for row in short:
        pid = row["paper_id"]
        rp = d / "results" / f"{pid}.json"
        if rp.exists():
            skipped += 1
            continue
        obj, _ = read_source(source_root, row["rel_path"], row["sha256"])
        inp = judge_input(obj, list(hits.get(pid, {}).values()))
        user = judge_user_prompt(inp)
        messages = [{"role": "system", "content": JUDGE_SYSTEM_PROMPT}, {"role": "user", "content": user}]
        turns, judgement, problems, raw = [], None, None, []
        for turn in (1, 2):
            try:
                resp, content, secs, attempts, applied = call_turn(a.base_url, a.model, credential, messages, a.max_tokens,
                                                                   a.timeout, a.reasoning_effort, say, pid, BACKOFF_SECONDS)
            except ModelCallFailed as e:
                problems = [f"model call failed: {e}"]
                turns.append({"turn": turn, "error": str(e)})
                break
            raw.append(resp)
            turns.append({"turn": turn, "seconds": secs, "attempts": attempts, "reasoning_effort_applied": applied,
                          **turn_stats(resp)})
            cand = extract_json(content)
            problems = validate_judgement(cand)
            if not problems:
                judgement = cand
                break
            if turn == 1:
                messages += [{"role": "assistant", "content": content or ""},
                             {"role": "user", "content": JUDGE_CORRECTIVE_PROMPT.format(problem="; ".join(problems))}]
        status = "ok" if judgement else "judge_failed"
        res = {"paper_id": pid, "status": status, "subtopics": row["subtopics"], "judgement": judgement,
               "problems": [] if judgement else problems, "turns": len(turns), "turn_stats": turns,
               "input": {"lead_kind": inp["lead_kind"], "sections": [{k: s[k] for k in ("section_idx", "section_key")}
                                                                    for s in inp["sections"]]},
               "prompt_user_sha256": sha(user), "system_prompt_sha256": sha(JUDGE_SYSTEM_PROMPT),
               "model": a.model, "endpoint_label": endpoint_label(a.base_url), "reasoning_effort": a.reasoning_effort,
               "max_tokens": a.max_tokens, "version": VERSION, "sha256": row["sha256"]}
        raw_dir = d / "raw" / pid
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / "prompt_user.txt").write_text(user, encoding="utf-8")
        (raw_dir / "response.json").write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
        rp.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        done += 1
        say(f"DONE paper={pid} status={status} turns={len(turns)}")
        time.sleep(a.sleep)
    results = write_judged(d, [r["paper_id"] for r in short])
    counts = {"shortlist_all": len(short), "judged_this_run": done, "skipped_existing": skipped,
              "results": len(results), "ok": sum(1 for r in results if r["status"] == "ok"),
              "judge_failed": sum(1 for r in results if r["status"] == "judge_failed"),
              "needed_corrective_turn": sum(1 for r in results if r["turns"] == 2)}
    say(f"END {json.dumps(counts)}")
    write_summary(d, "judge", a, ident, a.lexicon, counts, t0,
                  {"model": a.model, "endpoint_label": endpoint_label(a.base_url), "reasoning_effort": a.reasoning_effort,
                   "max_tokens": a.max_tokens, "sleep": a.sleep, "system_prompt_sha256": sha(JUDGE_SYSTEM_PROMPT),
                   "system_prompt": JUDGE_SYSTEM_PROMPT})


# === rank =============================================================================================================

FINAL_COLS = ("rank", "paper_id", "title", "year", "sector", "subsector", "fit", "primary_focus", "paper_type", "readability",
              "completeness_impression", "quality", "body_words", "one_line_summary", "concerns", "best_snippet",
              "source_path_relative", "judge_status")


def _num(v, default=-1.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def final_rank(shortlist_rows: list, judged: dict, pool_by_id: dict) -> list:
    rows = []
    for s in shortlist_rows:
        pid, sub = s["paper_id"], s["subtopic"]
        j = judged.get(pid, {})
        rows.append({"paper_id": pid, "title": s["title"], "year": s["year"], "sector": s["sector"], "subsector": s["subsector"],
                     "fit": j.get(f"fit_{sub}"), "primary_focus": j.get("primary_focus"), "paper_type": j.get("paper_type"),
                     "readability": j.get("readability"), "completeness_impression": j.get("completeness_impression"),
                     "quality": s["quality"], "body_words": s["body_words"], "one_line_summary": j.get("one_line_summary"),
                     "concerns": j.get("concerns"), "best_snippet": (pool_by_id.get(pid) or {}).get("best_snippet"),
                     "source_path_relative": s["rel_path"], "judge_status": j.get("status") or "not_judged"})
    rows.sort(key=lambda r: (-_num(r["fit"]), -_num(r["readability"]), -_num(r["quality"]), r["paper_id"]))
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows


def review_sheet(ranked: dict, n: int = REVIEW_N) -> str:
    out = ["# KG paper curation --- review sheet", "",
           f"Per subtopic, the top {n} of `final_rank_<subtopic>.csv` (sorted by the judge's fit for that subtopic, then "
           "readability, then quality). Fit: 0 not about it, 1 mentioned, 2 a substantial part, 3 the main subject. "
           "Readability 0--3 (3 clean prose). Quality 0--1 (deterministic text metrics). The judge's fields are one "
           "model's impression, not verified. Select at most 50 papers in total into "
           "`data/metadata/kg_curation/selection_v1.yaml`.", ""]
    for name in SUBTOPICS:
        rows = ranked.get(name, [])
        out += [f"## {name}", "", f"{len(rows)} shortlisted papers; top {min(n, len(rows))} shown.", ""]
        for r in rows[:n]:
            yr = f" ({r['year']})" if r["year"] not in (None, "") else ""
            out.append(f"{r['rank']}. **{r['title'] or '(no title)'}**{yr} --- `{r['paper_id']}`")
            out.append(f"   fit {r['fit'] if r['fit'] not in (None, '') else '-'} / readability "
                       f"{r['readability'] if r['readability'] not in (None, '') else '-'} / quality {r['quality']}"
                       f" / {r['paper_type'] or '-'} / {r['body_words']} words / judge: {r['judge_status']}")
            out.append(f"   {r['one_line_summary'] or '(no summary)'}")
            if r["concerns"]:
                out.append(f"   Concerns: {r['concerns']}")
        out.append("")
    return "\n".join(out)


def cmd_rank(a):
    t0 = time.time()
    _, _, ident = resolve_roots(a)
    jp = Path(a.out) / "judge" / "judged.csv"
    if not jp.exists():
        sys.exit(f"missing {jp}: run `judge` first")
    judged = {r["paper_id"]: r for r in read_csv(jp)}
    pools = load_pools(a.out)
    d = stage_dir(a.out, "rank")
    ranked, counts = {}, {}
    for name in SUBTOPICS:
        short = read_csv(Path(a.out) / "shortlist" / f"shortlist_{name}.csv")
        pool_by_id = {r["paper_id"]: r for r in pools[name]}
        ranked[name] = final_rank(short, judged, pool_by_id)
        write_csv(d / f"final_rank_{name}.csv", FINAL_COLS, ranked[name])
        fits = [r["fit"] for r in ranked[name] if r["fit"] not in (None, "")]
        counts[name] = {"ranked": len(ranked[name]), **{f"fit_{v}": sum(1 for f in fits if str(f) == str(v)) for v in range(4)},
                        "not_judged_or_failed": len(ranked[name]) - len(fits)}
    (d / "REVIEW_SHEET.md").write_text(review_sheet(ranked) + "\n", encoding="utf-8")
    s = write_summary(d, "rank", a, ident, a.lexicon, counts, t0)
    print(json.dumps(s["counts"], indent=2))


# === package ==========================================================================================================

def load_selection(path, judged_ids: set) -> list:
    """The selection file's entries; refuses more than 50, an unknown id, a duplicate or an unknown subtopic."""
    import yaml
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    entries = raw.get("papers") if isinstance(raw, dict) else raw
    if not isinstance(entries, list):
        raise ValueError("selection: expected a list of {paper_id, subtopic, note} (top level or under `papers`)")
    if len(entries) > MAX_SELECTION:
        raise ValueError(f"selection has {len(entries)} entries; at most {MAX_SELECTION}")
    seen, out = set(), []
    for e in entries:
        if not isinstance(e, dict) or "paper_id" not in e or "subtopic" not in e:
            raise ValueError(f"selection entry {e!r}: needs paper_id and subtopic")
        pid, sub = str(e["paper_id"]), e["subtopic"]
        if pid not in judged_ids:
            raise ValueError(f"selection: {pid} is not in judged.csv")
        if sub not in SUBTOPICS:
            raise ValueError(f"selection: {pid} has unknown subtopic {sub!r}")
        if pid in seen:
            raise ValueError(f"selection: {pid} listed twice")
        seen.add(pid)
        out.append({"paper_id": pid, "subtopic": sub, "note": e.get("note")})
    return out


MANIFEST_COLS = ("paper_id", "title", "year", "sector", "subsector", "subtopic", "fit", "readability", "quality", "body_words",
                 "sha256", "source_path_relative", "note")


def cmd_package(a):
    t0 = time.time()
    index_root, source_root, ident = resolve_roots(a)
    jp = Path(a.out) / "judge" / "judged.csv"
    if not jp.exists():
        sys.exit(f"missing {jp}: run `judge` first")
    judged = {r["paper_id"]: r for r in read_csv(jp)}
    try:
        sel = load_selection(a.selection, set(judged))
    except ValueError as e:
        sys.exit(f"selection refused: {e}")
    short = {r["paper_id"]: r for r in read_csv(Path(a.out) / "shortlist" / "shortlist_all.csv")}
    quality = {r["paper_id"]: r for r in read_csv(Path(a.out) / "quality" / "quality.csv")}
    d = stage_dir(a.out, "package")
    root = d / PACKAGE_NAME
    rows, abstracts = [], {s: [] for s in SUBTOPICS}
    for e in sel:
        pid, sub = e["paper_id"], e["subtopic"]
        s = short[pid]
        src = source_root / s["rel_path"]
        obj, raw = read_source(source_root, s["rel_path"], s["sha256"])
        dst = root / "papers" / sub / f"{pid}.json"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        if sha256_file(dst) != s["sha256"]:
            raise HashMismatch(f"{pid}: the copy does not match its source")
        j = judged[pid]
        rows.append({"paper_id": pid, "title": s["title"], "year": s["year"], "sector": s["sector"], "subsector": s["subsector"],
                     "subtopic": sub, "fit": j.get(f"fit_{sub}"), "readability": j.get("readability"),
                     "quality": quality[pid]["quality"], "body_words": quality[pid]["body_words"], "sha256": s["sha256"],
                     "source_path_relative": s["rel_path"], "note": e["note"]})
        secs = string_sections(obj)
        ab = next((v for _, k, v in secs if HEADING_RES["abstract"].search(k)), None)
        if ab is None:
            first = next((v for _, k, v in secs if is_body_key(k)), "")
            ab = "(no abstract section; the first 1500 characters of the first section) " + first[:JUDGE_FIRST_SECTION_CHARS]
        abstracts[sub].append((s["title"], s["year"], pid, " ".join(ab.split())))
    write_csv(root / "MANIFEST.csv", MANIFEST_COLS, rows)
    md = ["# Abstracts of the curated papers", ""]
    for sub in SUBTOPICS:
        md += [f"## {sub}", ""]
        for title, year, pid, ab in abstracts[sub]:
            md += [f"### {title or '(no title)'} ({year or 'year unknown'})", "", f"`{pid}`", "", ab, ""]
    (root / "ABSTRACTS.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    per = {sub: sum(1 for r in rows if r["subtopic"] == sub) for sub in SUBTOPICS}
    readme = [f"# {PACKAGE_NAME}", "",
              f"Source corpus: {CORPUS_ID} (`critical_infrastructure_v1`, the critical-infrastructure corpus supplied by Alvi on "
              f"2026-11-23; tarball SHA-256 as supplied `{CORPUS_TARBALL_SHA256}`; index content identity "
              f"`{ident.get('content_identity_sha256')}`). Each paper's JSON is copied unchanged; its SHA-256 is in MANIFEST.csv.",
              "", "Selection criteria:", "",
              "1. Topic pools: a section holds a core term and a context term of the subtopic (pump + power outage: within 300 characters); lexicon `topic_lexicon_v1.yaml`.",
              "2. Quality: hard cuts on body length (2,500--15,000 words), non-ASCII, symbols, short / duplicate lines, reference leakage, English share, abstract or introduction present.",
              "3. Shortlist: top 40 per subtopic by 0.5 topical + 0.4 quality + 0.1 sector label (labels boost only).",
              "4. One model pass (openai/gpt-oss-120b) judging subtopic fit, readability and completeness; no tuning.",
              "5. Final selection by Kaiyuan Liao from the ranked sheets; at most 50 papers.", "",
              f"Counts: {len(rows)} papers; " + ", ".join(f"{k} {v}" for k, v in per.items()) + ".", "",
              f"Built by `{VERSION}`."]
    (root / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")
    tar_path = d / f"{PACKAGE_NAME}.tar.gz"
    with tarfile.open(tar_path, "w:gz") as tf:
        for p in sorted(root.rglob("*")):
            tf.add(p, arcname=p.relative_to(d).as_posix(), recursive=False)
    counts = {"selected": len(rows), "per_subtopic": per, "tar_sha256": sha256_file(tar_path)}
    s = write_summary(d, "package", a, ident, a.lexicon, counts, t0,
                      {"selection": Path(a.selection).name, "selection_sha256": sha256_file(a.selection)})
    print(json.dumps(s["counts"], indent=2))


# === CLI ==============================================================================================================

def build_parser():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sp = ap.add_subparsers(dest="cmd", required=True)
    for name in ("pool", "quality", "shortlist", "judge", "rank", "package"):
        p = sp.add_parser(name)
        p.add_argument("--source-root", default=None, help="the corpus root the index was built from (default: the index's recorded root)")
        p.add_argument("--index-root", default=None, help=f"build_index.py index (default: $LITCOLLECT/index/{INDEX_NAME})")
        p.add_argument("--out", required=True, help="curation run directory (one subdirectory per stage)")
        p.add_argument("--lexicon", default=str(DEFAULT_LEXICON))
        if name == "pool":
            p.add_argument("--threads", type=int, default=4)
            p.add_argument("--memory-limit", default="4GB")
        if name == "judge":
            p.add_argument("--base-url", default="https://inference-api.alcf.anl.gov/resource_server/sophia/vllm/v1")
            p.add_argument("--model", default="openai/gpt-oss-120b")
            p.add_argument("--reasoning-effort", default="low", choices=("low", "medium", "high"))
            p.add_argument("--max-tokens", type=int, default=1500)
            p.add_argument("--sleep", type=float, default=2)
            p.add_argument("--timeout", type=int, default=600)
        if name == "package":
            p.add_argument("--selection", default=str(DEFAULT_SELECTION))
    return ap


def main(argv=None):
    a = build_parser().parse_args(argv)
    {"pool": cmd_pool, "quality": cmd_quality, "shortlist": cmd_shortlist, "judge": cmd_judge, "rank": cmd_rank,
     "package": cmd_package}[a.cmd](a)


if __name__ == "__main__":
    main()
