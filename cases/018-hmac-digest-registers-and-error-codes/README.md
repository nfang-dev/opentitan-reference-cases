# Case 018: hmac: digest registers per digest size, and error codes

| | |
|---|---|
| Module | `hmac` (HMAC and SHA-2 accelerator) |
| Setting | Which DIGEST registers hold the digest for each digest size, and the values of three error codes |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | Five statements agree; the README's DIGEST range for SHA-2 384 is one register too long |
| Machine-readable record | [`case.json`](case.json) |

## Question

The README tells software which DIGEST registers to read for each digest size, and the programmer's guide lists the error codes software reads from `ERR_CODE`. Do these match the register description and the RTL?

C1 to C3 record the index of the last `DIGEST` register that holds the digest; C4 and C5 record an error code; C6 is recorded as `1` if the statement holds and `0` if it does not.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/ip/hmac/README.md:42` | The digest "can be read from `DIGEST_0-DIGEST_7` for SHA-2 256, ..." |
| R2 | `hw/ip/hmac/README.md:42` | "... or from `DIGEST_0-DIGEST_12` for SHA-2 384, ..." |
| R3 | `hw/ip/hmac/README.md:42` | "... or from `DIGEST_0-DIGEST_15` for SHA-2 512." |
| R4 | `hw/ip/hmac/doc/programmers_guide.md:183` | Error table: "`SwPushMsgWhenDisallowed` \| `0x5`" (listed again on line 185). |
| R5 | `hw/ip/hmac/doc/programmers_guide.md:184` | Error table: "`SwInvalidConfig` \| `0x6`" (listed again on line 186). |
| R6 | `hw/ip/hmac/doc/programmers_guide.md:179` | Row of `SwPushMsgWhenShaDisabled` (`0x1`): "This error code is not used in the current version of the IP." |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/ip/hmac/data/hmac.hjson:503` | SHA-2 256: the digest is `{DIGEST0, ..., DIGEST7}`. |
| D2 | `hw/ip/hmac/data/hmac.hjson:504` | "For SHA-2 384, {DIGEST12-DIGEST15} are truncated": the digest is `DIGEST0` to `DIGEST11` (384 / 32 = 12 registers). |
| D3 | `hw/ip/hmac/data/hmac.hjson:502` | SHA-2 512: the digest is `{DIGEST0, ..., DIGEST15}`. |
| D4 | `hw/ip/prim/rtl/prim_sha2_pkg.sv:248` | `SwPushMsgWhenDisallowed = 0x5`. |
| D5 | `hw/ip/prim/rtl/prim_sha2_pkg.sv:249` | `SwInvalidConfig = 0x6`. |
| D6 | `hw/ip/hmac/rtl/hmac.sv` | `hmac.sv` never assigns `SwPushMsgWhenShaDisabled` to `err_code`; `prim_sha2_pkg.sv` (lines 238 to 244) keeps the code only to preserve the numbering. |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | Last `DIGEST` register holding a SHA-2 256 digest (R1) | 7 | 7 (D1) | agrees |
| C2 | Last `DIGEST` register holding a SHA-2 384 digest (R2) | 12 | 11 (D2) | disagrees |
| C3 | Last `DIGEST` register holding a SHA-2 512 digest (R3) | 15 | 15 (D3) | agrees |
| C4 | `ERR_CODE` value of `SwPushMsgWhenDisallowed` (R4) | 5 | 5 (D4) | agrees |
| C5 | `ERR_CODE` value of `SwInvalidConfig` (R5) | 6 | 6 (D5) | agrees |
| C6 | `SwPushMsgWhenShaDisabled` is never reported (R6) | 1 | 1 (D6) | agrees |

## Which evidence is independent

D1 to D3 are in `hmac.hjson`, from which `reggen` generates the register RTL and `registers.md`; those generated files are not counted as more evidence.
D4 and D5 are in the hand-written `prim_sha2_pkg.sv`, and D6 is about the hand-written `hmac.sv`.
R1 to R6 are hand-written.

## Finding

The digest registers for SHA-2 256 and SHA-2 512 and the three error codes agree with the design.
The README's range for SHA-2 384 does not. A 384-bit digest fills twelve 32-bit registers, `DIGEST_0` to `DIGEST_11`, and the register description says `DIGEST12` to `DIGEST15` are truncated. The README says `DIGEST_0` to `DIGEST_12`, one register too many. The theory of operation (line 25) agrees with the register description that the last 128 bits are truncated.

The name checks in `claims/` do not find this: `DIGEST_12` is part of a range whose link points to an existing register. It was found while reviewing the passages returned for retrieval question N06.

## Ambiguities

- The programmer's guide lists `SwPushMsgWhenDisallowed` and `SwInvalidConfig` twice each, with different descriptions (lines 183 to 186); the codes are the same, so this does not change C4 or C5.

## Missing information

This case reads the register description and the RTL; it does not simulate a hash. `hmac.sv` (lines 331 to 335) fills all sixteen registers for both SHA-2 384 and SHA-2 512; which of them hold the 384-bit digest is taken from the register description.

## Out of scope

- The other three error codes (0x2 to 0x4).
- Which conditions raise each error.

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/018-hmac-digest-registers-and-error-codes/case.json
python3 tools/check_case.py cases/018-hmac-digest-registers-and-error-codes/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 last DIGEST register holding a SHA-2 256 digest: stated 7, design 7 (D1) -> agrees
  C2 last DIGEST register holding a SHA-2 384 digest: stated 12, design 11 (D2) -> disagrees
  C3 last DIGEST register holding a SHA-2 512 digest: stated 15, design 15 (D3) -> agrees
  C4 ERR_CODE value of SwPushMsgWhenDisallowed: stated 5, design 5 (D4) -> agrees
  C5 ERR_CODE value of SwInvalidConfig: stated 6, design 6 (D5) -> agrees
  C6 SwPushMsgWhenShaDisabled is never reported (1 yes, 0 no): stated 1, design 1 (D6) -> agrees

RESULT: 5 agree, 1 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

R2 is still present on OpenTitan's `master` branch as of 2026-11-28, and the case gives the same outcomes there. Not reported upstream.

The same holds on `master` as of 2026-12-21.
