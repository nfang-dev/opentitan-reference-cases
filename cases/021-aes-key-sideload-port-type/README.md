# Case 021: aes: the type of the key sideload port, across three revisions

| | |
|---|---|
| Module | `aes` (AES accelerator) |
| Setting | The package of the key sideload port's type, and the key manager it comes from, in the signal table |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Earlier revision | [`63c8a5025a0b`](https://github.com/lowRISC/opentitan/tree/63c8a5025a0b02f50c3502e8ae0653cfd4a36ff9) (2026-05-01), for the requirements marked with it |
| Result | The row names the new key manager in its link but the old key manager's package, misspelled, in its type: the type disagrees; corrected on master |
| Machine-readable record | [`case.json`](case.json) |

## Question

AES receives keys from the key manager through the port `keymgr_key_i`. When OpenTitan moved from `keymgr` to `keymgr_dpe`, the port's type changed package. Does the signal table follow?

Each setting is recorded as `1` if the statement holds for the design and `0` if it does not.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/ip/aes/doc/interfaces.md:79` | "`keymgr_key_i` \| `input` \| `keymgr_pgk::hw_key_req_t` \| Key sideload request coming from [key manager](../../keymgr_dpe/README.md)." |
| R2 | `hw/ip/aes/doc/interfaces.md:77` at `63c8a5025a0b` | "`keymgr_key_i` \| `input` \| `keymgr_pgk::hw_key_req_t` \| Key sideload request coming from [key manager](../../keymgr/README.md)." |
| R3 | `hw/ip/aes/doc/interfaces.md:79` | "`keymgr_key_i` \| `input` (the same row)" |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/ip/aes/rtl/aes.sv:63` | `input  keymgr_dpe_pkg::hw_key_req_t keymgr_key_i,` |
| D2 | `hw/ip/keymgr_dpe/rtl/keymgr_dpe_pkg.sv:237` | `keymgr_dpe_pkg` defines `hw_key_req_t`. |
| D3 | `hw/ip/aes/rtl/aes.sv` | `aes.sv` names no package `keymgr_pgk` (absent). |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | the type of keymgr_key_i is in keymgr_dpe's package (1 yes, 0 no) (R1) | 0 | 1 (D1) | disagrees |
| C2 | keymgr_key_i comes from the keymgr_dpe key manager (1 yes, 0 no) (R1) | 1 | 1 (D1) | agrees |
| C3 | keymgr_key_i is an input (1 yes, 0 no) (R3) | 1 | 1 (D1) | agrees |

## Which evidence is independent

D1 to D3 are hand-written RTL. R1 to R3 are hand-written. At the earlier revision the port was declared `input keymgr_pkg::hw_key_req_t keymgr_key_i` (aes.sv line 59 there), read separately and not part of the recorded evidence.

## Finding

The row's type names the package `keymgr_pgk`, a misspelling of `keymgr_pkg`, the package of the old key manager. At the earlier revision that was the design's package (apart from the spelling), and the row linked to the old key manager. Between the two revisions the design moved to `keymgr_dpe_pkg`, and the row's link was updated to the keymgr_dpe document, but its type was not: at the case's revision the row names one key manager in its link and the other in its type. The direction agrees.

The table checks ([`tables/`](../../tables/README.md)) found this row; it is the kind of partial update that a check comparing successive revisions is meant to catch.

## Ambiguities

- The spelling keymgr_pgk was wrong at both revisions; C1 would disagree at the earlier revision too, for the spelling alone.

## Missing information

None. The type is read from the port declaration; how AES uses the key is out of scope.

## Out of scope

- The other rows of the signal table.
- The sideload protocol.

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/021-aes-key-sideload-port-type/case.json
./tools/fetch_opentitan.sh --earlier opentitan-earlier cases/021-aes-key-sideload-port-type/case.json
python3 tools/check_case.py cases/021-aes-key-sideload-port-type/case.json --opentitan opentitan --earlier opentitan-earlier
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 the type of keymgr_key_i is in keymgr_dpe's package (1 yes, 0 no): stated 0, design 1 (D1) -> disagrees
  C2 keymgr_key_i comes from the keymgr_dpe key manager (1 yes, 0 no): stated 1, design 1 (D1) -> agrees
  C3 keymgr_key_i is an input (1 yes, 0 no): stated 1, design 1 (D1) -> agrees

RESULT: 2 agree, 1 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

On OpenTitan's `master` branch of 2026-12-21 the row gives `keymgr_dpe_pkg::hw_key_req_t`; resolved. Not reported upstream.
