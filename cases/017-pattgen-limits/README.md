# Case 017: pattgen: pattern length, repetitions, pre-divider and inactive level

| | |
|---|---|
| Module | `pattgen` (pattern generator) |
| Setting | The limits on pattern length, repetitions and clock division, and the default output level while a channel is inactive |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | All five statements agree with the design (control case) |
| Machine-readable record | [`case.json`](case.json) |

## Question

The README lists limits for each pattern generator channel, and the programmer's guide gives the clock ratio and the default inactive level. Do the field widths, encodings and counters in the design allow exactly these limits?

C1 to C3 record a limit (bits, repetitions, divider width); C4 is recorded as `1` if the statement holds and `0` if it does not; C5 records an output level.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/ip/pattgen/README.md:24` | "The pattern data on a channel can use a pattern of up to 64 bits." |
| R2 | `hw/ip/pattgen/README.md:25` | "This pattern can be repeated up to 1024 times." |
| R3 | `hw/ip/pattgen/README.md:26` | "Each channel's clock can be divided by a 32-bit pre-divider." |
| R4 | `hw/ip/pattgen/doc/programmers_guide.md:35` | The channel clock is slower than the I/O clock "by a ratio of 2&times;(CLK_RATIO+1)". |
| R5 | `hw/ip/pattgen/doc/programmers_guide.md:44` | "By default, the `pcl` and `pda` outputs are zero when pattgen is inactive" |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/ip/pattgen/data/pattgen.hjson:231` | `SIZE.LEN_CH0` (bits 5:0): "Length of the seed pattern for Channel 0, minus 1. Valid values: 0..63." |
| D2 | `hw/ip/pattgen/rtl/pattgen_chan.sv:124` | The 6-bit bit counter rolls over after the bit at index `LEN`. |
| D3 | `hw/ip/pattgen/data/pattgen.hjson:236` | `SIZE.REPS_CH0` (bits 15:6): "Number of pattern repetitions for Channel 0, minus 1. Valid values: 0..1023." |
| D4 | `hw/ip/pattgen/rtl/pattgen_chan.sv:37` | The repetition counter is 10 bits wide. |
| D5 | `hw/ip/pattgen/data/pattgen.hjson:172` | `PREDIV_CH0.CLK_RATIO` is 32 bits wide. |
| D6 | `hw/ip/pattgen/rtl/pattgen_chan.sv:20` | The pre-divider value is held in 32 bits. |
| D7 | `hw/ip/pattgen/rtl/pattgen_chan.sv:88` | The counter rolls over when it equals `CLK_RATIO`, every `CLK_RATIO` + 1 cycles. |
| D8 | `hw/ip/pattgen/rtl/pattgen_chan.sv:107` | The internal clock toggles at each rollover: a period of 2 x (`CLK_RATIO` + 1) cycles. |
| D9 | `hw/ip/pattgen/data/pattgen.hjson:134` | `CTRL.INACTIVE_LEVEL_PCL_CH0` resets to 0. |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | Longest pattern on a channel, in bits (R1) | 64 | 64 (D1, D2) | agrees |
| C2 | Largest number of repetitions (R2) | 1024 | 1024 (D3, D4) | agrees |
| C3 | Width of the clock pre-divider, in bits (R3) | 32 | 32 (D5, D6) | agrees |
| C4 | The channel clock is slower than the I/O clock by 2 x (`CLK_RATIO` + 1) (R4) | 1 | 1 (D7, D8) | agrees |
| C5 | Level of `pcl` while the channel is inactive, after reset (R5) | 0 | 0 (D9) | agrees |

## Which evidence is independent

D1, D3, D5 and D9 are in `pattgen.hjson`, from which `reggen` generates the register RTL and `registers.md`; those generated files are not counted as more evidence.
D2, D4 and D6 to D8 are in the hand-written `pattgen_chan.sv`.
R1 to R5 are hand-written.

## Finding

All five statements agree with the design.

This is a control case for limits that are not written anywhere as a single number: 64 and 1024 follow from 6-bit and 10-bit fields that hold the value minus one, and the clock ratio follows from a counter that rolls over and a clock that toggles. The hand-written channel logic uses counters of the same widths as the register fields.

## Ambiguities

- None found.

## Missing information

This case reads the register description and the RTL; it does not simulate a pattern. C5 checks `pcl` only; `pda`'s reset value (`CTRL.INACTIVE_LEVEL_PDA_CH0`) is also 0.

## Out of scope

- The state machine described in the theory of operation (`IDLE`, `ACTIVE` and `END`).
- Channel 1, whose fields have the same widths.

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/017-pattgen-limits/case.json
python3 tools/check_case.py cases/017-pattgen-limits/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 longest pattern on a channel, in bits: stated 64, design 64 (D1, D2) -> agrees
  C2 largest number of repetitions: stated 1024, design 1024 (D3, D4) -> agrees
  C3 width of the clock pre-divider, in bits: stated 32, design 32 (D5, D6) -> agrees
  C4 the channel clock is slower than the I/O clock by 2 x (CLK_RATIO + 1) (1 yes, 0 no): stated 1, design 1 (D7, D8) -> agrees
  C5 level of pcl while the channel is inactive, after reset: stated 0, design 0 (D9) -> agrees

RESULT: 5 agree, 0 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

All five statements are still present on OpenTitan's `master` branch as of 2026-11-28, with the same outcomes.
