# Case 020: sram_ctrl: the unit of MemSizeRam, before and after a documentation fix

| | |
|---|---|
| Module | `sram_ctrl` (SRAM controller) |
| Setting | The unit of the `MemSizeRam` parameter, as documented at an earlier revision and at the case's revision |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Earlier revision | [`63c8a5025a0b`](https://github.com/lowRISC/opentitan/tree/63c8a5025a0b02f50c3502e8ae0653cfd4a36ff9) (2026-05-01), for the requirements marked with it |
| Result | The earlier documentation said 32-bit words and disagrees; the current documentation says bytes and agrees (resolved) |
| Machine-readable record | [`case.json`](case.json) |

## Question

The `MemSizeRam` row of the parameter table changed between two revisions of the documentation. Which statement matches the design, and was the change a design change or a documentation fix?

Each setting is recorded as `1` if the statement holds for the design and `0` if it does not.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/ip/sram_ctrl/doc/interfaces.md:11` at `63c8a5025a0b` | At the earlier revision: "`MemSizeRam` \| 4096 \| (multiple values) \| Number of 32bit words in the SRAM (can be overridden by `topgen`)." |
| R2 | `hw/ip/sram_ctrl/doc/interfaces.md:11` | At the case's revision: "`MemSizeRam` \| 4096 \| (multiple values) \| Number of bytes in the SRAM (can be overridden by `topgen`)." |
| R3 | `hw/ip/sram_ctrl/doc/interfaces.md:12` | "`InstSize` \| `MemSizeRam` \| (multiple values) \| Size of a single RAM tile in bytes." |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/ip/sram_ctrl/data/sram_ctrl.hjson:91` | "Memory size of the RAM (in bytes)." |
| D2 | `hw/ip/sram_ctrl/rtl/sram_ctrl.sv:103` | `Depth = MemSizeRam >> 2`: the number of 32-bit words is `MemSizeRam` / 4. |
| D3 | `hw/ip/sram_ctrl/rtl/sram_ctrl.sv:100` | `MemSizeRam` must be a multiple of 4. |
| D4 | `hw/ip/sram_ctrl/rtl/sram_ctrl.sv:104` | `InstDepth = InstSize >> 2`: `InstSize` is converted in the same way. |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | `MemSizeRam` counts bytes, as stated at the earlier revision (R1) | 0 | 1 (D1, D2, D3) | disagrees |
| C2 | `MemSizeRam` counts bytes, as stated at the case's revision (R2) | 1 | 1 (D1, D2, D3) | agrees |
| C3 | `InstSize` counts bytes (R3) | 1 | 1 (D4) | agrees |

## Which evidence is independent

D1 is in `sram_ctrl.hjson`; D2 to D4 are in the hand-written `sram_ctrl.sv`.
R1 to R3 are hand-written.
D2 is the same at the earlier revision (`sram_ctrl.sv` line 95 there); the assertion D3 was added after it.

## Finding

At the case's revision, the parameter table says `MemSizeRam` is a number of bytes, and the design agrees: it divides `MemSizeRam` by 4 to get the number of 32-bit words.
At the earlier revision, the same row said 32-bit words. The design already used bytes then, so this was a documentation error that has since been fixed. A reviewer reading the earlier documentation, or a search index that still holds it, would size the SRAM four times too large.

This is the first case with a requirement quoted from an earlier revision. `tools/check_case.py` locates such a requirement in a checkout of that revision (`--earlier`), and the design evidence at the case's revision, so the case records a finding that is now resolved, and CI keeps checking that both statements are still where the case says. The question comes from the retrieval comparison's two-revision experiment (question V06), where both methods could return the outdated row.

## Ambiguities

- None found.

## Missing information

This case checks the design at the case's revision only; the earlier revision's design was read separately (`sram_ctrl.sv` line 95, `Depth = MemSizeRam >> 2`) and is not part of the recorded evidence.

## Out of scope

- The other parameters in the table.
- Earl Grey's `MemSizeRam` values, which `topgen` sets per instance.

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/020-sram-ctrl-memsizeram-unit/case.json
./tools/fetch_opentitan.sh --earlier opentitan-earlier cases/020-sram-ctrl-memsizeram-unit/case.json
python3 tools/check_case.py cases/020-sram-ctrl-memsizeram-unit/case.json --opentitan opentitan --earlier opentitan-earlier
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 MemSizeRam counts bytes (1 yes, 0 no), as stated at the earlier revision: stated 0, design 1 (D1, D2, D3) -> disagrees
  C2 MemSizeRam counts bytes (1 yes, 0 no), as stated at the case's revision: stated 1, design 1 (D1, D2, D3) -> agrees
  C3 InstSize counts bytes (1 yes, 0 no): stated 1, design 1 (D4) -> agrees

RESULT: 2 agree, 1 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

Resolved before the case's revision: the corrected row (R2) is also on OpenTitan's `master` branch as of 2026-11-28.
