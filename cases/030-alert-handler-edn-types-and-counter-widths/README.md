# Case 030: alert_handler: EDN port types and counter widths

| | |
|---|---|
| Module | `alert_handler` (alert handler, Earl Grey) |
| Setting | The types of the alert handler's EDN ports, and the names and values of its counter widths |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | The EDN ports are given otp_ctrl's types, and the counter widths are listed under names that do not exist; their values agree |
| Machine-readable record | [`case.json`](case.json) |

## Question

The alert handler's theory of operation lists its localparams and its signals. Do the names and types match the RTL rendered for Earl Grey?

C1 to C3 are recorded as `1` if the statement holds for the design and `0` if it does not; C4 and C5 record a width in bits.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/top_earlgrey/ip_autogen/alert_handler/doc/theory_of_operation.md:52` | "`edn_o` \| `output` \| `otp_edn_req_t` \| Entropy request to the entropy distribution network ..." |
| R2 | `hw/top_earlgrey/ip_autogen/alert_handler/doc/theory_of_operation.md:53` | "`edn_i` \| `input` \| `otp_edn_rsp_t` \| Entropy acknowledgment to the entropy distribution network ..." |
| R3 | `hw/top_earlgrey/ip_autogen/alert_handler/doc/theory_of_operation.md:30` | "`EscCntWidth` \| 32 (32) \| 32 \| Width of the escalation counters in bit." |
| R4 | `hw/top_earlgrey/ip_autogen/alert_handler/doc/theory_of_operation.md:31` | "`AccuCntWidth` \| 16 (32) \| 16 \| Width of the alert accumulation counters in bit." |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler.sv:42` | `output edn_pkg::edn_req_t edn_o,` |
| D2 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler.sv:43` | `input edn_pkg::edn_rsp_t edn_i,` |
| D3 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_pkg.sv` | No `EscCntWidth` or `AccuCntWidth` in alert_handler_pkg.sv (absent); it defines `EscCntDw` and `AccuCntDw` (lines 10 and 11). |
| D4 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_reg_pkg.sv:84` | `EscCntDw = 32`. |
| D5 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_reg_pkg.sv:85` | `AccuCntDw = 16`. |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | the type of edn_o is otp_edn_req_t (1 yes, 0 no) (R1) | 1 | 0 (D1) | disagrees |
| C2 | the type of edn_i is otp_edn_rsp_t (1 yes, 0 no) (R2) | 1 | 0 (D2) | disagrees |
| C3 | the alert handler has localparams named EscCntWidth and AccuCntWidth (1 yes, 0 no) (R3, R4) | 1 | 0 (D3) | disagrees |
| C4 | width of the escalation counters in Earl Grey, in bits (R3) | 32 | 32 (D4) | agrees |
| C5 | width of the accumulation counters in Earl Grey, in bits (R4) | 16 | 16 (D5) | agrees |

## Which evidence is independent

D1 to D5 are rendered for Earl Grey by topgen from hand-written templates and Earl Grey's configuration. R1 to R4 are in the rendered document, from a hand-written template.

## Finding

The signal table gives the EDN ports the types `otp_edn_req_t` and `otp_edn_rsp_t`, which are the types of otp_ctrl's own EDN interface; the alert handler uses `edn_pkg::edn_req_t` and `edn_pkg::edn_rsp_t`, the types other EDN clients, such as AES, use. The rows look copied from otp_ctrl's document. The localparam table names the counter widths `EscCntWidth` and `AccuCntWidth`; the RTL calls them `EscCntDw` and `AccuCntDw`, with the values the table gives.

The table checks ([`tables/`](../../tables/README.md)) found all four. The same document's bit widths for the ping timer are case 013, and its alert sender/receiver table is case 027.

## Ambiguities

- The localparam table's "Default (Max)" column describes the template; C4 and C5 compare the "This Core" column with the RTL rendered for Earl Grey.

## Missing information

None.

## Out of scope

- The other localparams and signals.

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/030-alert-handler-edn-types-and-counter-widths/case.json
python3 tools/check_case.py cases/030-alert-handler-edn-types-and-counter-widths/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 the type of edn_o is otp_edn_req_t (1 yes, 0 no): stated 1, design 0 (D1) -> disagrees
  C2 the type of edn_i is otp_edn_rsp_t (1 yes, 0 no): stated 1, design 0 (D2) -> disagrees
  C3 the alert handler has localparams named EscCntWidth and AccuCntWidth (1 yes, 0 no): stated 1, design 0 (D3) -> disagrees
  C4 width of the escalation counters in Earl Grey, in bits: stated 32, design 32 (D4) -> agrees
  C5 width of the accumulation counters in Earl Grey, in bits: stated 16, design 16 (D5) -> agrees

RESULT: 2 agree, 3 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

The rows are unchanged on OpenTitan's `master` branch of 2026-12-21; persistent. Not reported upstream.
