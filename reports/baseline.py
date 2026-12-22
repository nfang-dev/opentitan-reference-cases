#!/usr/bin/env python3
# Copyright 2026 Nan Fang
# SPDX-License-Identifier: Apache-2.0
"""Every number of the v0.3.0 baseline comparison and error analysis, from committed results.

Reads only files in this repository: the methods comparison (reports/methods.json), the name
checks, table checks and review-tool scans with their readings, the finding status across
revisions, the retrieval rankings and questions, and reports/miss_causes.json, which records
for each disagreement no method flags what a check would need (a reading, like the others).

Usage: python3 reports/baseline.py --out reports/baseline-v0.3.0.md

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "reports"))
sys.path.insert(0, str(ROOT / "retrieval"))

import methods as methods_mod  # noqa: E402
from corpus import module_of  # noqa: E402

TABLE_FINDINGS = ("disagrees", "type differs", "type differs (package)", "name not in design")


def j(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def detection(L: list[str]) -> None:
    table = methods_mod.rows(methods_mod.load(ROOT))
    dis = [r for r in table if r["label"] == "disagrees"]
    agr = [r for r in table if r["label"] == "agrees"]
    old = [r for r in dis if int(r["claim"][:3]) <= 20]
    new = [r for r in dis if int(r["claim"][:3]) > 20]
    v2 = ("names", "review", "ai")
    cols = [("Cases 001-020, v0.2.0 methods (baseline)", methods_mod.counts(old, v2), v2),
            ("Cases 001-020, v0.3.0 methods", methods_mod.counts(old, methods_mod.METHODS), methods_mod.METHODS),
            ("Cases 021-031", methods_mod.counts(new, methods_mod.METHODS), methods_mod.METHODS),
            ("All 31 cases", methods_mod.counts(dis, methods_mod.METHODS), methods_mod.METHODS)]
    L += ["## 1. Disagreements in the reference cases, by method", "",
          f"{len(table)} labeled claims in 31 cases: {len(agr)} agree, {len(dis)} disagree, "
          f"{len(table) - len(agr) - len(dis)} unresolved. A method flags a claim if it reports a "
          "disagreement on the claim's requirement lines ([`methods.md`](methods.md)).", "",
          "| Method | " + " | ".join(c[0] for c in cols) + " |", "|---|" + "---:|" * len(cols)]
    for m in methods_mod.METHODS:
        L.append(f"| {methods_mod.LABELS[m]} | " + " | ".join(
            str(c[1][m]) if m in c[2] else "-" for c in cols) + " |")
    L.append("| None of them | " + " | ".join(str(c[1]["none"]) for c in cols) + " |")
    L.append("| Disagreements in scanned documents | " + " | ".join(str(c[1]["scanned"]) for c in cols) + " |")
    L += ["", "Cases 021 to 031 were chosen mostly from the table checks' findings, so their column "
          "measures how the cases were selected as much as the methods.", ""]
    L += ["Reports on agreeing claims (a report other than agreement may be wrong, or about "
          "another property on the same line; the name checks report only problems, never agreement):", "",
          "| Method | Agreeing claims reported as agreeing | Agreeing claims with another report on their lines |",
          "|---|---:|---:|"]
    for m in methods_mod.METHODS:
        ok = sum(1 for r in agr if r[m] and not methods_mod.flags(r, m))
        bad = sum(1 for r in agr if methods_mod.flags(r, m))
        L.append(f"| {methods_mod.LABELS[m]} | {ok} | {bad} |")
    L.append("")

    causes = j("reports/miss_causes.json")["claims"]
    none = [r["claim"] for r in dis if r["names"] is not None and not methods_mod.flagged(r)]
    L += ["## 2. Disagreements no method flags", "",
          f"{len(none)} disagreements in the scanned documents are flagged by none of the methods. "
          "What each would need, from reading it ([`miss_causes.json`](miss_causes.json)):", "",
          "| Claim | What disagrees | Kind of requirement | What a check would need |", "|---|---|---|---|"]
    kinds = Counter()
    for cid in none:
        c = causes.get(cid, {"what": "not read yet", "kind": "-", "needs": "-"})
        kinds[c["kind"]] += 1
        L.append(f"| {cid} | {c['what']} | {c['kind']} | {c['needs']} |")
    L += ["", "| Kind of requirement | Claims |", "|---|---:|"]
    L += [f"| {k} | {n} |" for k, n in kinds.most_common()]
    L.append("")


def scans(L: list[str]) -> None:
    names = j("claims/results/names_all/report.json")["findings"]
    nk = Counter(f.get("kind", "not reviewed") for f in names)
    tables = j("tables/results/report.json")
    treview = j("tables/review.json")["reviews"]
    tfind = [f for f in tables["findings"] if f["outcome"] in TABLE_FINDINGS]
    tk = Counter(treview.get(f"{f['file']}:{f['name']}:{f.get('column', '-')}", {}).get("class", "not reviewed")
                 for f in tfind)
    tout = Counter(f["outcome"] for f in tables["findings"])
    v1 = j("review/results/scan.json")["statements"]
    v2 = j("review/results/scan_context.json")["statements"]
    creview = j("review/context_review.json")["statements"]
    new_wrong = sum(1 for v in creview.values() if not v["correct"])
    v1_err = sum(1 for s in v1 if s["outcome"] != "agrees")
    wrong_flags = sum(1 for s in v2 if s["outcome"] != "agrees"
                      and not creview.get(f"{s['file']}:{s['line']}:{s['name']}", {"correct": True})["correct"])
    v2_err = sum(1 for s in v2 if s["outcome"] != "agrees") - wrong_flags
    L += ["## 3. Scans of the whole documentation", "",
          "Each method run on every hand-written document at the recorded revision, and every finding read. "
          "The review tool's v0.2.0 findings were read for v0.2.0 (review/README.md); its new statements "
          "are read in review/context_review.json.", "",
          "| Method | Findings | Read as documentation errors | Other readings |", "|---|---:|---:|---|"]
    L.append(f"| Name checks (46 IPs) | {len(names)} | {nk['not in description'] + nk['wrong register']} | "
             + ", ".join(f"{k} {n}" for k, n in nk.items() if k not in ('not in description', 'wrong register')) + " |")
    L.append(f"| Table checks ({len(tables['tables'])} tables, {len(tables['findings'])} checks) | {len(tfind)} | "
             f"{tk['documentation disagrees with design']} | "
             + ", ".join(f"{k} {n}" for k, n in tk.items() if k != "documentation disagrees with design") + " |")
    L.append(f"| Review tool, v0.2.0 rules ({len(v1)} statements) | {v1_err} | {v1_err} | - |")
    L.append(f"| Review tool with context ({len(v2)} statements) | {v2_err + wrong_flags} | {v2_err} | "
             f"wrong attribution {wrong_flags} |")
    L += ["", "Table checks, by outcome: " + ", ".join(f"{k} {n}" for k, n in tout.most_common()) + ".", "",
          "Extraction of reset and default values (review tool):", "",
          "| | v0.2.0 rules | With context |", "|---|---:|---:|",
          f"| Statements found | {len(v1)} | {len(v2)} |",
          f"| ... register and value taken correctly | {len(v1)} | {len(v2) - new_wrong} |"]
    cases_v1 = (ROOT / "review/results/cases.md").read_text()
    cases_v2 = (ROOT / "review/results/cases_context.md").read_text()

    def n(text, key):
        for line in text.splitlines():
            if line.startswith(f"- {key}:"):
                return int(line.rsplit(":", 1)[1])
        return None
    for key, label in (("Same outcome as the label", "Labeled reset-value claims: same outcome"),
                       ("Different outcome", "... different outcome"),
                       ("Requirement not found by the tool", "... not found")):
        L.append(f"| {label} | {n(cases_v1, key)} | {n(cases_v2, key)} |")
    L.append("")


def status(L: list[str]) -> None:
    st = j("revisions/results/status.json")
    L += ["## 4. Findings at a later revision", "",
          f"Every finding at the recorded revision, re-checked on OpenTitan's master branch of "
          f"{st['revisions']['later'][1]} and read where the check no longer reports it "
          "([`revisions/`](../revisions/README.md)).", "",
          "| Source | Findings | Persistent | Resolved (read) | Not resolved (read) | Already there on "
          f"{st['revisions']['earlier'][1]} |", "|---|---:|---:|---:|---:|---:|"]
    for src in ("cases", "names", "tables", "review"):
        g = [f for f in st["findings"] if f["source"] == src]
        L.append(f"| {src} | {len(g)} | {sum(f['status'] == 'persistent' for f in g)} | "
                 f"{sum(f.get('reviewed_status') == 'resolved' for f in g)} | "
                 f"{sum(f.get('reviewed_status') == 'persistent' for f in g)} | "
                 f"{sum(f['age'] == 'already there' for f in g)} |")
    L.append("")


def retrieval(L: list[str]) -> None:
    queries = {}
    for f in ("queries.json", "queries_heldout.json", "queries_heldout2.json"):
        for q in j(f"retrieval/{f}")["queries"]:
            queries[q["id"]] = q
    L += ["## 5. Retrieval: where the answer was not ranked first", "",
          "For each question whose first-ranked passage is not a target, where that passage came from, "
          "relative to the targets ([`results/all`](../retrieval/results/all/report.md); 108 questions).", "",
          "| Method | Misses at rank 1 | Same document as a target | Same module, other document | Other module | Answer is a table row | Answer not in the first 5 |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    by_kind = {}
    for method in ("bm25", "embedding"):
        res = j(f"retrieval/results/all/{method}.json")["rankings"]
        rows = Counter()
        for qid, ranking in res.items():
            q = queries[qid]
            t = q["targets"]

            def hit(p):
                return any(p["path"] == x["path"] and p["start_line"] <= x["lines"][1]
                           and x["lines"][0] <= p["end_line"] for x in t)
            ranks = [i for i, p in enumerate(ranking, 1) if hit(p)]
            first = ranks[0] if ranks else None
            kind = q.get("kind")
            if kind:
                by_kind.setdefault((method, kind), [0, 0])
                by_kind[(method, kind)][0] += 1
                by_kind[(method, kind)][1] += first == 1
            if first == 1:
                continue
            rows["miss"] += 1
            top = ranking[0]
            if any(top["path"] == x["path"] for x in t):
                rows["same doc"] += 1
            elif any(module_of(top["path"]) == module_of(x["path"]) for x in t):
                rows["same module"] += 1
            else:
                rows["other module"] += 1
            if any("|" in x.get("quote", "") for x in t) or kind == "table":
                rows["table"] += 1
            if first is None or first > 5:
                rows["not in 5"] += 1
        L.append(f"| {method} | {rows['miss']} | {rows['same doc']} | {rows['same module']} | "
                 f"{rows['other module']} | {rows['table']} | {rows['not in 5']} |")
    L += ["", "A table row is counted when the question's kind is *table* or a target quote contains a "
          "table separator; the earlier questions record no kind, so this undercounts them.", ""]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args(argv)
    L = ["# Baseline comparison: the numbers", "",
         "Generated by [`baseline.py`](baseline.py) from the committed results; do not edit. "
         "The report that discusses them is [`comparison-v0.3.0.md`](comparison-v0.3.0.md).", ""]
    detection(L)
    scans(L)
    status(L)
    retrieval(L)
    args.out.write_text("\n".join(L).rstrip() + "\n", encoding="utf-8")
    print(f"-> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
