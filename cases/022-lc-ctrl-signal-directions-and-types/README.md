# Case 022: lc_ctrl: directions and types in the signal table

| | |
|---|---|
| Module | `lc_ctrl` (life cycle controller) |
| Setting | The direction or type the signal table gives for six of lc_ctrl's ports |
| OpenTitan revision | [`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7) (2026-11-03) |
| Result | Two acknowledgement inputs are listed as outputs, a vendor-test type does not exist, and an escalation port is declared with another type than the table gives; two control rows agree |
| Machine-readable record | [`case.json`](case.json) |

## Question

lc_ctrl's interface document lists 36 signals with a direction and a type. Do they match the module's port list?

Each setting is recorded as `1` if the statement holds for the design and `0` if it does not.

## Written requirement

| ID | File and line | What it says |
|---|---|---|
| R1 | `hw/ip/lc_ctrl/doc/interfaces.md:139` | "`lc_clk_byp_ack_i` \| `output` \| `lc_tx_t` \| Multibit control signal." |
| R2 | `hw/ip/lc_ctrl/doc/interfaces.md:141` | "`lc_nvm_rma_ack_i` \| `output` \| `lc_tx_t` \| Multibit control signal." |
| R3 | `hw/ip/lc_ctrl/doc/interfaces.md:123` | "`lc_otp_vendor_test_o` \| `output` \| `otp_ctrl_pkg::lc_otp_vendor_test_req_t` \| Vendor-specific test bits to OTP." |
| R4 | `hw/ip/lc_ctrl/doc/interfaces.md:108` | "`esc_scrap_state0_tx_i` \| `input` \| `prim_esc_pkg::esc_tx_t` \| Escalation input from alert handler." |
| R5 | `hw/ip/lc_ctrl/doc/interfaces.md:106` | "`jtag_i` \| `input` \| `jtag_pkg::jtag_req_t` \| JTAG input signals for life cycle TAP." |
| R6 | `hw/ip/lc_ctrl/doc/interfaces.md:138` | "`lc_clk_byp_req_o` \| `output` \| `lc_tx_t` \| Multibit control signal." |

## Design

| ID | Location | What it shows |
|---|---|---|
| D1 | `hw/ip/lc_ctrl/rtl/lc_ctrl.sv:111` | `input lc_tx_t lc_clk_byp_ack_i,`: an input. |
| D2 | `hw/ip/lc_ctrl/rtl/lc_ctrl.sv:117` | `input lc_tx_t [NumRmaAckSigs-1:0] lc_nvm_rma_ack_i,`: an input. |
| D3 | `hw/ip/lc_ctrl/rtl/lc_ctrl.sv:74` | `output otp_macro_pkg::otp_test_req_t lc_otp_vendor_test_o,` |
| D4 | `hw/ip/otp_ctrl/rtl/otp_ctrl_pkg.sv` | `otp_ctrl_pkg.sv` defines no `lc_otp_vendor_test_req_t` (absent). |
| D5 | `hw/ip/lc_ctrl/rtl/lc_ctrl.sv:62` | `input prim_esc_pkg::esc_rx_t esc_scrap_state0_tx_i,`: declared with the response type. |
| D6 | `hw/ip/lc_ctrl/rtl/lc_ctrl.sv:51` | `input jtag_pkg::jtag_req_t jtag_i,` |
| D7 | `hw/ip/lc_ctrl/rtl/lc_ctrl.sv:110` | `output lc_tx_t lc_clk_byp_req_o,` |

## Claims

| ID | Setting | Stated | Design | Label |
|---|---|---:|---:|---|
| C1 | lc_clk_byp_ack_i is an output (1 yes, 0 no) (R1) | 1 | 0 (D1) | disagrees |
| C2 | lc_nvm_rma_ack_i is an output (1 yes, 0 no) (R2) | 1 | 0 (D2) | disagrees |
| C3 | the type of lc_otp_vendor_test_o, otp_ctrl_pkg::lc_otp_vendor_test_req_t, exists (1 yes, 0 no) (R3) | 1 | 0 (D3, D4) | disagrees |
| C4 | esc_scrap_state0_tx_i is declared as prim_esc_pkg::esc_tx_t (1 yes, 0 no) (R4) | 1 | 0 (D5) | disagrees |
| C5 | jtag_i is an input (1 yes, 0 no) (R5) | 1 | 1 (D6) | agrees |
| C6 | lc_clk_byp_req_o is an output (1 yes, 0 no) (R6) | 1 | 1 (D7) | agrees |

## Which evidence is independent

D1 to D7 are hand-written RTL. R1 to R6 are hand-written; the inter-module signal list that reggen generates into the same document is a separate, generated block and is not used.

## Finding

Two acknowledgements that lc_ctrl receives, from the clock manager and from the non-volatile memory controllers, are listed as outputs; their names end in `_i` and the RTL declares them as inputs. The vendor-test request is listed with a type, `otp_ctrl_pkg::lc_otp_vendor_test_req_t`, that does not exist; the port's type is `otp_macro_pkg::otp_test_req_t`.

For the escalation port the table gives the request type `esc_tx_t`, which is what the alert handler drives, while the RTL declares the port with the response type `esc_rx_t` (and its partner `_rx_o` with `esc_tx_t`). Both structs are two bits wide, so the design works; here the table describes the intent better than the declaration does. C4 is labeled *disagrees* because the two differ, not because the table is wrong.

The table checks ([`tables/`](../../tables/README.md)) found all four.

## Ambiguities

- C4: the disagreement is in the design's declaration rather than the documentation; the same holds for esc_scrap_state1 and for otp_manuf_state_i, which is declared as a device ID.

## Missing information

None for the ports. Whether a lint tool flags the swapped escalation types was not checked.

## Out of scope

- The other 30 rows.
- The generated inter-module signal list.

## Re-run this case

```sh
./tools/fetch_opentitan.sh opentitan cases/022-lc-ctrl-signal-directions-and-types/case.json
python3 tools/check_case.py cases/022-lc-ctrl-signal-directions-and-types/case.json --opentitan opentitan
```

Expected output at the recorded revision ends with:

```
Claims:
  C1 lc_clk_byp_ack_i is an output (1 yes, 0 no): stated 1, design 0 (D1) -> disagrees
  C2 lc_nvm_rma_ack_i is an output (1 yes, 0 no): stated 1, design 0 (D2) -> disagrees
  C3 the type of lc_otp_vendor_test_o, otp_ctrl_pkg::lc_otp_vendor_test_req_t, exists (1 yes, 0 no): stated 1, design 0 (D3, D4) -> disagrees
  C4 esc_scrap_state0_tx_i is declared as prim_esc_pkg::esc_tx_t (1 yes, 0 no): stated 1, design 0 (D5) -> disagrees
  C5 jtag_i is an input (1 yes, 0 no): stated 1, design 1 (D6) -> agrees
  C6 lc_clk_byp_req_o is an output (1 yes, 0 no): stated 1, design 1 (D7) -> agrees

RESULT: 2 agree, 4 disagree, 0 unresolved; all outcomes match the recorded labels
```

## Status

On OpenTitan's `master` branch of 2026-12-21 the signal table is rewritten: R1 and R2 list inputs and R3 gives `otp_macro_pkg::otp_test_req_t` (resolved). R4 still gives `esc_tx_t`, and the RTL still declares `esc_rx_t` (persistent). Not reported upstream.
