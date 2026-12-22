#!/usr/bin/env python3
"""Which automated method flags each labeled claim of the reference cases.

For every claim in cases/*/case.json, report what the automated methods of this
repository found on the lines its requirements come from, at the recorded revision:

- the name checks (claims/results/names_all/report.json): a finding whose written name
  appears in the requirement, for the same IP, or whose place is the requirement's line;
- the reset-value review tool (review/results/scan.json): a statement on the line;
- the review tool with context attribution, v0.3.0 (review/results/scan_context.json);
- the table checks, v0.3.0 (tables/results/report.json): a check of a row on the line;
- the AI model with deterministic checks (claims/results/prompt2 and prompt3, check.json):
  a claim on the line that the checks accepted (outcome agrees or disagrees).

A method flags a disagreement if it reports, on the claim's lines, an outcome other than
agrees (for the table checks: disagrees, type differs or name not in design).

Requirements quoted from an earlier revision are not in the documents these methods
scanned, so they are reported as not scanned. Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREFIX = re.compile(r"^hw/(?:top_earlgrey/ip_autogen|ip_templates|ip)/")


def doc_key(path: str) -> str:
    """The path below the IP directory, so a template and its Earl Grey copy compare equal."""
    return PREFIX.sub("", path).replace(".md.tpl", ".md")


def load(root: Path) -> dict:
    names = json.loads((root / "claims/results/names_all/report.json").read_text())["findings"]
    scan = json.loads((root / "review/results/scan.json").read_text())["statements"]
    context = json.loads((root / "review/results/scan_context.json").read_text())["statements"]
    tables = json.loads((root / "tables/results/report.json").read_text())["findings"]
    ai = {}
    for run in ("prompt2", "prompt3"):
        for c in json.loads((root / f"claims/results/{run}/check.json").read_text())["claims"]:
            if c["outcome"] in ("agrees", "disagrees"):
                ai.setdefault((c["path"], c["line"]), set()).add(c["outcome"])
    cases = [json.loads(p.read_text()) for p in sorted((root / "cases").glob("*/case.json"))]
    return {"names": names, "scan": scan, "context": context, "tables": tables, "ai": ai,
            "cases": cases}


def name_hits(req: dict, module: str, names: list[dict]) -> list[str]:
    hits = set()
    ip = doc_key(req["file"]).split("/")[0]
    for f in names:
        if f["ip"] not in (module, ip):
            continue
        at_line = any(doc_key(p.rsplit(":", 1)[0]) == doc_key(req["file"])
                      and int(p.rsplit(":", 1)[1]) == req["line"] for p in f["places"])
        if at_line or f["name"] in req["text"]:
            hits.add(f"{f['name']} ({f['kind']})")
    return sorted(hits)


def rows(data: dict) -> list[dict]:
    out = []
    for case in data["cases"]:
        reqs = {r["id"]: r for r in case["requirements"]}
        for claim in case["claims"]:
            current = [reqs[r] for r in claim["requirements"] if reqs[r].get("revision") != "earlier"]
            cid = f"{case['id']}-{claim['id']}"
            if not current:
                out.append({"claim": cid, "label": claim["label"],
                            **{m: None for m in METHODS}})
                continue
            names = sorted({h for r in current for h in name_hits(r, case["module"], data["names"])})
            review = sorted({s["outcome"] for r in current for s in data["scan"]
                             if s["file"] == r["file"] and s["line"] == r["line"]})
            context = sorted({s["outcome"] for r in current for s in data["context"]
                              if s["file"] == r["file"] and s["line"] == r["line"]})
            tables = sorted({t["outcome"] for r in current for t in data["tables"]
                             if t["file"] == r["file"] and t["line"] == r["line"]
                             and t["outcome"] in TABLE_OUTCOMES})
            ai = sorted({o for r in current for o in data["ai"].get((r["file"], r["line"]), ())})
            out.append({"claim": cid, "label": claim["label"], "names": names, "review": review,
                        "context": context, "tables": tables, "ai": ai})
    return out


METHODS = ("names", "review", "context", "tables", "ai")
LABELS = {"names": "Name checks", "review": "Review tool (v0.2.0 rules)",
          "context": "Review tool with context (v0.3.0)", "tables": "Table checks (v0.3.0)",
          "ai": "AI model with checks"}
TABLE_OUTCOMES = ("agrees", "disagrees", "type differs", "type differs (package)",
                  "name not in design")


def flags(row: dict, method: str) -> bool:
    """Whether the method reports something other than agreement on the claim's lines."""
    got = row[method]
    if not got:
        return False
    if method == "names":
        return True
    return any(o != "agrees" for o in got)


def flagged(row: dict, methods=METHODS) -> list[str]:
    return [m for m in methods if flags(row, m)]


def counts(dis: list[dict], methods) -> dict:
    scanned = [r for r in dis if r["names"] is not None]
    out = {m: sum(1 for r in scanned if flags(r, m)) for m in methods}
    out["none"] = sum(1 for r in scanned if not flagged(r, methods))
    out["scanned"] = len(scanned)
    return out


def markdown(table: list[dict]) -> str:
    dis = [r for r in table if r["label"] == "disagrees"]
    agr = [r for r in table if r["label"] == "agrees"]
    old = [r for r in dis if int(r["claim"][:3]) <= 20]
    new = [r for r in dis if int(r["claim"][:3]) > 20]
    v2 = ("names", "review", "ai")
    c_old2, c_old3, c_new3, c_all3 = (counts(old, v2), counts(old, METHODS), counts(new, METHODS),
                                      counts(dis, METHODS))
    L = ["# Which automated method flags each case claim", "",
         "Generated by [`methods.py`](methods.py) from the committed results; see its docstring for how each method is matched to a claim.", "",
         f"{len(table)} claims: {len(agr)} agree, {len(dis)} disagree, "
         f"{len(table) - len(agr) - len(dis)} unresolved.", "",
         "## Disagreements", "",
         f"Of the {len(dis)} claims that disagree with the design, {c_all3['scanned']} come from the documents the methods scanned "
         f"({len(dis) - c_all3['scanned']} is quoted from an earlier revision). Cases 001 to 020 are the v0.2.0 set; cases 021 to 031 "
         "were added for v0.3.0, mostly from the table checks' findings, so the table checks' count on them reflects how they were chosen.", "",
         "| Method | Cases 001-020, v0.2.0 methods | Cases 001-020, all methods | Cases 021-031 | All cases |",
         "|---|---:|---:|---:|---:|"]
    for m in METHODS:
        a = str(c_old2[m]) if m in v2 else "-"
        L.append(f"| {LABELS[m]} | {a} | {c_old3[m]} | {c_new3[m]} | {c_all3[m]} |")
    L.append(f"| None of them | {c_old2['none']} | {c_old3['none']} | {c_new3['none']} | {c_all3['none']} |")
    L.append(f"| Disagreements scanned | {c_old2['scanned']} | {c_old3['scanned']} | {c_new3['scanned']} | {c_all3['scanned']} |")
    L += ["", "| Claim | Name checks | Review tool | Review with context | Table checks | AI model |",
          "|---|---|---|---|---|---|"]
    for r in dis:
        if r["names"] is None:
            L.append(f"| {r['claim']} | not scanned (earlier revision) | not scanned | not scanned | not scanned | not scanned |")
            continue
        L.append(f"| {r['claim']} | {'; '.join(r['names']) or '-'} | {', '.join(r['review']) or '-'} | "
                 f"{', '.join(r['context']) or '-'} | {', '.join(r['tables']) or '-'} | {', '.join(r['ai']) or '-'} |")
    false = {m: [r["claim"] for r in agr if flags(r, m)] for m in METHODS}
    L += ["", "## Agreements", "",
          "A method that reports a disagreement on the lines of an agreeing claim may be wrong, or may be about another property on the same line.", "",
          "| Method | Agreeing claims it reports as agreeing | ... reports something else on |", "|---|---:|---|"]
    for m in METHODS:
        ok = sum(1 for r in agr if r[m] and not flags(r, m))
        L.append(f"| {LABELS[m]} | {ok} | {', '.join(false[m]) or '-'} |")
    L.append("")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    table = rows(load(ROOT))
    args.out.write_text(markdown(table), encoding="utf-8")
    if args.json:
        args.json.write_text(json.dumps(table, indent=1) + "\n", encoding="utf-8")
    print(f"{len(table)} claims -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
