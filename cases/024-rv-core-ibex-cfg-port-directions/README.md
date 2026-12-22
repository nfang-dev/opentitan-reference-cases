# Case 024: rv_core_ibex: one table, two directions for the same port

| | |
|---|---|
| Module | `rv_core_ibex` (Ibex processor wrapper) |
| Setting | The direction of the configuration bus ports `cfg_tl_d_i` and `cfg_tl_d_o`, which the signal table lists twice |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | The first pair of rows gives both directions the wrong way round; the second pair agrees |
| Machine-readable record | [`case.json`](case.json) |

## Question

The signal table of the processor wrapper lists `cfg_tl_d_i` and `cfg_tl_d_o` twice, with opposite directions. Which rows match the design?

Each setting is recorded as `1` if the statement holds for the design and `0` if it does not.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/top_earlgrey/ip_autogen/rv_core_ibex/doc/interfaces.md:105` | "`cfg_tl_d_i` \| `output` \| `tlul_pkg::tl_h2d_t` \| Outgoing data tlul request for peripheral registers." |
| R2 | `hw/top_earlgrey/ip_autogen/rv_core_ibex/doc/interfaces.md:106` | "`cfg_tl_d_o` \| `input` \| `tlul_pkg::tl_d2h_t` \| Incoming data tlul response for peripheral registers." |
| R3 | `hw/top_earlgrey/ip_autogen/rv_core_ibex/doc/interfaces.md:113` | "`cfg_tl_d_i` \| `input` \| `tlul_pkg::tl_h2d_t` \| Incoming configuration bus request." |
| R4 | `hw/top_earlgrey/ip_autogen/rv_core_ibex/doc/interfaces.md:114` | "`cfg_tl_d_o` \| `output` \| `tlul_pkg::tl_d2h_t` \| Outgoing configuration bus response." |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:130` | `input tlul_pkg::tl_h2d_t cfg_tl_d_i,` |
| D2 | `hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:131` | `output tlul_pkg::tl_d2h_t cfg_tl_d_o,` |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | cfg_tl_d_i is an input (1 yes, 0 no), first row (R1) | 0 | 1 (D1) | disagrees |
| C2 | cfg_tl_d_o is an output (1 yes, 0 no), first row (R2) | 0 | 1 (D2) | disagrees |
| C3 | cfg_tl_d_i is an input (1 yes, 0 no), second row (R3) | 1 | 1 (D1) | agrees |
| C4 | cfg_tl_d_o is an output (1 yes, 0 no), second row (R4) | 1 | 1 (D2) | agrees |

## Which evidence is independent

D1 and D2 are in rv_core_ibex.sv, rendered for Earl Grey from the hand-written template. R1 to R4 are in the rendered document, from a hand-written template.

## Finding

The table lists the register interface twice. The first pair calls the request an outgoing output and the response an incoming input, as if the wrapper were the host on this bus; the second pair, eight lines below in the same table, gives the directions the RTL has. The first pair describes the bus from the wrong side: the wrapper is a device on its configuration bus (the `_d` in the name), so it receives requests.

The table checks ([`tables/`](../../tables/README.md)) found the first pair; a table that contradicts itself is a case the check reports only because one of its rows disagrees with the RTL.

## Ambiguities

- The first pair's descriptions ("peripheral registers") might have been meant for a host port to the peripherals; the processor's data port to the peripherals is cored_tl_h, listed separately.

## Missing information

None.

## Out of scope

- The other 28 rows.

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/024-rv-core-ibex-cfg-port-directions/case.json
python3 tools/check_case.py cases/024-rv-core-ibex-cfg-port-directions/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 cfg_tl_d_i is an input (1 yes, 0 no), first row: stated 0, design 1 (D1) -> disagrees
  C2 cfg_tl_d_o is an output (1 yes, 0 no), first row: stated 0, design 1 (D2) -> disagrees
  C3 cfg_tl_d_i is an input (1 yes, 0 no), second row: stated 1, design 1 (D1) -> agrees
  C4 cfg_tl_d_o is an output (1 yes, 0 no), second row: stated 1, design 1 (D2) -> agrees

RESULT: 2 agree, 2 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

Both pairs are still in the table on OpenTitan's `master` branch of 2026-12-21; persistent. Not reported upstream.
