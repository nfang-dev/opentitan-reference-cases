# Case 015: rv_plic: priority threshold, tie-breaking, claims and edge handling

| | |
|---|---|
| Module | `rv_plic` (platform-level interrupt controller) |
| Setting | How a pending interrupt is compared with the threshold, chosen among equals, claimed, and protected from repeated edges |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | All six statements agree with the design (control case) |
| Machine-readable record | [`case.json`](case.json) |

## Question

The theory of operation states several rules about interrupt selection: a strict comparison with the threshold, the lowest ID among equal priorities, ID 0 when nothing is pending, and no new pending bit until completion. Does the RTL implement each rule as stated?

Each setting is recorded as `1` if the statement holds for the design and `0` if it does not.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/ip_templates/rv_plic/doc/theory_of_operation.md:17` | "ID 0 is reserved and represents no interrupt." |
| R2 | `hw/ip_templates/rv_plic/doc/theory_of_operation.md:28` | "RV_PLIC notifies a target of an interrupt only if it's priority is strictly greater than the target's threshold." |
| R3 | `hw/ip_templates/rv_plic/doc/theory_of_operation.md:29` | "... an interrupt with a priority is 0 is effectively prevented from causing an interrupt at any target ..." |
| R4 | `hw/ip_templates/rv_plic/doc/theory_of_operation.md:75` | "If two or more pending interrupts have the same priority, RV_PLIC chooses the one with lowest ID." |
| R5 | `hw/ip_templates/rv_plic/doc/theory_of_operation.md:49` | "Any new interrupt event between a bit in `IP` asserting and completing that interrupt is ignored." |
| R6 | `hw/ip_templates/rv_plic/doc/theory_of_operation.md:80` | "If no interrupt is pending (or all pending interrupts are disabled for the target) a read of `CC0` returns an ID of 0." |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/top_earlgrey/ip_autogen/rv_plic/rtl/rv_plic.sv:466` | Source 0 is assumed to be tied to 0 (`Irq0Tied_A`). |
| D2 | `hw/top_earlgrey/ip_autogen/rv_plic/rtl/rv_plic_target.sv:58` | `irq_d = (max_value > threshold_i) ? max_valid : 0`: a strict comparison. |
| D3 | `hw/ip/prim/rtl/prim_max_tree.sv:86` | The higher-index child of the tree wins only if its priority is strictly greater, so a tie keeps the lower index. |
| D4 | `hw/ip/prim/rtl/prim_max_tree.sv:128` | The reference model behind the assertion `MaxIndexComputation_A` scans from the highest index down with `>=`, so the lowest index wins a tie. |
| D5 | `hw/top_earlgrey/ip_autogen/rv_plic/rtl/rv_plic_gateway.sv:91` | A new request sets `IP` only when the interrupt is not active (`set & ~ia`). |
| D6 | `hw/top_earlgrey/ip_autogen/rv_plic/rtl/rv_plic_gateway.sv:104` | An interrupt stays active until completion. |
| D7 | `hw/top_earlgrey/ip_autogen/rv_plic/rtl/rv_plic_target.sv:59` | The claimed ID is 0 when no enabled interrupt is pending. |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | Source 0 never raises an interrupt (R1) | 1 | 1 (D1) | agrees |
| C2 | A target is notified only if the priority is strictly greater than its threshold (R2) | 1 | 1 (D2) | agrees |
| C3 | An interrupt with priority 0 never notifies a target (R3) | 1 | 1 (D2) | agrees |
| C4 | Among pending interrupts of equal priority, the lowest ID is chosen (R4) | 1 | 1 (D3, D4) | agrees |
| C5 | A new request between assertion and completion of an interrupt is ignored (R5) | 1 | 1 (D5, D6) | agrees |
| C6 | A claim returns ID 0 when no enabled interrupt is pending (R6) | 1 | 1 (D7) | agrees |

## Which evidence is independent

D1, D2 and D5 to D7 are in RTL that `topgen` renders for Earl Grey from hand-written templates; D3 and D4 are in the hand-written `prim_max_tree`.
R1 to R6 are hand-written. No register description is involved.

## Finding

All six statements agree with the design.

This is a control case. Most earlier cases compare register names and values; here every statement is about behavior: a comparison operator, a tie-breaking rule and a handshake. Each rule is decided by one or two lines of RTL, and each one holds.

## Ambiguities

- D1 is an assumption on the input, not logic that ignores source 0: the design relies on the integration tying it to 0, as R1's next sentence asks.

## Missing information

This case reads the RTL; it does not simulate the interrupt controller. C3 follows from C2 because the threshold is unsigned.

## Out of scope

- That a target can suppress all interrupts by setting its threshold to the maximum priority (lines 30 and 31), which follows from C2.
- The choice between level and edge triggering (`LevelEdgeTrig`), which is an integration parameter.

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/015-rv-plic-priority-and-claims/case.json
python3 tools/check_case.py cases/015-rv-plic-priority-and-claims/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 source 0 never raises an interrupt (1 yes, 0 no): stated 1, design 1 (D1) -> agrees
  C2 a target is notified only if the priority is strictly greater than its threshold (1 yes, 0 no): stated 1, design 1 (D2) -> agrees
  C3 an interrupt with priority 0 never notifies a target (1 yes, 0 no): stated 1, design 1 (D2) -> agrees
  C4 among pending interrupts of equal priority, the lowest ID is chosen (1 yes, 0 no): stated 1, design 1 (D3, D4) -> agrees
  C5 a new request between assertion and completion of an interrupt is ignored (1 yes, 0 no): stated 1, design 1 (D5, D6) -> agrees
  C6 a claim returns ID 0 when no enabled interrupt is pending (1 yes, 0 no): stated 1, design 1 (D7) -> agrees

RESULT: 6 agree, 0 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

All six statements are still present on OpenTitan's `master` branch as of 2026-11-28, with the same outcomes.
