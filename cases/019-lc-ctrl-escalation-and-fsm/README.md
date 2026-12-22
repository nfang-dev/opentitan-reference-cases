# Case 019: lc_ctrl: escalation channels, FSM states and the transition limit

| | |
|---|---|
| Module | `lc_ctrl` (life cycle controller) |
| Setting | How the controller reacts to its two escalation inputs, how its FSM is encoded and protected, and how many transitions it allows |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | Five statements agree; the section Escalation Handling describes an escalation channel the design does not have |
| Machine-readable record | [`case.json`](case.json) |

## Question

Two sections of the theory of operation describe the life cycle controller's response to escalation from the alert handler, and others describe its FSM encoding and transition limit. Do they match the RTL?

C6 records a count and C7 a Hamming distance; the other settings are recorded as `1` if the statement holds and `0` if it does not.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/ip/lc_ctrl/doc/theory_of_operation.md:80` | "The life cycle controller contains two escalation paths that are connected to escalation severities 1 and 2 of the alert handler." |
| R2 | `hw/ip/lc_ctrl/doc/theory_of_operation.md:82` | "The two escalation paths are redundant, and both trigger the same mechanism." |
| R3 | `hw/ip/lc_ctrl/doc/theory_of_operation.md:437` | "When the first channel `esc_wipe_secrets` is asserted, the life cycle controller permanently asserts the `lc_escalate_en` life cycle signal." |
| R4 | `hw/ip/lc_ctrl/doc/theory_of_operation.md:439` | "Note that this first escalation action does not affect the life cycle state." |
| R5 | `hw/ip/lc_ctrl/doc/theory_of_operation.md:441` | "When the second channel `esc_scrap_state` is asserted, the life cycle controller moves the life cycle state into `EscalateSt` ..." |
| R6 | `hw/ip/lc_ctrl/doc/theory_of_operation.md:54` | "... the total amount of state transitions and transition attempts is limited to 24." |
| R7 | `hw/ip/lc_ctrl/doc/theory_of_operation.md:448` | "... each state is encoded as a 16bit word with a minimum Hamming distance of 5 w.r.t. any other state." |
| R8 | `hw/ip/lc_ctrl/doc/theory_of_operation.md:449` | "... if an erroneous encoding is detected, the life cycle FSM is immediately moved into the terminal `InvalidSt` ..." |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/ip/lc_ctrl/rtl/lc_ctrl.sv:62` | First escalation input, `esc_scrap_state0_tx_i`. |
| D2 | `hw/ip/lc_ctrl/rtl/lc_ctrl.sv:64` | Second escalation input, `esc_scrap_state1_tx_i`. |
| D3 | `hw/ip/lc_ctrl/rtl/lc_ctrl_fsm.sv:573` | Either input alone ... |
| D4 | `hw/ip/lc_ctrl/rtl/lc_ctrl_fsm.sv:574` | ... moves the FSM into `EscalateSt`. |
| D5 | `hw/ip/lc_ctrl/rtl/lc_ctrl.sv` | No escalation input named `esc_wipe_secrets`. |
| D6 | `hw/ip/lc_ctrl/rtl/lc_ctrl_fsm.sv:573` | Both escalation inputs move the FSM into `EscalateSt`, so neither leaves the state unchanged. |
| D7 | `hw/ip/lc_ctrl/rtl/lc_ctrl_state_pkg.sv:37` | The transition counter has 25 states, 0 to 24. |
| D8 | `hw/ip/lc_ctrl/rtl/lc_ctrl_pkg.sv:290` | "Minimum Hamming distance: 5" for the 16-bit FSM state encodings. |
| D9 | `hw/ip/lc_ctrl/rtl/lc_ctrl_fsm.sv:581` | On a state or token interface error, the FSM moves into `InvalidSt` (unless already escalated). |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | `lc_ctrl` has two escalation inputs, and either one alone triggers the same response (R1, R2) | 1 | 1 (D1, D2, D3, D4) | agrees |
| C2 | `lc_ctrl` has an escalation input named `esc_wipe_secrets` (R3) | 1 | 0 (D5) | disagrees |
| C3 | One of the two escalation inputs leaves the life cycle state unchanged (R4) | 1 | 0 (D6) | disagrees |
| C4 | An escalation input moves the FSM into `EscalateSt` (R5) | 1 | 1 (D3, D4) | agrees |
| C5 | On an erroneous state encoding the FSM moves into `InvalidSt` (R8) | 1 | 1 (D9) | agrees |
| C6 | Maximum number of transitions and transition attempts (R6) | 24 | 24 (D7) | agrees |
| C7 | Minimum Hamming distance between FSM state encodings (R7) | 5 | 5 (D8) | agrees |

## Which evidence is independent

D1 to D6, D8 and D9 are in hand-written RTL. D7 is in `lc_ctrl_state_pkg.sv`, which is generated from a template.
R1 to R8 are hand-written. No register description is involved.

## Finding

The transition limit, the FSM encoding, the move into `InvalidSt` and the escalation into `EscalateSt` agree with the design.
The section Escalation Handling does not. It describes a first channel, `esc_wipe_secrets`, that only asserts `lc_escalate_en` and leaves the life cycle state unchanged. The design has two redundant `esc_scrap_state` inputs, and either one moves the FSM into `EscalateSt`. The earlier section Security Escalation (R1, R2) describes the design correctly, so the document disagrees with itself; a reader of the later section would expect one escalation severity to leave the life cycle state alone, which it does not.

This is a disagreement about behavior, not only about a name. The name checks in `claims/` look only at register and field names, so they do not find it. It was found while writing retrieval question N12.

## Ambiguities

- R3 and R4 may describe an earlier version of the design in which the first channel only wiped secrets; the current design and R1 and R2 agree with each other.

## Missing information

This case reads the RTL; it does not simulate an escalation. It does not check whether `lc_escalate_en` is asserted in `EscalateSt` (lines 873 to 888 of `lc_ctrl_fsm.sv` hold the related assertions).

## Out of scope

- Which alert handler severities the two inputs are connected to (R1), which is a top-level connection.
- That `EscalateSt` clears at the next power cycle (line 442).

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/019-lc-ctrl-escalation-and-fsm/case.json
python3 tools/check_case.py cases/019-lc-ctrl-escalation-and-fsm/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 lc_ctrl has two escalation inputs, and either one alone triggers the same response (1 yes, 0 no): stated 1, design 1 (D1, D2, D3, D4) -> agrees
  C2 lc_ctrl has an escalation input named esc_wipe_secrets (1 yes, 0 no): stated 1, design 0 (D5) -> disagrees
  C3 one of the two escalation inputs leaves the life cycle state unchanged (1 yes, 0 no): stated 1, design 0 (D6) -> disagrees
  C4 an escalation input moves the FSM into EscalateSt (1 yes, 0 no): stated 1, design 1 (D3, D4) -> agrees
  C5 on an erroneous state encoding the FSM moves into InvalidSt (1 yes, 0 no): stated 1, design 1 (D9) -> agrees
  C6 maximum number of transitions and transition attempts: stated 24, design 24 (D7) -> agrees
  C7 minimum Hamming distance between FSM state encodings: stated 5, design 5 (D8) -> agrees

RESULT: 5 agree, 2 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

R3 and R4 are still present on OpenTitan's `master` branch as of 2026-11-28, and the case gives the same outcomes there. Not reported upstream.

On `master` as of 2026-12-21, the section Escalation Handling has been rewritten: it names the two escalation receivers `esc_scrap_state0` and `esc_scrap_state1` and says that either one moves the FSM into `EscalateSt`. R3 and R4 are gone, so the two disagreements are resolved there ([`revisions/`](../../revisions/README.md)).
