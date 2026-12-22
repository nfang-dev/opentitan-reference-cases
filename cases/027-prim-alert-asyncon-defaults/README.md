# Case 027: prim: the default of AsyncOn in the alert sender and receiver

| | |
|---|---|
| Module | `prim` (primitives: alert sender and receiver) |
| Setting | The default of the `AsyncOn` parameter of `prim_alert_sender` and `prim_alert_receiver` |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | One default, 1'b0, is given for both; the receiver's default is 1'b0, the sender's is 1'b1 |
| Machine-readable record | [`case.json`](case.json) |

## Question

The alert handler document lists the free parameters of the alert sender and receiver primitives in one table. Do both have the default it gives?

Each setting records a parameter's default.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/top_earlgrey/ip_autogen/alert_handler/doc/theory_of_operation.md:39` | "`AsyncOn` \| `1'b0` (`1'b1`) \| 0: Synchronous, 1: Asynchronous ..." |
| R2 | `hw/top_earlgrey/ip_autogen/alert_handler/doc/theory_of_operation.md:34` | "The next table lists free parameters in the `prim_alert_sender` and `prim_alert receiver` submodules." |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/ip/prim/rtl/prim_alert_sender.sv:48` | `parameter bit AsyncOn = 1'b1,` |
| D2 | `hw/ip/prim/rtl/prim_alert_receiver.sv:37` | `parameter bit AsyncOn = 1'b0,` |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | default of AsyncOn in prim_alert_sender (R1, R2) | 0 | 1 (D1) | disagrees |
| C2 | default of AsyncOn in prim_alert_receiver (R1, R2) | 0 | 0 (D2) | agrees |

## Which evidence is independent

D1 and D2 are hand-written. R1 and R2 are in the alert handler document rendered for Earl Grey from a hand-written template; the table is the same for every top level.

## Finding

The table gives one default for `AsyncOn` in both primitives. The receiver's default matches it, but the sender's default is the opposite: a sender instantiated without `AsyncOn` assumes an asynchronous crossing and adds synchronizers. Synchronizers on a synchronous path cost area and latency rather than function, but a designer relying on the table would expect the sender to be synchronous by default.

The table checks ([`tables/`](../../tables/README.md)) found this row when they chose the sender as the module the table describes; a row that covers two modules is checked against one of them.

## Ambiguities

- Which default is intended is not stated anywhere; the case records only that the table does not hold for the sender.

## Missing information

When the two defaults came to differ was not traced; at the earlier revision (2026-05-01) the table and both defaults are already as they are at the case's revision.

## Out of scope

- The alert handler's own localparams (case 030).

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/027-prim-alert-asyncon-defaults/case.json
python3 tools/check_case.py cases/027-prim-alert-asyncon-defaults/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 default of AsyncOn in prim_alert_sender: stated 0, design 1 (D1) -> disagrees
  C2 default of AsyncOn in prim_alert_receiver: stated 0, design 0 (D2) -> agrees

RESULT: 1 agree, 1 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

The row is unchanged on OpenTitan's `master` branch of 2026-12-21, and the two defaults still differ; persistent. Not reported upstream.
