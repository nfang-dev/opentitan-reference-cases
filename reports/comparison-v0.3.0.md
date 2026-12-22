# Baseline comparison and error analysis, v0.3.0

v0.3.0 adds three methods aimed at requirements the earlier ones could not read: specification tables, descriptions that run over several sentences or paragraphs, and successive revisions. This report compares them with the v0.2.0 baselines on the same OpenTitan revision ([`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7), 2026-11-03), and analyzes what every method still gets wrong or misses.

Every number below is generated from committed results by [`baseline.py`](baseline.py) into [`baseline-v0.3.0.md`](baseline-v0.3.0.md), which CI regenerates and compares; [`REPRODUCE.md`](../REPRODUCE.md) has the commands.

## What changed since v0.2.0

| | v0.2.0 | v0.3.0 |
|---|---|---|
| Reference cases | 20 cases, 99 claims | 31 cases in 23 modules, 144 claims (88 agree, 55 disagree, 1 unresolved) |
| Methods that find disagreements | name checks, reset-value review tool, AI model with checks | the same, plus the **table checks** ([`tables/`](../tables/README.md)) and **context attribution** in the review tool ([`review/`](../review/README.md#with-context-attribution-v030)) |
| Revisions | one statement quoted from an earlier revision (case 020) | every finding re-checked on an earlier revision and on master, and classified as persistent, resolved or not yet reverified ([`revisions/`](../revisions/README.md)) |
| Retrieval | BM25 and an embedding model on 108 questions | unchanged; analyzed here by where each miss came from |

## 1. Finding disagreements in the reference cases

| Method | Cases 001-020, v0.2.0 methods (baseline) | Cases 001-020, v0.3.0 methods | Cases 021-031 | All 31 cases |
|---|---:|---:|---:|---:|
| Name checks | 20 | 20 | 0 | 20 |
| Review tool (v0.2.0 rules) | 2 | 2 | 0 | 2 |
| Review tool with context | - | 2 | 0 | 2 |
| Table checks | - | 0 | 25 | 25 |
| AI model with checks | 0 | 0 | 0 | 0 |
| None of them | 7 | 7 | 1 | 8 |
| Disagreements in scanned documents | 28 | 28 | 26 | 54 |

What this shows:

- **On the v0.2.0 cases, the new methods find nothing the old ones missed.** The seven disagreements no method flagged in v0.2.0 are still unflagged. Context attribution finds more agreeing statements (section 2), not more disagreements, and none of the seven is a parameter or signal table row.
- **The table checks find a kind of error the other methods do not reach.** Interface tables describe parameters and ports, not registers, so the name checks, the review tool and the AI model report nothing on any of the 26 disagreements of cases 021 to 031. The table checks flag 25 of them. Those cases were chosen mostly from the table checks' findings, so the 25 measures the selection as much as the method; the fair measure is the scan of the whole documentation in section 3.
- **One new disagreement was found by reading, not by a method.** Case 031's Earl Grey OTP depth is in a generated package of a module that Earl Grey does not instantiate at the top level, which the table checks do not follow.

## 2. Reading reset and default values: the review tool with context

| | v0.2.0 rules (baseline) | With context |
|---|---:|---:|
| Statements found in the whole documentation | 12 | 22 |
| ... register and value taken correctly | 12 | 21 |
| Labeled reset-value claims: same outcome as the label | 4 | 10 |
| ... different outcome | 1 | 1 |
| ... not found | 10 | 4 |

The six labeled claims it now finds (002-C1, 002-C2, 016-C1, 016-C2, 016-C5, 017-C5) are sentences that give a default without naming a register: "By default, 512 tested symbols are used." after a sentence that names the window register, or "After reset, reading, writing and halting are enabled for all instances." after three sentences that name the three enable registers. The rules were written while looking at these sentences, so the labeled claims are not an unseen test; of the ten new statements, the two outside those sentences (rram_ctrl and spi_host) are both right, which is too few to measure precision on unseen text.

## 3. Scans of the whole documentation

| Method | Findings | Read as documentation errors | Other readings |
|---|---:|---:|---|
| Name checks (46 IPs) | 60 | 38 | link format 18, shorthand 3, not a register reference 1 |
| Table checks (39 tables, 477 checks) | 42 | 35 | inconsistent design declaration 5, not a disagreement 2 |
| Review tool, v0.2.0 rules (12 statements) | 4 | 4 | - |
| Review tool with context (22 statements) | 5 | 4 | wrong attribution 1 |

The table checks add 35 documentation errors that no earlier method reported, and 5 places where the documentation gives the intended type and the RTL declares another one of the same width. Of their 42 findings, 2 are not disagreements, so 40 of 42 (95%) point at a real mismatch; for the name checks, 38 of 60 are errors of content and 18 more are links in the wrong form.

## 4. Error analysis

### False alarms

| Method | False alarms in its findings | Cause |
|---|---:|---|
| Name checks | 4 of 60 | three deliberate shorthands for one field per channel; one match that is not a register reference |
| Table checks | 2 of 42 | a Type cell that describes rather than names a type ("packed struct"); a parameter of a submodule listed with the module |
| Review tool with context | 1 of 22 statements | a quantity derived from a register (two windows of `FIPS_WINDOW`, case 016-C4) attributed to the register itself |
| AI model with checks | all 12 of its disagreements (v0.1.1) | misreadings: a procedure step taken as a reset value, a condition taken as a value, a negation read the wrong way round ([`claims/`](../claims/README.md#results)) |

The rule-based methods' false alarms come from the form of the text (a shorthand, a description in a type column, a sentence about a derived quantity); the AI model's come from reading the wrong property into a sentence, which is why its claims are screened and none of its disagreements is reported as a finding.

### Misses

Eight disagreements in the cases are flagged by no method:

| Kind of requirement | Claims | What a check would need |
|---|---|---|
| Value that depends on the top-level configuration | 013-C2, 013-C3 | evaluating widths from top-level parameters, and knowing which text a template renders unchanged |
| Behavior: ports and state machine | 019-C2, 019-C3 | port names written in prose, and which inputs move a state machine |
| Statements that contradict each other | 004-C1 | comparing statements about the same operation with each other and with control logic |
| Table entry, value per instance below the top level | 014-C4 | following parameters through submodule instances |
| Table entry, value from a generated package | 031-C4 | taking a top level's value from a generated package |
| Range in prose | 018-C2 | arithmetic on a range and the register description's text |

Two of the eight (014-C4, 031-C4) are table entries that the table checks could reach by following parameters below the top level and into generated packages. The other six need checks of behavior, of several statements at once, or of values computed from the configuration: the multi-step and cross-IP checks the next stage of development is about.

### What the checks do not cover

The table checks evaluate only simple constants and only tables with a parameter or signal column. Of their 477 checks, 35 values were not evaluated (random netlist constants, "(see RTL)", expressions), 54 signal rows found no module (struct fields and submodule interfaces), and 14 Earl Grey values belong to modules instantiated below the top level. 176 of the 215 tables in the hand-written documents are of other kinds (register fields, error codes, timings) and are not checked.

### Retrieval: where the answer was not ranked first

| Method | Misses at rank 1 (of 108) | Top passage in the same document as the answer | Same module, other document | Other module | Answer not in the first 5 |
|---|---:|---:|---:|---:|---:|
| BM25 | 31 | 17 | 11 | 3 | 6 |
| Embedding model | 27 | 16 | 8 | 3 | 4 |

Most misses are near misses: the passage ranked first is in the document that holds the answer (17 and 16) or in another document of the same module (11 and 8), and only 3 for each method come from another module. Retrieval mostly finds the right place and ranks the wrong paragraph of it first, often prose that repeats the question's words above the table row or step that answers it (the v0.2.0 analysis of the second held-out set). This points at re-ranking within a module, for example by a cross-check of the candidate passages against the design, rather than at finding the module.

## 5. Findings at a later revision

| Source | Findings | Persistent | Resolved (read) | Not resolved (read) | Already there on 2026-05-01 |
|---|---:|---:|---:|---:|---:|
| Reference cases | 55 | 36 | 14 | 4 | 37 |
| Name checks | 38 | 31 | 7 | 0 | 34 |
| Table checks | 40 | 23 | 17 | 0 | 39 |
| Review tool | 4 | 3 | 1 | 0 | 4 |

Between the recorded revision and OpenTitan's master branch of 2026-12-21, about seven weeks, many findings were corrected upstream: 17 of the 40 table findings, 7 of the 38 name findings (4 of them because the design gained the registers the documentation already described) and 14 of the 55 case disagreements (the sources overlap). None of these corrections came through this repository; the table findings were never reported, and the repository's pull requests to OpenTitan are not merged. That maintainers corrected these same statements on their own is evidence, independent of this repository's readings, that the findings were real. It also shows why a finding needs a status: more than a third of the table findings were out of date seven weeks after they were recorded.

Most findings are old: nearly all table and name findings were already in the documentation on 2026-05-01, six months before the recorded revision.

## Limitations

- 31 cases and 108 retrieval questions are small sets, and the cases were not chosen at random: 001 to 004 from reading, 005 to 012 from the name checks, 013 to 020 from the retrieval questions, and 021 to 031 mostly from the table checks. Counts on the cases describe these cases, not the documentation.
- The context attribution rules were developed on the sentences of three labeled cases; their improvement on those cases is not a measurement on unseen text.
- The table checks' module choice and value evaluation are heuristics; every finding was read, but agreements were not, and a wrong module choice could hide a disagreement as "name not in design" or "module not identified".
- Matching a method's finding to a case claim is by line (`methods.py`); a finding on a claim's line may be about another property, which is why agreeing claims with another report on their lines are listed separately in [`baseline-v0.3.0.md`](baseline-v0.3.0.md).
- The readings of findings, of misses and of statuses on master are the author's, each recorded with the evidence it rests on; no second person has checked them.
- The retrieval methods are unchanged since v0.1.1; combining them, which v0.2.0 suggested, is still not evaluated.
