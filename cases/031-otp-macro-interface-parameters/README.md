# Case 031: otp_ctrl: the parameters of the OTP macro interface

| | |
|---|---|
| Module | `otp_ctrl` (OTP controller, macro interface) |
| Setting | The names and Earl Grey values of the parameters of the generalized open-source OTP macro interface |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | The command, error and power-sequencing widths are package constants under other names; Earl Grey's OTP has 1032 words, not 1024; the widths agree |
| Machine-readable record | [`case.json`](case.json) |

## Question

The OTP controller's theory of operation lists the parameters of the interface between the controller and the OTP macro, with Earl Grey's values. Do they match the RTL?

C1 is recorded as `1` if the names exist and `0` if not; the other settings record a value.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/ip_templates/otp_ctrl/doc/theory_of_operation.md:476` | "`CmdWidth` \| 7 \| 7 \| Width of the OTP command." |
| R2 | `hw/ip_templates/otp_ctrl/doc/theory_of_operation.md:477` | "`ErrWidth` \| 3 \| 3 \| Width of error code output signal." |
| R3 | `hw/ip_templates/otp_ctrl/doc/theory_of_operation.md:475` | "`Depth` \| 1024 \| 1024 \| Depth of OTP macro." |
| R4 | `hw/ip_templates/otp_ctrl/doc/theory_of_operation.md:474` | "`Width` \| 16 \| 16 \| Native OTP word width." |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_macro_pkg.sv` | No `CmdWidth`, `ErrWidth` or `PwrSeqWidth` in otp_ctrl_macro_pkg.sv (absent). |
| D2 | `hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_macro_pkg.sv:36` | `OtpCmdWidth = 7`. |
| D3 | `hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_macro_pkg.sv:66` | `OtpErrWidth = 3`. |
| D4 | `hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_macro_pkg.sv:18` | `OtpDepth = 1032`: "The total number of words." |
| D5 | `hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_macro_pkg.sv:16` | `OtpWidth = 16`. |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | the interface has parameters named CmdWidth, ErrWidth and PwrSeqWidth (1 yes, 0 no) (R1, R2) | 1 | 0 (D1) | disagrees |
| C2 | width of the OTP command in Earl Grey, in bits (R1) | 7 | 7 (D2) | agrees |
| C3 | width of the error code in Earl Grey, in bits (R2) | 3 | 3 (D3) | agrees |
| C4 | number of OTP words in Earl Grey (R3) | 1024 | 1032 (D4) | disagrees |
| C5 | width of an OTP word in Earl Grey, in bits (R4) | 16 | 16 (D5) | agrees |

## Which evidence is independent

D1 to D5 are in otp_ctrl_macro_pkg.sv, rendered by topgen for Earl Grey from a hand-written template and Earl Grey's OTP memory map. R1 to R4 are hand-written. The generic otp_macro module (hw/ip/otp_macro/rtl/otp_macro.sv) has parameters Width = 16 and Depth = 1024, which match the table's default column; Earl Grey does not instantiate it at the top level.

## Finding

The table describes the macro interface's widths as parameters named `CmdWidth`, `ErrWidth` and `PwrSeqWidth`. They are package constants named `OtpCmdWidth`, `OtpErrWidth` and `OtpPwrSeqWidth`, with the values given.

The Earl Grey column gives a depth of 1024 words, the generic macro's default; Earl Grey's macro package, generated from its OTP memory map, gives 1032. A vendor sizing an OTP macro from the table would make it eight words too small.

The table checks ([`tables/`](../../tables/README.md)) found the names; they compared the depth with the generic macro, whose default is 1024, and so did not find C4, which came from reading the package for this case.

## Ambiguities

- The table's default column matches the generic otp_macro module; C2 to C5 compare the Earl Grey column with Earl Grey's package.

## Missing information

Why Earl Grey's depth is 1032 rather than a power of two is not explained here; it is what the memory map generates.

## Out of scope

- SizeWidth and IfWidth, and the signals of the interface.

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/031-otp-macro-interface-parameters/case.json
python3 tools/check_case.py cases/031-otp-macro-interface-parameters/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 the interface has parameters named CmdWidth, ErrWidth and PwrSeqWidth (1 yes, 0 no): stated 1, design 0 (D1) -> disagrees
  C2 width of the OTP command in Earl Grey, in bits: stated 7, design 7 (D2) -> agrees
  C3 width of the error code in Earl Grey, in bits: stated 3, design 3 (D3) -> agrees
  C4 number of OTP words in Earl Grey: stated 1024, design 1032 (D4) -> disagrees
  C5 width of an OTP word in Earl Grey, in bits: stated 16, design 16 (D5) -> agrees

RESULT: 3 agree, 2 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

On OpenTitan's `master` branch of 2026-12-21 the table names `OtpCmdWidth` and the other constants and gives Earl Grey's depth as set by the memory map; resolved. Not reported upstream.
