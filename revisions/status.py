#!/usr/bin/env python3
# Copyright 2026 Nan Fang
# SPDX-License-Identifier: Apache-2.0
"""Classify every finding at the recorded revision as persistent, resolved or not yet
reverified at a later revision, and say whether it was already there at an earlier one.

A finding is a statement in the documentation that disagrees with the design at the
recorded revision, as found by one of:

- the reference cases: every claim labeled *disagrees* (cases/*/case.json);
- the name checks: findings reviewed as a name the description does not have, or the wrong
  register (claims/results/names_all/report.json);
- the table checks: findings reviewed as a disagreement or an inconsistent declaration
  (tables/results/report.json and tables/review.json);
- the reset-value review tool: statements whose outcome is not *agrees*
  (review/results/scan.json).

Each source's own check is run again on the other checkouts:

- cases: tools/check_case.py locates the claim's requirement and design lines; the finding is
  present if all of them are found (the text of a line may move, but not change);
- name checks: claims/names.py, run in its own process because it imports that checkout's
  register tool; IPs whose register description does not exist there are skipped;
- table checks: tables/check.py; present if the same table row gives the same outcome;
- review tool: review/statements.py; present if the same document gives a statement about
  the same name with the same outcome.

At the later revision a finding that is still present is **persistent**. One that is not is
**not yet reverified**: the check no longer reports it, but only reading the later revision
tells whether the documentation was corrected, the design changed, or the text moved out of
the check's reach. revisions/review.json records those readings; a finding read and found
corrected is **resolved**.

Usage:
  python3 revisions/status.py --earlier E --later L --out status.md --json status.json

Uses only the Python standard library (the name checks need reggen's dependencies).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(REPO / "tables"))
sys.path.insert(0, str(REPO / "review"))
sys.path.insert(0, str(REPO / "retrieval"))

import check_case  # noqa: E402

NAME_KINDS = ("not in description", "wrong register")
TABLE_CLASSES = ("documentation disagrees with design", "design declaration is inconsistent")
TABLE_OUTCOMES = ("disagrees", "type differs", "type differs (package)", "name not in design")
SOURCES = ("cases", "names", "tables", "review")


def revision_of(root: Path) -> tuple[str, str]:
    out = subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%H %cs"],
                         capture_output=True, text=True, check=True).stdout.split()
    return out[0], out[1]


# ------------------------------------------------------------------ findings at the recorded revision

def recorded_findings() -> list[dict]:
    out = []
    for path in sorted((REPO / "cases").glob("*/case.json")):
        case = json.loads(path.read_text(encoding="utf-8"))
        earlier = {r["id"] for r in case["requirements"] if r.get("revision") == "earlier"}
        for claim in case["claims"]:
            if claim["label"] != "disagrees":
                continue
            out.append({"source": "cases", "key": f"{case['id']}-{claim['id']}",
                        "what": claim["setting"], "case": str(path.relative_to(REPO)),
                        "claim": claim["id"],
                        "quoted_earlier": bool(set(claim["requirements"]) & earlier)})
    names = json.loads((REPO / "claims/results/names_all/report.json").read_text())
    for f in names["findings"]:
        if f.get("kind") in NAME_KINDS:
            out.append({"source": "names", "key": f["key"], "what": f"`{f['name']}` ({f['kind']})",
                        "where": f["places"][0]})
    tables = json.loads((REPO / "tables/results/report.json").read_text())
    reviews = json.loads((REPO / "tables/review.json").read_text())["reviews"]
    for f in tables["findings"]:
        key = f"{f['file']}:{f['name']}:{f.get('column', '-')}"
        if f["outcome"] in TABLE_OUTCOMES and reviews.get(key, {}).get("class") in TABLE_CLASSES:
            out.append({"source": "tables", "key": key, "outcome": f["outcome"],
                        "what": f"`{f['name']}` {f.get('column')} ({f['outcome']})",
                        "where": f"{f['file']}:{f['line']}"})
    scan = json.loads((REPO / "review/results/scan.json").read_text())
    for s in scan["statements"]:
        if s["outcome"] != "agrees":
            out.append({"source": "review", "key": f"{s['file']}:{s['name']}:{s['outcome']}",
                        "what": f"`{s['name']}` ({s['outcome']})", "where": f"{s['file']}:{s['line']}"})
    return out


# ------------------------------------------------------------------ re-running each check

def present_cases(root: Path, findings: list[dict]) -> dict[str, str]:
    result, cache = {}, {}
    for f in findings:
        if f["source"] != "cases":
            continue
        if f["case"] not in cache:
            case = check_case.load_case(REPO / f["case"])
            cache[f["case"]] = (case, check_case.check(case, root))
        case, report = cache[f["case"]]
        claim = next(c for c in case["claims"] if c["id"] == f["claim"])
        located = {e.item_id: e for e in report.evidence}
        missing = [r for r in claim["requirements"] + claim["design"] if not located[r].ok]
        if f["quoted_earlier"]:
            result[f["key"]] = "quoted from the earlier revision"
        elif not missing:
            result[f["key"]] = "present"
        else:
            result[f["key"]] = "absent: " + "; ".join(f"{r} {located[r].detail}" for r in missing)
    return result


def present_names(root: Path, findings: list[dict]) -> dict[str, str]:
    spec = json.loads((REPO / "claims/all_ips.json").read_text())
    ips = [ip for ip in spec["ips"] if (root / ip["hjson"]).is_file()]
    skipped = {ip["ip"] for ip in spec["ips"]} - {ip["ip"] for ip in ips}
    with tempfile.TemporaryDirectory() as tmp:
        ips_file = Path(tmp) / "ips.json"
        ips_file.write_text(json.dumps(dict(spec, ips=ips)))
        out = Path(tmp) / "names.md"
        run = subprocess.run([sys.executable, str(REPO / "claims/names.py"), "--opentitan", str(root),
                              "--ips", str(ips_file), "--review", str(Path(tmp) / "none.json"),
                              "--out", str(out)], capture_output=True, text=True)
        if run.returncode != 0:
            raise SystemExit(f"names.py failed on {root}:\n{run.stderr}")
        found = {f["key"] for f in json.loads(out.with_suffix(".json").read_text())["findings"]}
    result = {}
    for f in findings:
        if f["source"] == "names":
            ip = f["key"].split(":")[0]
            result[f["key"]] = ("absent: no register description for this IP" if ip in skipped
                                else "present" if f["key"] in found else "absent")
    return result


def present_tables(root: Path, findings: list[dict]) -> dict[str, str]:
    import importlib.util
    spec = importlib.util.spec_from_file_location("table_check", REPO / "tables/check.py")
    table_check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(table_check)
    found, _ = table_check.scan(root)
    by_key: dict[str, set] = {}
    for f in found:   # a table can name the same signal twice
        by_key.setdefault(f"{f['file']}:{f['name']}:{f.get('column', '-')}", set()).add(f["outcome"])
    result = {}
    for f in findings:
        if f["source"] == "tables":
            got = by_key.get(f["key"], set())
            result[f["key"]] = ("present" if f["outcome"] in got else
                                f"absent: now {', '.join(sorted(got))}" if got else "absent")
    return result


def present_review(root: Path, findings: list[dict]) -> dict[str, str]:
    import statements
    found = {f"{s['file']}:{s['name']}:{s['outcome']}" for s in statements.scan(root)}
    return {f["key"]: "present" if f["key"] in found else "absent"
            for f in findings if f["source"] == "review"}


CHECKS = {"cases": present_cases, "names": present_names, "tables": present_tables,
          "review": present_review}


# ------------------------------------------------------------------ status and report

def classify(findings: list[dict], earlier: dict, later: dict, reviews: dict) -> None:
    for f in findings:
        e, l = earlier.get(f["key"], "-"), later.get(f["key"], "-")
        f["earlier"], f["later"] = e, l
        if l == "quoted from the earlier revision":
            f["status"] = "resolved before the recorded revision"
        elif l == "present":
            f["status"] = "persistent"
        else:
            f["status"] = "not yet reverified"
        rv = reviews.get(f"{f['source']}:{f['key']}")
        if rv:
            f["reviewed_status"], f["review_note"] = rv["status"], rv["note"]
        if e == "quoted from the earlier revision":
            f["age"] = "-"
        else:
            f["age"] = "already there" if e == "present" else "not found there"


def markdown(findings: list[dict], revs: dict) -> str:
    from collections import Counter
    L = ["# Status of the findings across revisions", "",
         "Generated by `revisions/status.py`; do not edit. Readings of findings that are no "
         "longer reported are in `revisions/review.json`.", "",
         "| Revision | Commit | Date |", "|---|---|---|"]
    for name, (sha, date) in revs.items():
        L.append(f"| {name} | `{sha[:12]}` | {date} |")
    L += ["", "## Summary", "",
          "Status at the later revision, by the check that found each finding at the recorded "
          "revision. *Not yet reverified* is split by what reading the later revision showed.", "",
          "| Source | Findings | Persistent | Not yet reverified | ... read: resolved | ... read: still there | Already there at the earlier revision |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for src in SOURCES:
        group = [f for f in findings if f["source"] == src]
        if not group:
            continue
        c = Counter(f["status"] for f in group)
        nr = [f for f in group if f["status"] == "not yet reverified"]
        resolved = sum(1 for f in nr if f.get("reviewed_status") == "resolved")
        still = sum(1 for f in nr if f.get("reviewed_status") == "persistent")
        before = sum(1 for f in group if f["age"] == "already there")
        L.append(f"| {src} | {len(group)} | {c['persistent']} | {len(nr)} | {resolved} | {still} | {before} |")
    total = len(findings)
    L += ["", f"{total} findings in all; the sources overlap (for example, several case claims "
          "are also name-check findings).", ""]
    for src in SOURCES:
        group = [f for f in findings if f["source"] == src]
        if not group:
            continue
        L += [f"## {src}", "", "| Finding | What | At the earlier revision | At the later revision | Status |",
              "|---|---|---|---|---|"]
        for f in group:
            status = f["status"]
            if f.get("reviewed_status"):
                status += f"; read: **{f['reviewed_status']}**. {f['review_note']}"
            L.append(f"| {f['key']} | {f['what']} | {f['earlier']} | {f['later']} | {status} |")
        L.append("")
    return "\n".join(L).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--earlier", required=True, type=Path)
    ap.add_argument("--later", required=True, type=Path)
    ap.add_argument("--reviews", type=Path, default=HERE / "review.json")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    findings = recorded_findings()
    earlier = {}
    later = {}
    for src, fn in CHECKS.items():
        earlier.update(fn(args.earlier, findings))
        later.update(fn(args.later, findings))
    reviews = json.loads(args.reviews.read_text())["reviews"] if args.reviews.is_file() else {}
    classify(findings, earlier, later, reviews)
    case = json.loads(next((REPO / "cases").glob("*/case.json")).read_text())
    revs = {"earlier": revision_of(args.earlier),
            "recorded": (case["opentitan_revision"], "2026-11-03"),
            "later": revision_of(args.later)}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(markdown(findings, revs), encoding="utf-8")
    if args.json:
        args.json.write_text(json.dumps({"revisions": revs, "findings": findings}, indent=1) + "\n")
    from collections import Counter
    print(Counter((f["source"], f["status"]) for f in findings))
    return 0


if __name__ == "__main__":
    sys.exit(main())
