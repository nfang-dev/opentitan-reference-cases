# Case 028: prim: port names and directions of the flash wrapper

| | |
|---|---|
| Module | `prim` (primitives: generic flash wrapper) |
| Setting | Five ports of the generic flash wrapper `prim_flash` |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | The test-mode ports are inouts with another name, and the alert ports the table lists do not exist; two control rows agree |
| Machine-readable record | [`case.json`](case.json) |

## Question

The flash primitive's document lists the wrapper's ports with their directions. Does the generic implementation have them?

Each setting is recorded as `1` if the statement holds for the design and `0` if it does not.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/ip/prim/doc/prim_flash.md:45` | "flash_test_mode_a_i \| input \| flash test mode values (analog connection)" |
| R2 | `hw/ip/prim/doc/prim_flash.md:46` | "flash_test_voltage_h_i \| input \| flash test mode voltage (high voltage connection)" |
| R3 | `hw/ip/prim/doc/prim_flash.md:48` | "flash_alert_po \| output \| flash positive detector alert" |
| R4 | `hw/ip/prim/doc/prim_flash.md:29` | "clk_i \| input \| Clock input" |
| R5 | `hw/ip/prim/doc/prim_flash.md:52` | "tl_i \| input \| TL_UL interface for rd/wr registers access" |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/ip/prim_generic/rtl/prim_flash.sv` | No port `flash_test_mode_a_i` (absent). |
| D2 | `hw/ip/prim_generic/rtl/prim_flash.sv:34` | `inout [TestModeWidth-1:0] flash_test_mode_a_io,` |
| D3 | `hw/ip/prim_generic/rtl/prim_flash.sv:35` | `inout flash_test_voltage_h_io,` |
| D4 | `hw/ip/prim_generic/rtl/prim_flash.sv` | No `flash_alert` port (absent); the alerts are `fatal_alert_o` and `recov_alert_o`. |
| D5 | `hw/ip/prim_generic/rtl/prim_flash.sv:18` | `input clk_i,` |
| D6 | `hw/ip/prim_generic/rtl/prim_flash.sv:40` | `input tlul_pkg::tl_h2d_t tl_i,` |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | prim_flash has a port named flash_test_mode_a_i (1 yes, 0 no) (R1) | 1 | 0 (D1) | disagrees |
| C2 | the test-mode port is an input (1 yes, 0 no) (R1) | 1 | 0 (D2) | disagrees |
| C3 | the test-voltage port is an input (1 yes, 0 no) (R2) | 1 | 0 (D3) | disagrees |
| C4 | prim_flash has an output flash_alert_po (1 yes, 0 no) (R3) | 1 | 0 (D4) | disagrees |
| C5 | clk_i is an input (1 yes, 0 no) (R4) | 1 | 1 (D5) | agrees |
| C6 | tl_i is an input (1 yes, 0 no) (R5) | 1 | 1 (D6) | agrees |

## Which evidence is independent

D1 to D6 are in the hand-written generic implementation prim_generic/rtl/prim_flash.sv. R1 to R5 are hand-written.

## Finding

The analog test ports are inouts named `flash_test_mode_a_io` and `flash_test_voltage_h_io`; the table names them with an `_i` suffix and calls them inputs. The four `flash_alert_*` ports the table lists do not exist: the wrapper reports alerts through `fatal_alert_o` and `recov_alert_o`, which the table does not list. A technology wrapper written from the table would not plug into the places where the generic one is used. The clock and bus inputs agree.

The table checks ([`tables/`](../../tables/README.md)) found all six names; this case records three of them and two agreeing rows.

## Ambiguities

- The document describes the wrapper's interface in general; C1 to C4 compare it with the only public implementation.

## Missing information

Only the generic implementation is compared; the document may describe a vendor wrapper that is not public.

## Out of scope

- The flash request and response struct fields, listed in a second table.

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/028-prim-flash-port-names/case.json
python3 tools/check_case.py cases/028-prim-flash-port-names/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 prim_flash has a port named flash_test_mode_a_i (1 yes, 0 no): stated 1, design 0 (D1) -> disagrees
  C2 the test-mode port is an input (1 yes, 0 no): stated 1, design 0 (D2) -> disagrees
  C3 the test-voltage port is an input (1 yes, 0 no): stated 1, design 0 (D3) -> disagrees
  C4 prim_flash has an output flash_alert_po (1 yes, 0 no): stated 1, design 0 (D4) -> disagrees
  C5 clk_i is an input (1 yes, 0 no): stated 1, design 1 (D5) -> agrees
  C6 tl_i is an input (1 yes, 0 no): stated 1, design 1 (D6) -> agrees

RESULT: 2 agree, 4 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

The rows are unchanged on OpenTitan's `master` branch of 2026-12-21; persistent. Not reported upstream.
