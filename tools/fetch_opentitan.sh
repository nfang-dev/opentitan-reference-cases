#!/usr/bin/env bash
# Fetch only the OpenTitan files that the given cases refer to, at the revision they record.
#
# Usage: tools/fetch_opentitan.sh [--earlier] <destination-directory> [case.json ...]
# Without case files, all cases under cases/ are used. All cases must record the same
# OpenTitan revision. With --earlier, fetch instead the files of the requirements quoted
# from an earlier revision ("revision": "earlier"), at the cases' earlier_revision; if no
# case has such a requirement, nothing is fetched.
set -euo pipefail

mode=current
if [ "${1:-}" = "--earlier" ]; then
  mode=earlier
  shift
fi
dest="$1"
shift
if [ "$#" -eq 0 ]; then
  set -- cases/*/case.json
fi

read -r revision paths < <(python3 - "$mode" "$@" <<'EOF'
import json, sys
mode, files = sys.argv[1], sys.argv[2:]
revisions, dirs = set(), set()
for path in files:
    case = json.load(open(path, encoding="utf-8"))
    if mode == "current":
        revisions.add(case["opentitan_revision"])
        items = [r for r in case["requirements"] if r.get("revision") != "earlier"] + case["design"]
    else:
        items = [r for r in case["requirements"] if r.get("revision") == "earlier"]
        if items:
            revisions.add(case["earlier_revision"])
    for item in items:
        dirs.add(item["file"].rsplit("/", 1)[0])
if mode == "earlier" and not revisions:
    print("none")
    sys.exit(0)
if len(revisions) != 1:
    sys.exit(f"cases record different OpenTitan revisions: {sorted(revisions)}")
print(revisions.pop(), " ".join(sorted(dirs)))
EOF
)

if [ "$revision" = "none" ]; then
  echo "No requirement is quoted from an earlier revision; nothing to fetch."
  exit 0
fi

git init -q "$dest"
git -C "$dest" remote add origin https://github.com/lowRISC/opentitan.git
git -C "$dest" sparse-checkout set $paths
git -C "$dest" fetch -q --depth 1 --filter=blob:none origin "$revision"
git -C "$dest" checkout -q FETCH_HEAD
echo "OpenTitan $(git -C "$dest" rev-parse HEAD) checked out in $dest"
echo "paths: $paths"
