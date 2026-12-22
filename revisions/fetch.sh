#!/usr/bin/env bash
# Fetch OpenTitan's hw/ and util/ at the earlier or the later revision used by status.py.
#
# Usage: revisions/fetch.sh <destination-directory> earlier|later
#   earlier: the earlier revision recorded in retrieval/queries_changed.json (2026-05-01)
#   later:   the master commit recorded in revisions/review.json (2026-12-21)
set -euo pipefail

dest="$1"
which="$2"
here="$(cd "$(dirname "$0")" && pwd)"
case "$which" in
  earlier) file="$here/../retrieval/queries_changed.json"; key=earlier_revision ;;
  later) file="$here/review.json"; key=later_revision ;;
  *) echo "unknown revision choice: $which (use earlier or later)" >&2; exit 2 ;;
esac
revision="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])' "$file" "$key")"

git init -q "$dest"
git -C "$dest" remote add origin https://github.com/lowRISC/opentitan.git
git -C "$dest" sparse-checkout set hw util
git -C "$dest" fetch -q --depth 1 --filter=blob:none origin "$revision"
git -C "$dest" checkout -q FETCH_HEAD
echo "OpenTitan $(git -C "$dest" rev-parse HEAD) hw/ and util/ checked out in $dest"
