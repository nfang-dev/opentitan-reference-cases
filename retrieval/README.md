# Retrieval comparison

Given a question a reviewer might ask about a setting in the design, can a search method find the passage in OpenTitan's hand-written documentation that answers it?
This directory compares two methods on the same questions, the same documents and the same scoring:

- **BM25**, a standard keyword ranking (implemented in `rank.py` with the Python standard library);
- a **text-embedding model** run locally on CPU (`BAAI/bge-small-en-v1.5` at model revision `5c38ec7c`, through `sentence-transformers`), ranking passages by cosine similarity.

The results are in [`results/report.md`](results/report.md), [`results/extended/report.md`](results/extended/report.md), [`results/all/report.md`](results/all/report.md) (all 108 questions) and [`results/two_revisions/report.md`](results/two_revisions/report.md).

## Results

At OpenTitan revision `0ea5236fe749`, on 27 questions:

| Method | Recall@1 | Recall@5 | MRR@10 |
|---|---|---|---|
| BM25 | 20/27 | 25/27 | 0.829 |
| Embedding model | 21/27 | 26/27 | 0.855 |

With 27 questions, a difference of one question is not evidence that either method is better.
Per-group and per-question results, and the questions each method missed, are in the report.

## Held-out questions

The 27 questions were written while the methods were being set up.
[`queries_heldout.json`](queries_heldout.json) adds 43 questions written after the methods and their parameters were fixed, 20 modules that the earlier questions do not use: uart, i2c, gpio, rv_timer, aon_timer, kmac, flash_ctrl, rom_ctrl, adc_ctrl, pwrmgr, rv_core_ibex, rv_dm, ac_range_check, racl_ctrl, dma, mbx, ascon, soc_dbg_ctrl, usbdev and tlul.
Neither method was changed afterwards.
Their targets were checked in the same way: every target read against the source, and every passage either method ranked in its first three read, with the ones that state part of an answer added (83 targets in total).

On all 70 questions at the current revision ([`results/extended/report.md`](results/extended/report.md)):

| Method | Questions | Recall@1 | Recall@5 | MRR@10 |
|---|---|---|---|---|
| BM25 | 43 held-out | 33/43 | 40/43 | 0.834 |
| Embedding model | 43 held-out | 33/43 | 41/43 | 0.852 |
| BM25 | all 70 | 53/70 | 65/70 | 0.832 |
| Embedding model | all 70 | 54/70 | 67/70 | 0.853 |

On the held-out questions the two methods put a correct passage first equally often, and the embedding model has one more within the first five.
Both methods do about as well on the held-out questions as on the first 27 (a correct passage first for 77% of held-out questions with each method, against 74% for BM25 and 78% for the embedding model on the first 27). With these numbers, neither method is shown to be better.

## Second held-out set (v0.2.0)

[`queries_heldout2.json`](queries_heldout2.json) adds 38 questions, N01 to N38, written on 2026-11-28 and committed ([`db92a91`](https://github.com/nfang-dev/opentitan-reference-cases/commit/db92a9126783c12477c590c7340b6b0be125418c)) before either method was run on them. Neither method was changed.
They are about 14 modules, mostly ones with at most two earlier questions (entropy_src, hmac, i3c, lc_ctrl, otp_ctrl, pattgen, rv_plic, alert_handler, rram_ctrl, aes, clkmgr, pwm, cheriot_mem_sys and prim), and each records a kind, chosen to cover the requirement types the development plan names next: 8 whose answer is in a table, 3 about state names, 3 about cycle counts or rates, 3 about defaults, 2 about how an output pin is driven, 3 about procedures, 4 that ask two things answered in different paragraphs, 8 about a single value and 4 about behavior.

The targets were checked in the same way as before (2026-11-29): every target read against the source, and every passage either method ranked in its first three read, with the ones that state part of an answer added. The questions were written with 55 targets; the review added 26, for 81.
Before the review, with the targets as first written, BM25 had 22/38 at Recall@1 and 34/38 at Recall@5, and the embedding model 26/38 and 35/38.

On all 108 questions ([`results/all/report.md`](results/all/report.md)):

| Method | Questions | Recall@1 | Recall@5 | MRR@10 |
|---|---|---|---|---|
| BM25 | 38 second held-out | 24/38 | 37/38 | 0.761 |
| Embedding model | 38 second held-out | 27/38 | 37/38 | 0.827 |
| BM25 | all 108 | 77/108 | 102/108 | 0.807 |
| Embedding model | all 108 | 81/108 | 104/108 | 0.844 |

The first 70 questions are ranked exactly as in v0.1.1, so their numbers are unchanged.
The second held-out set is harder than the first: a correct passage first for 63% (BM25) and 71% (embedding model) of its questions, against 77% for both on the first held-out set.
Questions whose answer is in a table are the hardest kind for both methods (4/8 and 5/8 at Recall@1); the report gives every kind.

The two methods put a correct passage first for different questions: on all 108, 10 only with BM25 and 14 only with the embedding model (an exact McNemar test gives p = 0.54; on the second held-out set, 3 and 6, p = 0.51). Neither is shown to be better, and a correct passage is first for at least one of them on 91 of 108 questions.

What ranked above the answer, on the second held-out set:

- A passage in the same section that names the topic but not the answer: a model of the noise source used in verification (N01), the table for the other bus type directly above the one asked about (N07), a module overview (N35), and a parameter table (N38).
- Prose that uses the question's words, ranked above the table row that answers it (N07, N08, N35).
- For "how do I" questions, an overview of the feature above the steps (N25, N34).
- N09, the only question without a correct passage in either method's first five: the I3C target interface document lists ENTDAA among the supported commands, while the implementation status page says the target does not implement it. Both methods rank the first document first, which gives the wrong answer for the current design.

## Two revisions: outdated passages

A reviewer may have older documentation at hand, and a search index may hold several versions.
The second experiment asks whether a method returns the earlier answer when an earlier revision's documentation is also searchable.

- Earlier revision: `63c8a5025a0b` (2026-05-01). Its passages whose text differs from the current revision are added to the corpus: 371 passages, for 3,350 in total. Passages with identical text are not added, since they give the same answer.
- [`queries_changed.json`](queries_changed.json) holds 8 questions whose documented answer changed between the two revisions (keymgr_dpe, otbn, spi_device, sram_ctrl, spi_host). Each lists target passages at the current revision and the outdated passages at the earlier revision that give the earlier answer. They were chosen from a line-by-line comparison of the two revisions' documentation, limited to statements about settings whose meaning changed. Every passage either method ranked in its first three was read; three target passages and two outdated passages were added this way.
- All 35 questions (the 27 above and these 8) are run on this corpus. Only passages of the current revision count as correct.

| Method | Recall@1 | Recall@5 | MRR@10 | Earlier answer ranked above the current one (of 8) | First result from the earlier revision (of 35) |
|---|---|---|---|---|---|
| BM25 | 24/35 | 33/35 | 0.796 | 3 (V01, V05, V08) | 3 |
| Embedding model | 25/35 | 34/35 | 0.821 | 2 (V05, V08) | 3 |

Both methods ranked the earlier answer first for V05 (spi_device dummy cycles) and V08 (whether spi_host keeps a separate `CONFIGOPTS` per chip select).
Neither method uses the revision a passage comes from, so when outdated documentation is indexed, ranking by text alone can return it first.

### Using the revision

With `--earlier-last`, `rank.py` ranks every passage of the current revision above every passage of the earlier revision, and within each by score (methods `bm25+revision` and `embedding+revision`):

| Method | Recall@1 | Recall@5 | MRR@10 | Earlier answer ranked above the current one (of 8) | First result from the earlier revision (of 35) |
|---|---|---|---|---|---|
| BM25 + revision | 26/35 | 33/35 | 0.835 | 0 | 0 |
| Embedding model + revision | 28/35 | 34/35 | 0.869 | 0 | 0 |

No outdated passage is ranked first any more, and Recall@1 rises by 2 (BM25) and 3 (embedding model) questions.
This needs two pieces of information that a real search index may not have: which revision each passage comes from, and which revision applies to the design under review.
Here both are given; how to obtain them is not tested.
The full results are in [`results/two_revisions/report.md`](results/two_revisions/report.md).

While checking V01, a conflict inside the current revision turned up: `hw/ip/keymgr_dpe/doc/theory_of_operation.md` line 85 says "The latching of the root key can only happen once until the keymgr_DPE is reset.", while line 145 says the latching can be repeated with the load root key operation unless locked, and the design defines that operation and `LOAD_ROOT_KEY_LOCK` (`keymgr_dpe.hjson`).
Line 85 counts neither as a target nor as an outdated passage. It is recorded as [case 004](../cases/004-keymgr-dpe-root-key-reload/README.md).

## Corpus

`corpus.py` builds the passages from an OpenTitan checkout at the revision recorded in `queries.json` (`0ea5236fe749`, 2026-11-03):

- every Markdown file under `hw/ip/` and `hw/ip_templates/`;
- for documents that exist only as templates (`*.md.tpl`), the rendered copy for Earl Grey, or for Darjeeling or English Breakfast when Earl Grey has none;
- excluding `registers.md` (generated from the register description), `checklist.md`, `dv/` directories and symbolic links, and leaving out every block between `BEGIN CMDGEN` and `END CMDGEN` markers (also generated).

Files are split at headings, and sections into passages of at most 1200 characters at paragraph boundaries.
Each passage keeps its file and line range.
The indexed text is the module name, file name, heading chain and passage, with Markdown links reduced to their text; both methods index the same text.
At the recorded revision the corpus has 2979 passages from 198 files.

## Queries

`queries.json` holds 27 questions in three groups:

| Group | Questions | What they test |
|---|---|---|
| case | 4 | The statements checked in reference cases 001 to 003. |
| renamed | 4 | The question uses the register or field name the design defines; the passage that answers it uses an older or different name (for example `IO_MEAS_CTRL_EN` in the design, `IO_MEASURE_CTRL` in the documentation). |
| general | 19 | Reset values, defaults and configuration in other modules. |

Each question lists one or more target passages (file, line range and a short quote that must appear in that range), 44 in total.
`check_queries.py` confirms every target against a checkout.

The targets were first chosen by reading the documentation, and then checked (2026-11-05, recorded under `review` in `queries.json`):

- every target passage was read against the source text at the recorded revision and confirmed to answer its question;
- every passage that either method ranked in its first three for a question, but that was not a target, was read (pooling), and the ones that state at least part of the answer were added as targets: seven passages, for Q01, Q05, Q13, Q15, Q24 and Q27 (two).

A passage counts as answering if it states at least part of the answer; for example, for a question with two parts, a passage that answers one part.
Q05 and Q08 were moved from the renamed group to the general group, because a passage that uses the design's name also answers each of them.

## Scoring

A returned passage is correct if it is in the same file as a target passage and their line ranges overlap.
`evaluate.py` reports, overall and per group, with the number of questions as the denominator:

- Recall@1: questions whose first result is correct;
- Recall@5: questions with a correct result in the first five;
- MRR@10: the mean of 1/rank of the first correct result in the first ten (0 if none);

and, for each question, the rank of the first correct result and, where there is none in the top five, what was returned first.

## Re-running

```sh
# Fetch only the documentation files, at the recorded revision (about 11 MB).
./retrieval/fetch_docs.sh otdocs

python3 retrieval/check_queries.py --opentitan otdocs
python3 retrieval/rank.py --method bm25 --opentitan otdocs --out retrieval/results/bm25.json

# The embedding method needs PyTorch and sentence-transformers:
pip install --index-url https://download.pytorch.org/whl/cpu torch==2.3.1
pip install -r retrieval/requirements-embed.txt
python3 retrieval/rank.py --method embedding --opentitan otdocs --out retrieval/results/embedding.json

python3 retrieval/evaluate.py retrieval/results/bm25.json retrieval/results/embedding.json \
  --strict --report retrieval/results/report.md

# Two revisions: also fetch the earlier documentation and pass both query files.
./retrieval/fetch_docs.sh otdocs-earlier earlier
Q="--queries retrieval/queries.json --queries retrieval/queries_changed.json"
python3 retrieval/check_queries.py $Q --opentitan otdocs --earlier otdocs-earlier
python3 retrieval/rank.py --method bm25 $Q --opentitan otdocs --earlier otdocs-earlier \
  --out retrieval/results/two_revisions/bm25.json
python3 retrieval/rank.py --method embedding $Q --opentitan otdocs --earlier otdocs-earlier \
  --out retrieval/results/two_revisions/embedding.json
python3 retrieval/rank.py --method bm25 $Q --opentitan otdocs --earlier otdocs-earlier \
  --earlier-last --out retrieval/results/two_revisions/bm25_revision.json
python3 retrieval/rank.py --method embedding $Q --opentitan otdocs --earlier otdocs-earlier \
  --earlier-last --out retrieval/results/two_revisions/embedding_revision.json
python3 retrieval/evaluate.py retrieval/results/two_revisions/*.json $Q --strict \
  --report retrieval/results/two_revisions/report.md

# Original and held-out questions together.
H="--queries retrieval/queries.json --queries retrieval/queries_heldout.json"
python3 retrieval/check_queries.py --queries retrieval/queries_heldout.json --opentitan otdocs
python3 retrieval/rank.py --method bm25 $H --opentitan otdocs --out retrieval/results/extended/bm25.json
python3 retrieval/rank.py --method embedding $H --opentitan otdocs \
  --out retrieval/results/extended/embedding.json
python3 retrieval/evaluate.py retrieval/results/extended/*.json $H --strict \
  --report retrieval/results/extended/report.md

# All 108 questions, with the second held-out set.
A="$H --queries retrieval/queries_heldout2.json"
python3 retrieval/check_queries.py --queries retrieval/queries_heldout2.json --opentitan otdocs
python3 retrieval/rank.py --method bm25 $A --opentitan otdocs --out retrieval/results/all/bm25.json
python3 retrieval/rank.py --method embedding $A --opentitan otdocs --out retrieval/results/all/embedding.json
python3 retrieval/evaluate.py retrieval/results/all/bm25.json retrieval/results/all/embedding.json $A \
  --strict --report retrieval/results/all/report.md
```

Each result file records the method and its parameters (for the embedding model, the resolved model revision and library versions), the OpenTitan revision, a hash of the corpus and a hash of the questions.
With `--strict`, `evaluate.py` refuses to compare results produced from different revisions, corpora or questions.

CI re-checks every target passage, re-runs BM25 and compares it with the committed results on every push.
The embedding method runs in a separate workflow when files in this directory change.
A second run with the pinned model revision ([run 41979669877](https://github.com/nfang-dev/opentitan-reference-cases/actions/runs/41979669877)) returned the same ten passages in the same order for every question as the committed results, with scores differing by at most 0.000001. A further run on 2026-11-29 ([run 46206673312](https://github.com/nfang-dev/opentitan-reference-cases/actions/runs/46206673312)) again gave the same rankings for every question of all four committed result sets, with a few scores differing in the sixth decimal place.

## Limitations

- The set is small (108 questions in all), so differences of a few questions between methods are not meaningful.
- The questions were written after reading the documentation, which may make their wording closer to the target passages than a real reviewer's would be. This applies to the held-out questions too; what they hold out is the methods, not the documents.
- The two-revision experiment uses one earlier revision and 8 questions whose answer changed, so it shows that outdated passages can be ranked first, not how often this happens in general.
- One embedding model and one keyword method are compared; no reranking or language model is used.
- A passage that answers a question but is not listed as a target counts as wrong. Pooling covers the first three results of these two methods only; another method could surface further answering passages. Pooling also favors the two methods compared: on the second held-out set it added 26 targets to the 55 written first.
