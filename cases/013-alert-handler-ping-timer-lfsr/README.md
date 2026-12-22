# Case 013: alert_handler: how the ping timer uses its LFSR in Earl Grey

| | |
|---|---|
| Module | `alert_handler` (alert handler, Earl Grey configuration) |
| Setting | How the ping timer's LFSR state is used to draw the wait count and the alert to ping, and how often the LFSR is reseeded |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | Three statements agree; the number of state bits used and the bits that select the alert are those of a larger configuration |
| Machine-readable record | [`case.json`](case.json) |

## Question

The theory of operation explains how the ping timer draws a random wait count and a random alert from a 32-bit LFSR. Earl Grey has 69 alerts. Do the widths and bit positions the document gives match the Earl Grey design?

C1 records a width in bits and C3 a bit index; the other settings are recorded as `1` if the statement holds for the design and `0` if it does not.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/top_earlgrey/ip_autogen/alert_handler/doc/theory_of_operation.md:305` | "This ping timer is reseeded with fresh entropy from EDN roughly every 500k cycles which corresponds to around 16 ping operations on average." |
| R2 | `hw/top_earlgrey/ip_autogen/alert_handler/doc/theory_of_operation.md:306` | "The LFSR is 32bits wide, but only 24bits of its state are actually being used to generate the random timer count and select the alert line to be pinged." |
| R3 | `hw/top_earlgrey/ip_autogen/alert_handler/doc/theory_of_operation.md:307` | "... bits `[23:16]` are used to determine which alert line to ping." |
| R4 | `hw/top_earlgrey/ip_autogen/alert_handler/doc/theory_of_operation.md:308` | "The random cycle count is created by OR'ing bits `[15:0]` with the constant `3'b100`" |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_pkg.sv:35` | `LfsrWidth = 32`. |
| D2 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_reg_pkg.sv:10` | Earl Grey has 69 alerts (`NAlerts = 69`). |
| D3 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_reg_pkg.sv:161` | The wait counter is 16 bits wide (`PING_CNT_DW = 16`). |
| D4 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_ping_timer.sv:52` | The alert ID is `$clog2(NAlerts)` = 7 bits wide. |
| D5 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_ping_timer.sv:110` | The LFSR outputs `PING_CNT_DW + IdDw` = 23 state bits. |
| D6 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_ping_timer.sv:132` | The alert ID is state bits `[PING_CNT_DW +: IdDw]`, that is `[22:16]`. |
| D7 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_ping_timer.sv:58` | "on average the LFSR is reseeded every 16th ping"; the reseed timer reloads with `{wait_cyc_mask_i, 3'b111}` (lines 80 and 81), 2<sup>19</sup> - 1 = 524,287 cycles with the full mask. |
| D8 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_ping_timer.sv:59` | `ReseedLfsrExtraBits = 3`. |
| D9 | `hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_ping_timer.sv:269` | `wait_cyc = lfsr_state[15:0] | 3'b100`. |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | Width of the ping timer LFSR in bits (R2) | 32 | 32 (D1) | agrees |
| C2 | Number of LFSR state bits used for the wait count and the alert ID (R2) | 24 | 23 (D2, D3, D4, D5) | disagrees |
| C3 | Highest LFSR state bit used to select the alert to ping (R3) | 23 | 22 (D2, D4, D6) | disagrees |
| C4 | The LFSR is reseeded about every 500k cycles, about every 16th ping (R1) | 1 | 1 (D3, D7, D8) | agrees |
| C5 | The wait count is state bits [15:0] OR `3'b100` (R4) | 1 | 1 (D9) | agrees |

## Which evidence is independent

The document and the RTL are both rendered by `topgen` for Earl Grey. The document comes from `hw/ip_templates/alert_handler/doc/theory_of_operation.md.tpl`, whose lines 306 and 307 are the same for every top level. The RTL comes from the alert handler templates, with `NAlerts = 69` from the Earl Grey configuration.
R1 to R4 are hand-written in the document template; D1 and D4 to D9 are hand-written in the RTL templates; D2 and D3 are generated values.

## Finding

The LFSR width, the reseed interval and the wait count agree with the design.
The number of state bits used and the bits that select the alert do not. With 69 alerts the alert ID is 7 bits wide, so the Earl Grey design uses 23 state bits and bits `[22:16]`, not 24 bits and bits `[23:16]`.

The statements fit a top level with 129 to 256 alerts. The document is rendered for Earl Grey, but this part of its text does not change with the number of alerts. This kind of discrepancy is not a name that is spelled wrongly: it comes from a template whose text was not made to follow the configuration.

This case was found while writing retrieval question N23.

## Ambiguities

- R2 and R3 hold for a top level with 129 to 256 alerts (an 8-bit alert ID), so they may describe a larger configuration rather than Earl Grey.
- R1 says "roughly" 500k cycles; the design's 524,287 cycles is counted as agreeing.

## Missing information

This case reads the RTL; it does not simulate the ping timer. The reseed interval is derived from the reload value with the full wait-cycle mask; DV and FPV may shorten it.

## Out of scope

- The minimum ping spacing of 4 cycles (line 314), which follows from C5.
- How an alert ID above 68 is folded back into range (lines 133 to 141).

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/013-alert-handler-ping-timer-lfsr/case.json
python3 tools/check_case.py cases/013-alert-handler-ping-timer-lfsr/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 width of the ping timer LFSR in bits: stated 32, design 32 (D1) -> agrees
  C2 number of LFSR state bits used for the wait count and the alert ID: stated 24, design 23 (D2, D3, D4, D5) -> disagrees
  C3 highest LFSR state bit used to select the alert to ping: stated 23, design 22 (D2, D4, D6) -> disagrees
  C4 the LFSR is reseeded about every 500k cycles, about every 16th ping (1 yes, 0 no): stated 1, design 1 (D3, D7, D8) -> agrees
  C5 the wait count is state bits [15:0] OR 3'b100 (1 yes, 0 no): stated 1, design 1 (D9) -> agrees

RESULT: 3 agree, 2 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

R2 and R3 are still present on OpenTitan's `master` branch as of 2026-11-28, where Earl Grey has 70 alerts (still a 7-bit alert ID), and the case gives the same outcomes there. Not reported upstream.

The same holds on `master` as of 2026-12-21: the text is unchanged and Earl Grey has 70 alerts.
