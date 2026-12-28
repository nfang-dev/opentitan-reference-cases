# OpenTitan reference cases

Reference cases that link a written requirement in [OpenTitan](https://github.com/lowRISC/opentitan)'s documentation to the design code that implements it.

Each case records, for one statement in a hand-written document:

- the statement, with file and line;
- the design evidence for the settings it describes, with file and line;
- which pieces of evidence are generated from the same input, and so are not independent;
- one **claim** per setting: what the statement says, what the design shows, and a recorded label (**agrees**, **disagrees** or **unresolved**);
- the conditions under which the claim applies, ambiguities, missing information and what is out of scope.

Every case is pinned to an OpenTitan revision and comes with a script that anyone can run to confirm each piece of evidence and recompute each claim's outcome.
The cases are meant to serve as labeled examples for evaluating later automated checks and requirement search.

[`REPRODUCE.md`](REPRODUCE.md) lists the command that regenerates every published result. If you re-run any of them, please report it with the [re-run report](https://github.com/nfang-dev/opentitan-reference-cases/issues/new?template=rerun-report.md), whether it matched or not.

## Cases

| Case | Module | Statement | Claims |
|---|---|---|---|
| [001](cases/001-pinmux-mio-outsel-reset/README.md) | pinmux | MIO output select value after reset | 2 agree, 1 disagrees |
| [002](cases/002-csrng-int-state-enables-reset/README.md) | csrng | Internal-state read, write and halt enables after reset | 2 agree, 1 unresolved |
| [003](cases/003-pinmux-pad-sleep-enable-reset/README.md) | pinmux | Pad sleep behavior enable after reset | 2 agree (control case) |
| [004](cases/004-keymgr-dpe-root-key-reload/README.md) | keymgr_dpe | Loading the creator root key again before the next reset | 2 agree, 1 disagrees |
| [005](cases/005-uart-break-status/README.md) | uart | Reading the current line-break status | 2 agree, 2 disagree |
| [006](cases/006-otbn-start-command/README.md) | otbn | The value written to CMD to start an operation | 1 agrees, 3 disagree |
| [007](cases/007-kmac-mode-and-squeeze/README.md) | kmac | The register that holds the hashing mode, and the squeeze status bit's name | 2 agree, 2 disagree |
| [008](cases/008-flash-ctrl-integrity-error-registers/README.md) | flash_ctrl | Where transmission integrity errors are recorded | 4 agree, 3 disagree |
| [009](cases/009-alert-handler-class-config-names/README.md) | alert_handler | Register and field names in the class configuration steps | 4 agree, 6 disagree |
| [010](cases/010-spi-host-error-status/README.md) | spi_host | The error status bits for programming violations | 3 agree, 1 disagrees |
| [011](cases/011-i2c-format-fifo-and-timing-fields/README.md) | i2c | Format FIFO fields, the stop setup time and the format FIFO threshold | 4 agree, 2 disagree |
| [012](cases/012-aon-timer-register-facts/README.md) | aon_timer | Wake-up timer and watchdog register facts (control case) | 5 agree, 1 disagrees |
| [013](cases/013-alert-handler-ping-timer-lfsr/README.md) | alert_handler | How the ping timer uses its LFSR in Earl Grey | 3 agree, 2 disagree |
| [014](cases/014-prim-ram-scr-prince-rounds/README.md) | prim | PRINCE half rounds for Earl Grey's scrambled memories | 3 agree, 1 disagrees |
| [015](cases/015-rv-plic-priority-and-claims/README.md) | rv_plic | Priority threshold, tie-breaking, claims and edge handling (control case) | 6 agree |
| [016](cases/016-entropy-src-default-windows/README.md) | entropy_src | Default health-test windows, alert threshold, seed reads and FIFO depth (control case) | 7 agree |
| [017](cases/017-pattgen-limits/README.md) | pattgen | Pattern length, repetitions, pre-divider and inactive level (control case) | 5 agree |
| [018](cases/018-hmac-digest-registers-and-error-codes/README.md) | hmac | Digest registers per digest size, and error codes | 5 agree, 1 disagrees |
| [019](cases/019-lc-ctrl-escalation-and-fsm/README.md) | lc_ctrl | Escalation channels, FSM states and the transition limit | 5 agree, 2 disagree |
| [020](cases/020-sram-ctrl-memsizeram-unit/README.md) | sram_ctrl | The unit of MemSizeRam, before and after a documentation fix | 2 agree, 1 disagrees (resolved) |
| [021](cases/021-aes-key-sideload-port-type/README.md) | aes | The type of the key sideload port, across three revisions | 2 agree, 1 disagrees |
| [022](cases/022-lc-ctrl-signal-directions-and-types/README.md) | lc_ctrl | Directions and types in the signal table | 2 agree, 4 disagree |
| [023](cases/023-lc-ctrl-parameter-defaults-and-earl-grey-values/README.md) | lc_ctrl | Parameter defaults and Earl Grey's values | 1 agrees, 3 disagree |
| [024](cases/024-rv-core-ibex-cfg-port-directions/README.md) | rv_core_ibex | One table, two directions for the same port | 2 agree, 2 disagree |
| [025](cases/025-bkdr-loader-number-of-targets/README.md) | bkdr_loader | The number of RAM targets | 1 agrees, 2 disagree |
| [026](cases/026-sram-ctrl-instr-exec-and-ifetch-type/README.md) | sram_ctrl | InstrExec in Earl Grey, and the type of the fetch-enable input | 1 agrees, 2 disagree |
| [027](cases/027-prim-alert-asyncon-defaults/README.md) | prim | The default of AsyncOn in the alert sender and receiver | 1 agrees, 1 disagrees |
| [028](cases/028-prim-flash-port-names/README.md) | prim | Port names and directions of the flash wrapper | 2 agree, 4 disagree |
| [029](cases/029-rom-ctrl-parameter-names-and-size/README.md) | rom_ctrl | Scrambling parameter names and the ROM size | 2 agree, 2 disagree |
| [030](cases/030-alert-handler-edn-types-and-counter-widths/README.md) | alert_handler | EDN port types and counter widths | 2 agree, 3 disagree |
| [031](cases/031-otp-macro-interface-parameters/README.md) | otp_ctrl | The parameters of the OTP macro interface | 3 agree, 2 disagree |

31 cases in 23 modules, 144 claims: 88 agree, 55 disagree, 1 unresolved. Cases 001 to 004 came from reading the documentation; cases 005 to 012 were chosen from the findings of the name checks in [`claims/`](claims/README.md), so most of their disagreements are wrong names. Each case also records the statements around the finding that agree with the design.

Cases 013 to 020 were added for v0.2.0 to cover other kinds of statement: values that depend on the top-level configuration (013, 014), behavior decided by a comparison operator or a handshake (015, 019), numbers in prose with different units (016), limits that follow from field widths (017), table entries (014, 018), state names (019), and a statement that changed between two revisions of the documentation (020). Four of them were found while writing or reviewing the retrieval questions; four are control cases or mostly control cases, kept to show what agreeing statements look like.

Cases 021 to 031 were added for v0.3.0 from the [table checks](tables/README.md): parameter defaults and the values Earl Grey passes (023, 025, 026, 029, 031), port names, directions and types (022, 024, 028, 030), a table row covering two modules with different defaults (027), and a row whose link was updated when the design changed but whose type was not (021). Five of them were corrected, fully or in part, on OpenTitan's master branch by 2026-12-21; each case's Status section says which.

All cases use OpenTitan revision [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03). Cases 020 and 021 also quote the documentation at the earlier revision [`63c8a5025a0b`](https://github.com/lowRISC/opentitan/tree/63c8a5025a0b02f50c3502e8ae0653cfd4a36ff9) (2026-05-01).

## Method

1. **Choose a statement** in a hand-written (not generated) document about something the design implements: a setting's value after reset, a field or register, a parameter or a port in an interface table, a limit, or a rule the logic follows.
2. **Freeze the revision** of OpenTitan used for the case.
3. **Identify the settings** the statement covers and translate the statement into a value for each, recording any parameter the translation depends on.
4. **Locate the design evidence**: the register definition, every generated register flop, and the logic that gives the value its meaning. If a setting the statement names does not exist, record that as evidence too.
5. **Record what is generated from the same input.** In OpenTitan, `reggen` produces both the register RTL and `registers.md` from one `.hjson` file, so their agreement is expected and is not treated as independent evidence.
6. **Label each claim** as agrees, disagrees or unresolved, and record the conditions, ambiguities, missing information and what is out of scope. Check the history of the documents before labeling a mismatch, since documentation can describe work that is not merged yet.
7. **Write `case.json`** and confirm it with `tools/check_case.py`.

A statement that changed between two revisions of the documentation can be quoted at the earlier revision (`"revision": "earlier"` in `case.json`); `check_case.py` locates it in a checkout of that revision and compares it with the design at the case's own revision (case 020).

[`docs/method-notes.md`](docs/method-notes.md) records what had to change in the method when it was applied to a second and a third module.

## Re-running the cases

Requires Python 3.10 or newer and git; no other dependencies.

```sh
# Fetch only the OpenTitan files the cases refer to, at the recorded revisions (a few MB).
./tools/fetch_opentitan.sh opentitan
./tools/fetch_opentitan.sh --earlier opentitan-earlier

# Confirm every piece of evidence and recompute every claim.
python3 tools/check_case.py cases/*/case.json --opentitan opentitan --earlier opentitan-earlier
```

`check_case.py` exits with 0 when all evidence is confirmed and every outcome matches its recorded label, and with 2 when a case needs review: evidence cannot be found at the given checkout, or an outcome no longer matches its label (for example, after the documentation is fixed upstream).
With `--fail-on-inconsistency` it exits with 1 when any claim does not agree.
If the checkout is at a different revision, the script searches for each quoted line and reports where it moved.

## Tests

```sh
python3 -m unittest discover -s tests -v
# Also check the cases against a real checkout:
OPENTITAN_DIR=opentitan OPENTITAN_EARLIER_DIR=opentitan-earlier python3 -m unittest discover -s tests -v
```

CI runs both on every push.

## Upstream

- Case 001: documentation fix proposed in [lowRISC/opentitan#32161](https://github.com/lowRISC/opentitan/pull/32161). On 2026-11-19, OpenTitan's master branch corrected the same table entry in commit [`0a235665`](https://github.com/lowRISC/opentitan/commit/0a235665e9dc22691f0d3bd7b68237cb6077eabf) ("[pinmux,doc] Fix the MIO_OUTSEL default and the MIO_PERIPH_INSEL link"), which does not refer to the pull request. On master the case's evidence is no longer found, so `check_case.py` reports it as needing review, as intended.
- Case 002: no change proposed; the documentation may describe work in progress. On OpenTitan's master branch of 2026-11-16, the design has the `INT_STATE_WRITE_ENABLE` register the documentation describes, with reset value 0x7 (enabled for all instances).
- Case 004: documentation fix proposed in [lowRISC/opentitan#32203](https://github.com/lowRISC/opentitan/pull/32203). The sentence is still on master as of 2026-12-21.
- Cases 005 to 012: found by the name checks in [`claims/`](claims/README.md); the statements that disagree are still present on master as of 2026-11-16; not reported upstream.
- Cases 013, 014, 018 and 019: not reported upstream. On master as of 2026-12-21, case 019's escalation section has been rewritten and agrees with the design; the statements of 013, 014 and 018 are still there.
- Cases 021 to 031: not reported upstream. On master as of 2026-12-21, the disagreements of 021, 023, 026 and 031 and three of 022's four are corrected; those of 024, 025, 027, 028, 029 and 030 are still there.
- Case 020: already corrected at the recorded revision.

[`revisions/`](revisions/README.md) re-checks every finding of the repository on master and gives its status: persistent, resolved, or not yet reverified.

## Table checks

[`tables/`](tables/README.md) checks the parameter and signal tables of the hand-written documentation against the RTL: each parameter's default and the value each Earl Grey instance passes, and each port's name, direction and type. On 39 tables (477 checks) it found 42 mismatches; read one by one, 35 are documentation errors, 5 are ports the RTL declares with an unexpected type of the same width, and 2 are not disagreements. None of the earlier methods reaches these tables, and 17 of the 35 errors were corrected on OpenTitan's master branch within seven weeks, without being reported.

## Findings across revisions

[`revisions/`](revisions/README.md) re-runs every check on an earlier revision (2026-05-01) and on OpenTitan's master branch (2026-12-21), and classifies each finding at the recorded revision as persistent, resolved, or not yet reverified; the ones no longer reported were read, and the readings are recorded. Most findings were already there six months before the recorded revision; many table and case findings were corrected upstream after it.

## Behavior check

[`behavior/`](behavior/README.md) simulates the Earl Grey pinmux with Verilator and cocotb to observe the pad outputs after reset that case 001 is about, and shows that the check fails on a copy of the design with the reset value changed.

## Register tests on complete IPs

[`csr/`](csr/README.md) simulates complete OpenTitan IPs with Verilator and cocotb and checks that their registers behave as the register description says: reset values, access types, lock registers and the alert test register. Expected behavior comes from OpenTitan's own register tool, and each run also checks that deliberately inserted faults are detected. It covers uart, gpio, rv_timer, aon_timer and i2c so far.

## Documentation claims, read by an AI model and checked by programs

[`claims/`](claims/README.md) lets an open-weights language model, run on a CPU in CI, read the hand-written documentation of the same five IPs and state which register facts each sentence gives (reset value, access type, width, lock). Programs then check every claim against the register description, and every claim is reviewed against its sentence, so the report says how often the model reads correctly. The model found all 17 facts the documents state, all of which agree with the description, but most of its other claims were wrong: the checks rejected most of them, and every disagreement it raised was a misreading. Name checks that need no model found six fields and links in the documentation that do not exist in the description. Run on all 46 IPs with a register description, they found 37 register or field names that the description does not have, 32 of them still on OpenTitan's master branch, plus one link to the wrong register and 18 links in the wrong form.

## Reset-value review

[`review/`](review/README.md) puts the steps together for one kind of question, a register's value after reset: it finds the passages that answer the question, picks out the statements that give a value, looks up the register's reset value in the design, compares them, and writes a report with every source.
It is evaluated against the labeled cases and on every statement in the documentation. With `--context` (v0.3.0) it also attributes statements that name no register from their paragraph and heading: 22 statements instead of 12, and 10 of the 15 labeled reset-value claims instead of 4.

## Retrieval comparison

[`retrieval/`](retrieval/README.md) compares a keyword method (BM25) with a locally run text-embedding model on finding the passage in OpenTitan's documentation that answers a question about a setting, using the statements from these cases and further questions. On 108 questions, 38 of them written for v0.2.0 before either method was run on them, BM25 puts a correct passage first for 77 and the embedding model for 81; neither is shown to be better.

## Comparison reports

[`reports/comparison-v0.3.0.md`](reports/comparison-v0.3.0.md) compares the v0.3.0 methods with the v0.2.0 baselines on the 31 reference cases and on the whole documentation, and analyzes the false alarms and misses of every method, where the retrieval methods go wrong, and what happened to the findings on a later revision. [`reports/comparison-v0.2.0.md`](reports/comparison-v0.2.0.md) is the v0.2.0 comparison.

## License

Apache-2.0. Copyright 2026 Nan Fang.
The cases and results quote short excerpts of OpenTitan's documentation and design files, which are also Apache-2.0, each with its file, line and revision; [NOTICE](NOTICE) gives OpenTitan's attribution. No OpenTitan file is copied into this repository.
Not affiliated with or endorsed by lowRISC or the OpenTitan project.
