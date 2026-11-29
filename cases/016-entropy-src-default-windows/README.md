# Case 016: entropy_src: default health-test windows, alert threshold, seed reads and FIFO depth

| | |
|---|---|
| Module | `entropy_src` (entropy source) |
| Setting | Default health-test windows, the default alert threshold, the number of reads per seed and the default distribution FIFO depth |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | All seven numbers agree with the design (control case); three need a unit conversion or a calculation |
| Machine-readable record | [`case.json`](case.json) |

## Question

The theory of operation gives several default numbers in prose, in different sections and in different units (bits, symbols, reads). Do they match the register description and the RTL?

Each setting records a number in the unit named in the claim.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/ip/entropy_src/doc/theory_of_operation.md:23` | "... the window of checking is, by default, 384 bits instead of 2048 bits." |
| R2 | `hw/ip/entropy_src/doc/theory_of_operation.md:31` | "By default, 512 tested symbols are used." |
| R3 | `hw/ip/entropy_src/doc/theory_of_operation.md:44` | "By default, 1024 tested symbols of RngBusWidth bits ... are used for producing the startup seed." |
| R4 | `hw/ip/entropy_src/doc/theory_of_operation.md:97` | "By default, the threshold is set to two ..." |
| R5 | `hw/ip/entropy_src/doc/theory_of_operation.md:115` | "The firmware needs to read the `ENTROPY_DATA` register twelve times ... (12 * 32 bits = 384 bits in total)." |
| R6 | `hw/ip/entropy_src/doc/theory_of_operation.md:171` | "As a result, a depth of three is chosen for the Distribution FIFO by default" |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/ip/entropy_src/data/entropy_src.hjson:571` | `HEALTH_TEST_WINDOWS.BYPASS_WINDOW` resets to 384 (bits). |
| D2 | `hw/ip/entropy_src/data/entropy_src.hjson:559` | `HEALTH_TEST_WINDOWS.FIPS_WINDOW` resets to 512 (samples). |
| D3 | `hw/ip/entropy_src/data/entropy_src.hjson:146` | `RngBusWidth` defaults to 4: each symbol is 4 bits. |
| D4 | `hw/ip/entropy_src/data/entropy_src.hjson:146` | With D2: 512 x 4 = 2048 bits. |
| D5 | `hw/ip/entropy_src/data/entropy_src.hjson:553` | "the startup seed ... is produced using the bits of two subsequent windows": 2 x 512 = 1024 symbols. |
| D6 | `hw/ip/entropy_src/data/entropy_src.hjson:1060` | `ALERT_THRESHOLD.ALERT_THRESHOLD` resets to 2. |
| D7 | `hw/ip/entropy_src/rtl/entropy_src_core.sv:82` | `NumSwReadsSeed = SeedLen / FullRegWidth` = 384 / 32 = 12. |
| D8 | `hw/ip/entropy_src/data/entropy_src.hjson:178` | `DistrFifoDepth` defaults to 3. |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | Health-test window in boot-time (bypass) mode after reset, in bits (R1) | 384 | 384 (D1) | agrees |
| C2 | Health-test window in FIPS mode after reset, in symbols (R2) | 512 | 512 (D2) | agrees |
| C3 | Health-test window in FIPS mode after reset, in bits (R1) | 2048 | 2048 (D3, D4) | agrees |
| C4 | Number of symbols used for the startup seed (R3) | 1024 | 1024 (D5) | agrees |
| C5 | Alert threshold after reset, in failing windows (R4) | 2 | 2 (D6) | agrees |
| C6 | Number of 32-bit `ENTROPY_DATA` reads per seed (R5) | 12 | 12 (D7) | agrees |
| C7 | Default depth of the distribution FIFO, in 32-bit entries (R6) | 3 | 3 (D8) | agrees |

## Which evidence is independent

D1 to D6 and D8 are in `entropy_src.hjson`, from which `reggen` generates the register RTL and `registers.md`; those generated files are not counted as more evidence.
D7 is in the hand-written `entropy_src_core.sv`.
R1 to R6 are hand-written.

## Finding

All seven numbers agree with the design.

This is a control case, chosen because the numbers are stated in prose, in five different sections, and in different units. Three of them only agree after a conversion or a calculation: the FIPS window is 512 symbols in one section and 2048 bits in another (with 4-bit symbols); the startup seed uses two windows, 1024 symbols; and twelve reads follow from a 384-bit seed read 32 bits at a time. A check that compared numbers without their units would have reported C3 as a disagreement.

## Ambiguities

- R1 calls the normal window 2048 bits; the register description gives `FIPS_WINDOW` in samples. They agree only with 4-bit symbols (multi-channel mode); in single-channel mode the same register value means 512 bits.

## Missing information

This case reads the register description and the RTL; it does not simulate the block. C3 and C4 are calculated from the register description, as noted on D4 and D5.

## Out of scope

- The maximum noise-source rate of one symbol every two clock cycles (line 229).
- Whether the health tests are enabled by default (line 80).

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/016-entropy-src-default-windows/case.json
python3 tools/check_case.py cases/016-entropy-src-default-windows/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 health-test window in boot-time (bypass) mode after reset, in bits: stated 384, design 384 (D1) -> agrees
  C2 health-test window in FIPS mode after reset, in symbols: stated 512, design 512 (D2) -> agrees
  C3 health-test window in FIPS mode after reset, in bits: stated 2048, design 2048 (D3, D4) -> agrees
  C4 number of symbols used for the startup seed: stated 1024, design 1024 (D5) -> agrees
  C5 alert threshold after reset, in failing windows: stated 2, design 2 (D6) -> agrees
  C6 number of 32-bit ENTROPY_DATA reads per seed: stated 12, design 12 (D7) -> agrees
  C7 default depth of the distribution FIFO, in 32-bit entries: stated 3, design 3 (D8) -> agrees

RESULT: 7 agree, 0 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

All seven statements are still present on OpenTitan's `master` branch as of 2026-11-28, with the same outcomes.
