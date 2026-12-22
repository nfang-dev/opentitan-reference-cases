# Re-running every result

Every number this repository publishes can be regenerated from a fixed OpenTitan revision with open-source tools.
This page lists each result, the command that regenerates it, what to compare, and the workflow that does the same on GitHub Actions.

All results are at OpenTitan revision [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03).
Cases 020 and 021, the two-revision retrieval experiment and the finding status also use the earlier revision [`63c8a5025a0b`](https://github.com/lowRISC/opentitan/tree/63c8a5025a0b02f50c3502e8ae0653cfd4a36ff9) (2026-05-01).
The finding status also uses OpenTitan's master branch at [`f4e698640560`](https://github.com/lowRISC/opentitan/tree/f4e6986405601a74d1a2f009a4209996733fd74b) (2026-12-21).
The fetch scripts download only the files each step needs.

| Result | Needs | Time on a laptop | Workflow |
|---|---|---|---|
| [Reference cases](#reference-cases) (31 cases, 144 claims) | Python 3.10+, git | under a minute | [CI](.github/workflows/ci.yml), job `recheck-cases` |
| [Unit tests](#unit-tests) (80) | Python 3.10+ | seconds | [CI](.github/workflows/ci.yml), job `unit-tests` |
| [Behavior check](#behavior-check) (case 001 in simulation) | Verilator 5.006+, cocotb, FuseSoC | a few minutes | [Behavior check](.github/workflows/behavior-check.yml) |
| [Register tests](#register-tests) (5 IPs, 16 inserted faults) | Verilator 5.006+, cocotb, FuseSoC | about 10 minutes | [Register tests](.github/workflows/csr-check.yml) |
| [Retrieval, BM25](#retrieval) (108 questions) | Python 3.10+ | about a minute | [CI](.github/workflows/ci.yml), job `retrieval-bm25` |
| [Retrieval, embedding model](#retrieval) | PyTorch (CPU), sentence-transformers, a 130 MB model | about 20 minutes | [Retrieval (embedding model)](.github/workflows/retrieval-embedding.yml) |
| [Reset-value review](#reset-value-review), with and without context | Python 3.10+ | under a minute | [CI](.github/workflows/ci.yml), job `review` |
| [Table checks](#table-checks) | Python 3.10+ | seconds | [CI](.github/workflows/ci.yml), job `review` |
| [Finding status across revisions](#finding-status-across-revisions) | Python 3.11, reggen's dependencies | a few minutes, mostly fetching | [CI](.github/workflows/ci.yml), job `revisions` |
| [Documentation claims, checks](#documentation-claims) | Python 3.11, reggen's dependencies | under a minute | [CI](.github/workflows/ci.yml), job `claims` |
| [Comparison reports](#comparison-reports) | Python 3.10+ | seconds | [CI](.github/workflows/ci.yml), jobs `unit-tests` and `retrieval-bm25` |
| [Documentation claims, model](#documentation-claims) | llama-cpp-python, a 5 GB model, a CPU | 25 to 40 minutes | [Documentation claims (AI model)](.github/workflows/claims.yml) |

A re-run succeeds when every command below exits with 0: each one either compares its output with the committed results (`--expect`, `--strict` or `diff`) or re-checks recorded evidence.

## Reference cases

```sh
./tools/fetch_opentitan.sh opentitan
./tools/fetch_opentitan.sh --earlier opentitan-earlier
python3 tools/check_case.py cases/*/case.json --opentitan opentitan --earlier opentitan-earlier
```

Every case ends with `RESULT: ...; all outcomes match the recorded labels`.
Against a newer OpenTitan revision, the script searches for each quoted line and reports where it moved, and a case whose statement has been changed upstream is reported as needing review.

## Unit tests

```sh
python3 -m unittest discover -s tests -v
OPENTITAN_DIR=opentitan OPENTITAN_EARLIER_DIR=opentitan-earlier python3 -m unittest discover -s tests -v
```

## Behavior check

```sh
pip install -r behavior/requirements.txt
./behavior/fetch_hw.sh opentitan-hw
python3 behavior/pinmux_outsel_reset/run.py --opentitan opentitan-hw --out observed.json \
  --expect behavior/pinmux_outsel_reset/results/observed.json
python3 behavior/pinmux_outsel_reset/run.py --opentitan opentitan-hw --faulty --seed 1 \
  --out observed_faulty.json --expect behavior/pinmux_outsel_reset/results/observed_faulty.json
```

## Register tests

```sh
pip install -r csr/requirements.txt
./csr/fetch_opentitan.sh opentitan-csr
python3 csr/run.py --opentitan opentitan-csr --out out --expect csr/results
python3 csr/run.py --opentitan opentitan-csr --out out --seed 1 --mutate resval --expect csr/results
```

The [register test README](csr/README.md) lists the other fault kinds (`access`, `regwen`, `lock`).

## Retrieval

```sh
./retrieval/fetch_docs.sh otdocs
./retrieval/fetch_docs.sh otdocs-earlier earlier
Q="--queries retrieval/queries.json --queries retrieval/queries_heldout.json --queries retrieval/queries_heldout2.json"
python3 retrieval/check_queries.py --queries retrieval/queries_heldout2.json --opentitan otdocs
python3 retrieval/rank.py --method bm25 $Q --opentitan otdocs --out bm25.json
diff -u retrieval/results/all/bm25.json bm25.json

# The embedding model needs PyTorch and sentence-transformers.
pip install --index-url https://download.pytorch.org/whl/cpu torch==2.3.1
pip install -r retrieval/requirements-embed.txt
python3 retrieval/rank.py --method embedding $Q --opentitan otdocs --out embedding.json
python3 retrieval/evaluate.py bm25.json embedding.json $Q --strict --report report.md
diff -u retrieval/results/all/report.md report.md
python3 reports/retrieval_pairs.py bm25.json embedding.json $Q --out pairs.md
diff -u reports/retrieval_pairs.md pairs.md
```

The embedding scores may differ in the last decimal places on other CPUs; the ranks should not. The [retrieval README](retrieval/README.md) has the commands for the earlier question sets and the two-revision experiment.

## Reset-value review

```sh
./behavior/fetch_hw.sh opentitan-hw
python3 review/review.py scan --opentitan opentitan-hw --out scan.md --json scan.json
diff -u review/results/scan.md scan.md
python3 review/review.py cases --scan scan.json --out cases.md
diff -u review/results/cases.md cases.md
# With context attribution (v0.3.0)
python3 review/review.py scan --context --opentitan opentitan-hw --out scan_context.md --json scan_context.json
diff -u review/results/scan_context.json scan_context.json
python3 review/review.py cases --scan scan_context.json --out cases_context.md
diff -u review/results/cases_context.md cases_context.md
```

## Table checks

```sh
./behavior/fetch_hw.sh opentitan-hw
python3 tables/check.py --opentitan opentitan-hw --out tables.md --json tables.json
diff -u tables/results/report.md tables.md
```

## Finding status across revisions

```sh
pip install hjson==3.1.0 mako==1.3.10 semantic_version==2.10.0 tabulate==0.10.0
./revisions/fetch.sh ot-earlier earlier
./revisions/fetch.sh ot-later later
python3 revisions/status.py --earlier ot-earlier --later ot-later --out status.md --json status.json
diff -u revisions/results/status.md status.md
```

Pointing `--later` at a newer master gives a newer status; findings it newly reports as not yet reverified need reading.

## Documentation claims

The checks run on the committed model answers, so they need no model:

```sh
pip install hjson==3.1.0 mako==1.3.10 semantic_version==2.10.0 tabulate==0.10.0
./csr/fetch_opentitan.sh opentitan-csr
python3 claims/sentences.py --opentitan opentitan-csr --out sentences.json
diff -u claims/results/prompt3/sentences.json sentences.json
python3 claims/names.py --opentitan opentitan-csr --out names/report.md
diff -u claims/results/names_all/report.md names/report.md
for d in claims/results/prompt*/; do
  n=$(basename "$d")
  python3 claims/check.py --opentitan opentitan-csr --sentences "$d/sentences.json" \
    --answers "$d/answers.json" --review "$d/review.json" --out "recheck/$n/check.md"
  diff -u "$d/check.md" "recheck/$n/check.md"
done
```

Re-running the model itself is described in the [claims README](claims/README.md#running); `claims/compare.py` compares the new answers with the committed ones. A second run on a fresh runner has given the same answers for all 202 sentences, byte for byte.

## Comparison reports

The numbers in [`reports/comparison-v0.3.0.md`](reports/comparison-v0.3.0.md) are generated, with the methods comparison they rest on, from the committed results of the steps above:

```sh
python3 reports/methods.py --out methods.md --json methods.json
diff -u reports/methods.md methods.md
python3 reports/baseline.py --out baseline.md
diff -u reports/baseline-v0.3.0.md baseline.md
```

The tables in [`reports/comparison-v0.2.0.md`](reports/comparison-v0.2.0.md) come from the v0.2.0 results (tag `v0.2.0`), the retrieval report above and `retrieval_pairs.py`.

## Reporting a re-run

If you re-run any of these, on any machine, please report it, whether it matched or not: open an issue with the [re-run report template](https://github.com/nfang-dev/opentitan-reference-cases/issues/new?template=rerun-report.md).
A report that something differs, or that a case's finding is wrong, is as useful as one that everything matched.
Each release lists the re-runs reported by others; none has been reported yet.
