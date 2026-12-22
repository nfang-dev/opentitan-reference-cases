# The review tool against the labeled reference cases

Each labeled claim of cases 001 to 031 is compared with what `review.py scan` reports for the requirement lines the claim comes from.

- Same outcome as the label: 10
- Different outcome: 1
- Requirement not found by the tool: 4
- Outside the tool's scope (not a reset value): 129

| Claim | Setting | Label | Tool | Result |
|---|---|---|---|---|
| 001-C1 | MIO_OUTSEL_<k>.OUT after reset | agrees | - | not found |
| 001-C2 | MIO_OUTSEL_<k>.OUT after reset | disagrees | disagrees | same |
| 001-C3 | MIO_OUTSEL_<k>.OUT after reset | agrees | agrees | same |
| 002-C1 | INT_STATE_READ_ENABLE after reset | agrees | agrees | same |
| 002-C2 | INT_STATE_HALT_ENABLE after reset | agrees | agrees | same |
| 002-C3 | per-instance write enable after reset | unresolved | - | not found |
| 003-C1 | MIO_PAD_SLEEP_EN_<k>.EN after reset | agrees | agrees | same |
| 003-C2 | DIO_PAD_SLEEP_EN_<k>.EN after reset | agrees | agrees | same |
| 004-C1 | creator root key can be loaded again before the next reset (1 yes, 0 no) | disagrees | - | outside scope |
| 004-C2 | creator root key can be loaded again before the next reset (1 yes, 0 no) | agrees | - | outside scope |
| 004-C3 | creator root key can be loaded again before the next reset (1 yes, 0 no) | agrees | - | outside scope |
| 005-C1 | a detected break raises an interrupt (1 yes, 0 no) | agrees | - | outside scope |
| 005-C2 | after a break interrupt, no further one until the RX line has been high (1 yes, 0 no) | agrees | - | outside scope |
| 005-C3 | software can read the current break status from a STATUS bit (1 yes, 0 no) | disagrees | - | outside scope |
| 005-C4 | INTR_STATE has a field named BREAK (1 yes, 0 no) | disagrees | - | outside scope |
| 006-C1 | value written to CMD to start an operation | disagrees | - | outside scope |
| 006-C2 | value written to CMD to start an operation | disagrees | - | outside scope |
| 006-C3 | value written to CMD to start an operation | agrees | - | outside scope |
| 006-C4 | CMD has a field named start (1 yes, 0 no) | disagrees | - | outside scope |
| 007-C1 | CMD has a field named mode (1 yes, 0 no) | disagrees | - | outside scope |
| 007-C2 | CFG_SHADOWED has a field named mode that sets the hashing mode (1 yes, 0 no) | agrees | - | outside scope |
| 007-C3 | STATUS has a field named squeeze (1 yes, 0 no) | disagrees | - | outside scope |
| 007-C4 | STATUS has a bit that is 1 once absorbing is complete (1 yes, 0 no) | agrees | - | outside scope |
| 008-C1 | a program integrity error in an operation software started is recorded in ERR_CODE (1 yes, 0 no) | agrees | - | outside scope |
| 008-C2 | ERR_CODE has a field named PROG_INTG_ERR (1 yes, 0 no) | disagrees | - | outside scope |
| 008-C3 | STD_FAULT_STATUS.PROG_INTG_ERR records a program integrity error (1 yes, 0 no) | agrees | - | outside scope |
| 008-C4 | FAULT_STATUS has a field for a life cycle management read integrity error (1 yes, 0 no) | disagrees | - | outside scope |
| 008-C5 | a field named LCMGR_INTG_ERR records a life cycle management read integrity error (1 yes, 0 no) | agrees | - | outside scope |
| 008-C6 | a program integrity error in an operation the life cycle management interface started is recorded in FAULT_STATUS (1 yes, 0 no) | agrees | - | outside scope |
| 008-C7 | FAULT_STATUS has a field named PROG_INTG_ERR (1 yes, 0 no) | disagrees | - | outside scope |
| 009-C1 | a register named CLASSA_ACCUM_THRESH exists (1 yes, 0 no) | disagrees | - | outside scope |
| 009-C2 | a register named CLASSA_PHASE0_CYC exists (1 yes, 0 no) | disagrees | - | outside scope |
| 009-C3 | escalation signal 0 of a class is enabled after reset (1 yes, 0 no) | agrees | name not in design | different: name not in design |
| 009-C4 | the control register has a field named E0_EN (1 yes, 0 no) | disagrees | name not in design | outside scope |
| 009-C5 | escalation phase in which signal 0 is asserted, after reset | agrees | - | not found |
| 009-C6 | the control register has a field named E0_MAP (1 yes, 0 no) | disagrees | - | outside scope |
| 009-C7 | the control register has a field named REGWEN (1 yes, 0 no) | disagrees | - | outside scope |
| 009-C8 | writing 0 to a lock bit locks the class configuration (1 yes, 0 no) | agrees | - | outside scope |
| 009-C9 | a register named PING_TIMER_EN exists (1 yes, 0 no) | disagrees | - | outside scope |
| 009-C10 | writing 1 to the ping timer enable register enables the ping timer (1 yes, 0 no) | agrees | - | outside scope |
| 010-C1 | writing COMMAND while STATUS.READY is 0 sets an ERROR_STATUS bit (1 yes, 0 no) | agrees | - | outside scope |
| 010-C2 | ERROR_STATUS has a field named CMDERR (1 yes, 0 no) | disagrees | - | outside scope |
| 010-C3 | ERROR_STATUS has fields named OVERFLOW, UNDERFLOW, CMDINVAL, CSIDINVAL and ACCESSINVAL (1 yes, 0 no) | agrees | - | outside scope |
| 010-C4 | an ERROR_STATUS bit is cleared by writing 1 to it (1 yes, 0 no) | agrees | - | outside scope |
| 011-C1 | FDATA has 1-bit fields READB, RCONT, START, STOP and NAKOK (1 yes, 0 no) | agrees | - | outside scope |
| 011-C2 | width of FDATA.FBYTE in bits | agrees | - | outside scope |
| 011-C3 | TIMING4 has a field named T_STO (1 yes, 0 no) | disagrees | - | outside scope |
| 011-C4 | the stop setup time is set in TIMING4 (1 yes, 0 no) | agrees | - | outside scope |
| 011-C5 | FIFO_CTRL has a field named FMTILVL (1 yes, 0 no) | disagrees | - | outside scope |
| 011-C6 | writing 1 to FIFO_CTRL.FMTRST resets the format FIFO (1 yes, 0 no) | agrees | - | outside scope |
| 012-C1 | width of WKUP_CTRL.prescaler in bits | agrees | - | outside scope |
| 012-C2 | writing 0 to WKUP_CAUSE clears the wake-up request (1 yes, 0 no) | agrees | - | outside scope |
| 012-C3 | writing 1 to an INTR_STATE field clears the interrupt (1 yes, 0 no) | agrees | - | outside scope |
| 012-C4 | WKUP_THOLD_HI holds bits 63:32 of the threshold (1 yes, 0 no) | agrees | - | outside scope |
| 012-C5 | WKUP_THOLD_HI holds bits 31:0 of the threshold (1 yes, 0 no) | disagrees | - | outside scope |
| 012-C6 | writing 0 to WDOG_REGWEN locks the watchdog configuration (1 yes, 0 no) | agrees | - | outside scope |
| 013-C1 | width of the ping timer LFSR in bits | agrees | - | outside scope |
| 013-C2 | number of LFSR state bits used for the wait count and the alert ID | disagrees | - | outside scope |
| 013-C3 | highest LFSR state bit used to select the alert to ping | disagrees | - | outside scope |
| 013-C4 | the LFSR is reseeded about every 500k cycles, about every 16th ping (1 yes, 0 no) | agrees | - | outside scope |
| 013-C5 | the wait count is state bits [15:0] OR 3'b100 (1 yes, 0 no) | agrees | - | outside scope |
| 014-C1 | default NumPrinceRoundsHalf of prim_ram_1p_scr | agrees | - | outside scope |
| 014-C2 | NumPrinceRoundsHalf of Earl Grey's main SRAM | agrees | - | outside scope |
| 014-C3 | NumPrinceRoundsHalf of the Ibex instruction cache in Earl Grey | agrees | - | outside scope |
| 014-C4 | every scrambled SRAM in Earl Grey uses NumPrinceRoundsHalf = 3 (1 yes, 0 no) | disagrees | - | outside scope |
| 015-C1 | source 0 never raises an interrupt (1 yes, 0 no) | agrees | - | outside scope |
| 015-C2 | a target is notified only if the priority is strictly greater than its threshold (1 yes, 0 no) | agrees | - | outside scope |
| 015-C3 | an interrupt with priority 0 never notifies a target (1 yes, 0 no) | agrees | - | outside scope |
| 015-C4 | among pending interrupts of equal priority, the lowest ID is chosen (1 yes, 0 no) | agrees | - | outside scope |
| 015-C5 | a new request between assertion and completion of an interrupt is ignored (1 yes, 0 no) | agrees | - | outside scope |
| 015-C6 | a claim returns ID 0 when no enabled interrupt is pending (1 yes, 0 no) | agrees | - | outside scope |
| 016-C1 | health-test window in boot-time (bypass) mode after reset, in bits | agrees | agrees | same |
| 016-C2 | health-test window in FIPS mode after reset, in symbols | agrees | agrees | same |
| 016-C3 | health-test window in FIPS mode after reset, in bits | agrees | - | not found |
| 016-C4 | number of symbols used for the startup seed | agrees | disagrees | outside scope |
| 016-C5 | alert threshold after reset, in failing windows | agrees | agrees | same |
| 016-C6 | number of 32-bit ENTROPY_DATA reads per seed | agrees | - | outside scope |
| 016-C7 | default depth of the distribution FIFO, in 32-bit entries | agrees | - | outside scope |
| 017-C1 | longest pattern on a channel, in bits | agrees | - | outside scope |
| 017-C2 | largest number of repetitions | agrees | - | outside scope |
| 017-C3 | width of the clock pre-divider, in bits | agrees | - | outside scope |
| 017-C4 | the channel clock is slower than the I/O clock by 2 x (CLK_RATIO + 1) (1 yes, 0 no) | agrees | - | outside scope |
| 017-C5 | level of pcl while the channel is inactive, after reset | agrees | agrees | same |
| 018-C1 | last DIGEST register holding a SHA-2 256 digest | agrees | - | outside scope |
| 018-C2 | last DIGEST register holding a SHA-2 384 digest | disagrees | - | outside scope |
| 018-C3 | last DIGEST register holding a SHA-2 512 digest | agrees | - | outside scope |
| 018-C4 | ERR_CODE value of SwPushMsgWhenDisallowed | agrees | - | outside scope |
| 018-C5 | ERR_CODE value of SwInvalidConfig | agrees | - | outside scope |
| 018-C6 | SwPushMsgWhenShaDisabled is never reported (1 yes, 0 no) | agrees | - | outside scope |
| 019-C1 | lc_ctrl has two escalation inputs, and either one alone triggers the same response (1 yes, 0 no) | agrees | - | outside scope |
| 019-C2 | lc_ctrl has an escalation input named esc_wipe_secrets (1 yes, 0 no) | disagrees | - | outside scope |
| 019-C3 | one of the two escalation inputs leaves the life cycle state unchanged (1 yes, 0 no) | disagrees | - | outside scope |
| 019-C4 | an escalation input moves the FSM into EscalateSt (1 yes, 0 no) | agrees | - | outside scope |
| 019-C5 | on an erroneous state encoding the FSM moves into InvalidSt (1 yes, 0 no) | agrees | - | outside scope |
| 019-C6 | maximum number of transitions and transition attempts | agrees | - | outside scope |
| 019-C7 | minimum Hamming distance between FSM state encodings | agrees | - | outside scope |
| 020-C1 | MemSizeRam counts bytes (1 yes, 0 no), as stated at the earlier revision | disagrees | - | outside scope |
| 020-C2 | MemSizeRam counts bytes (1 yes, 0 no), as stated at the case's revision | agrees | - | outside scope |
| 020-C3 | InstSize counts bytes (1 yes, 0 no) | agrees | - | outside scope |
| 021-C1 | the type of keymgr_key_i is in keymgr_dpe's package (1 yes, 0 no) | disagrees | - | outside scope |
| 021-C2 | keymgr_key_i comes from the keymgr_dpe key manager (1 yes, 0 no) | agrees | - | outside scope |
| 021-C3 | keymgr_key_i is an input (1 yes, 0 no) | agrees | - | outside scope |
| 022-C1 | lc_clk_byp_ack_i is an output (1 yes, 0 no) | disagrees | - | outside scope |
| 022-C2 | lc_nvm_rma_ack_i is an output (1 yes, 0 no) | disagrees | - | outside scope |
| 022-C3 | the type of lc_otp_vendor_test_o, otp_ctrl_pkg::lc_otp_vendor_test_req_t, exists (1 yes, 0 no) | disagrees | - | outside scope |
| 022-C4 | esc_scrap_state0_tx_i is declared as prim_esc_pkg::esc_tx_t (1 yes, 0 no) | disagrees | - | outside scope |
| 022-C5 | jtag_i is an input (1 yes, 0 no) | agrees | - | outside scope |
| 022-C6 | lc_clk_byp_req_o is an output (1 yes, 0 no) | agrees | - | outside scope |
| 023-C1 | default of AlertAsyncOn | disagrees | - | outside scope |
| 023-C2 | Earl Grey's value of AlertAsyncOn | disagrees | - | outside scope |
| 023-C3 | default of IdcodeValue | agrees | - | outside scope |
| 023-C4 | Earl Grey's value of IdcodeValue | disagrees | - | outside scope |
| 024-C1 | cfg_tl_d_i is an input (1 yes, 0 no), first row | disagrees | - | outside scope |
| 024-C2 | cfg_tl_d_o is an output (1 yes, 0 no), first row | disagrees | - | outside scope |
| 024-C3 | cfg_tl_d_i is an input (1 yes, 0 no), second row | agrees | - | outside scope |
| 024-C4 | cfg_tl_d_o is an output (1 yes, 0 no), second row | agrees | - | outside scope |
| 025-C1 | default of NumBkdrTgts | disagrees | - | outside scope |
| 025-C2 | NumBkdrTgts in Earl Grey's CW340 FPGA top | disagrees | - | outside scope |
| 025-C3 | default of MaxWordWidthDiv32 | agrees | - | outside scope |
| 026-C1 | every Earl Grey sram_ctrl instance has InstrExec = 1 (1 yes, 0 no) | disagrees | - | outside scope |
| 026-C2 | default of InstrExec | agrees | - | outside scope |
| 026-C3 | the type of otp_en_sram_ifetch_i is otp_ctrl_pkg's (1 yes, 0 no) | disagrees | - | outside scope |
| 027-C1 | default of AsyncOn in prim_alert_sender | disagrees | - | outside scope |
| 027-C2 | default of AsyncOn in prim_alert_receiver | agrees | - | outside scope |
| 028-C1 | prim_flash has a port named flash_test_mode_a_i (1 yes, 0 no) | disagrees | - | outside scope |
| 028-C2 | the test-mode port is an input (1 yes, 0 no) | disagrees | - | outside scope |
| 028-C3 | the test-voltage port is an input (1 yes, 0 no) | disagrees | - | outside scope |
| 028-C4 | prim_flash has an output flash_alert_po (1 yes, 0 no) | disagrees | - | outside scope |
| 028-C5 | clk_i is an input (1 yes, 0 no) | agrees | - | outside scope |
| 028-C6 | tl_i is an input (1 yes, 0 no) | agrees | - | outside scope |
| 029-C1 | rom_ctrl has a parameter RndCnstRomNonce (1 yes, 0 no) | disagrees | - | outside scope |
| 029-C2 | rom_ctrl has a parameter RndCnstRomKey (1 yes, 0 no) | disagrees | - | outside scope |
| 029-C3 | default ROM size in bytes | agrees | - | outside scope |
| 029-C4 | Earl Grey's ROM size in bytes | agrees | - | outside scope |
| 030-C1 | the type of edn_o is otp_edn_req_t (1 yes, 0 no) | disagrees | - | outside scope |
| 030-C2 | the type of edn_i is otp_edn_rsp_t (1 yes, 0 no) | disagrees | - | outside scope |
| 030-C3 | the alert handler has localparams named EscCntWidth and AccuCntWidth (1 yes, 0 no) | disagrees | - | outside scope |
| 030-C4 | width of the escalation counters in Earl Grey, in bits | agrees | - | outside scope |
| 030-C5 | width of the accumulation counters in Earl Grey, in bits | agrees | - | outside scope |
| 031-C1 | the interface has parameters named CmdWidth, ErrWidth and PwrSeqWidth (1 yes, 0 no) | disagrees | - | outside scope |
| 031-C2 | width of the OTP command in Earl Grey, in bits | agrees | - | outside scope |
| 031-C3 | width of the error code in Earl Grey, in bits | agrees | - | outside scope |
| 031-C4 | number of OTP words in Earl Grey | disagrees | - | outside scope |
| 031-C5 | width of an OTP word in Earl Grey, in bits | agrees | - | outside scope |

## Statements the tool found outside the reference cases (9)

- **agrees** — `hw/ip/edn/doc/theory_of_operation.md` line 86 (prose):
  > The reset value is `0`, which means no `generate` commands are issued.
  - Register: `MAX_NUM_REQS_BETWEEN_RESEEDS` (named on line 85 above).
  - Stated value: 0.
  - Design reset value: 0 (`hw/ip/edn/rtl/edn_reg_top.sv` line 961).
- **agrees** — `hw/ip/rram_ctrl/doc/programmers_guide.md` line 39 (prose):
  > Instruction fetches via the host TL-UL port are disabled by default.
  - Register: `EXEC.EXEC` (the only register named in the paragraph (line 40)).
  - Stated value: 0.
  - Design reset value: 0 (`hw/ip/rram_ctrl/rtl/rram_ctrl_core_reg_top.sv` line 1780).
- **agrees** — `hw/ip/spi_host/doc/programmers_guide.md` line 37 (prose):
  > At reset all fields in `ERROR_ENABLE` are set, indicating that all error classes will trigger an interrupt.
  - Register: `ERROR_ENABLE` (named in the sentence).
  - Stated value: all set.
  - Design reset value: every field all ones (`hw/ip/spi_host/rtl/spi_host_reg_top.sv` line 1332).
- **agrees** — `hw/ip/spi_host/doc/programmers_guide.md` line 40 (prose):
  > At reset all fields in this register are cleared, meaning all event interrupts are disabled, and thus all transactions must be managed by polling the status register.
  - Register: `EVENT_ENABLE` (named on line 39 above).
  - Stated value: 0.
  - Design reset value: 0 (`hw/ip/spi_host/rtl/spi_host_reg_top.sv` line 1644).
- **agrees** — `hw/ip/spi_host/doc/theory_of_operation.md` line 629 (prose):
  > The SPI_HOST IP state machine is disabled on reset.
  - Register: `CONTROL.SPIEN` (the only register named in the paragraph (line 630)).
  - Stated value: 0.
  - Design reset value: 0 (`hw/ip/spi_host/rtl/spi_host_reg_top.sv` line 612).
- **name not in design** — `hw/ip_templates/pinmux/doc/programmers_guide.md` line 40 (table row):
  > 0                     | Constant zero (default)
  - Register: `periph_insel` (table header, line 38).
  - Stated value: 0.
  - Not a design name. Closest design names: `mio_periph_insel`.
  - If `mio_periph_insel` is meant: design reset value 0 (`hw/top_earlgrey/ip_autogen/pinmux/rtl/pinmux_reg_top.sv` line 7401), so the value agrees.
- **name not in design** — `hw/ip_templates/pinmux/doc/programmers_guide.md` line 44 (prose):
  > The global default at reset is `0`, but the default of individual signals can be overridden at design time, if needed.
  - Register: `periph_insel` (named on line 38 above).
  - Stated value: 0.
  - Not a design name. Closest design names: `mio_periph_insel`.
  - If `mio_periph_insel` is meant: design reset value 0 (`hw/top_earlgrey/ip_autogen/pinmux/rtl/pinmux_reg_top.sv` line 7401), so the value agrees.
- **agrees** — `hw/ip_templates/racl_ctrl/doc/programmers_guide.md` line 14 (prose):
  > Interrupts are disabled by default but can be enabled via the `INTR_ENABLE` register.
  - Register: `INTR_ENABLE` (named in the sentence).
  - Stated value: 0.
  - Design reset value: 0 (`hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_top.sv` line 442).
- **agrees** — `hw/top_earlgrey/ip_autogen/alert_handler/doc/theory_of_operation.md` line 389 (prose):
  > The interrupt timeout is disabled if this is set to 0 (default).
  - Register: `CLASSA_TIMEOUT_CYC_SHADOWED` (named on line 388 above).
  - Stated value: 0.
  - Design reset value: 0 (`hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_reg_top.sv` line 13687).
