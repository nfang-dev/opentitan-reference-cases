# Scan: reset and default values stated in the documentation

OpenTitan revision `0ea5236fe749e70ba18f56ba19c4be982ef46da7`. Every hand-written document in the retrieval corpus was read; 22 statements give a value the tool can compare. Statements are also attributed from their paragraph and heading (`--context`, v0.3.0).

| Outcome | Statements |
|---|---|
| disagrees | 2 |
| name not in design | 3 |
| agrees | 17 |

## disagrees

- **disagrees** — `hw/ip/entropy_src/doc/theory_of_operation.md` line 44 (prose):
  > By default, 1024 tested symbols of RngBusWidth bits (1024 1-bit symbols when running in single-channel mode) are used for producing the startup seed.
  - Register: `HEALTH_TEST_WINDOWS.FIPS_WINDOW` (the only register named in the paragraph (line 43)).
  - Stated value: 1024 (0x400).
  - Design reset value: 512 (0x200) (`hw/ip/entropy_src/rtl/entropy_src_reg_top.sv` line 1130).
- **disagrees** — `hw/ip_templates/pinmux/doc/programmers_guide.md` line 48 (table row):
  > 0                     | Constant zero (default)
  - Register: `mio_outsel` (table header, line 46).
  - Stated value: 0.
  - Design reset value: 2 (`hw/top_earlgrey/ip_autogen/pinmux/rtl/pinmux_reg_top.sv` line 12012, 47 instances).

## name not in design

- **name not in design** — `hw/ip_templates/alert_handler/doc/programmers_guide.md` line 53 (prose):
  > - Determine whether to enable the escalation signal, and set the `CLASSA_CTRL_SHADOWED.E0_EN` bit accordingly (default is enabled).
  - Register: `CLASSA_CTRL_SHADOWED.E0_EN` (named in the sentence).
  - Stated value: enabled.
  - Not a design name. Closest design names: `classa_ctrl_shadowed.en_e0`.
  - If `classa_ctrl_shadowed.en_e0` is meant: design reset value 1 (`hw/top_earlgrey/ip_autogen/alert_handler/rtl/alert_handler_reg_top.sv` line 13258), so the value agrees.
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

## agrees

- **agrees** — `hw/ip/csrng/doc/programmers_guide.md` line 155 (prose):
  > After reset, reading, writing and halting are enabled for all instances.
  - Register: `INT_STATE_READ_ENABLE.INT_STATE_READ_ENABLE` (named in the paragraph (line 149); shares enable, read, state with the sentence and heading).
  - Stated value: all set.
  - Design reset value: every field all ones (`hw/ip/csrng/rtl/csrng_reg_top.sv` line 1089).
- **agrees** — `hw/ip/csrng/doc/programmers_guide.md` line 155 (prose):
  > After reset, reading, writing and halting are enabled for all instances.
  - Register: `INT_STATE_HALT_ENABLE.INT_STATE_HALT_ENABLE` (named in the paragraph (line 153); shares enable, halt, state with the sentence and heading).
  - Stated value: all set.
  - Design reset value: every field all ones (`hw/ip/csrng/rtl/csrng_reg_top.sv` line 2208).
- **agrees** — `hw/ip/edn/doc/theory_of_operation.md` line 86 (prose):
  > The reset value is `0`, which means no `generate` commands are issued.
  - Register: `MAX_NUM_REQS_BETWEEN_RESEEDS` (named on line 85 above).
  - Stated value: 0.
  - Design reset value: 0 (`hw/ip/edn/rtl/edn_reg_top.sv` line 961).
- **agrees** — `hw/ip/entropy_src/doc/theory_of_operation.md` line 23 (prose):
  > Health testing will still be performed on boot-time mode entropy, but the window of checking is, by default, 384 bits instead of 2048 bits.
  - Register: `health_test_windows.bypass_window` (no register named nearby; every word of the field's name (bypas, window) is in the sentence or heading).
  - Stated value: 384 (0x180).
  - Design reset value: 384 (0x180) (`hw/ip/entropy_src/rtl/entropy_src_reg_top.sv` line 1158).
- **agrees** — `hw/ip/entropy_src/doc/theory_of_operation.md` line 31 (prose):
  > By default, 512 tested symbols are used.
  - Register: `HEALTH_TEST_WINDOWS.FIPS_WINDOW` (named in the paragraph (line 30); shares fip, test with the sentence and heading).
  - Stated value: 512 (0x200).
  - Design reset value: 512 (0x200) (`hw/ip/entropy_src/rtl/entropy_src_reg_top.sv` line 1130).
- **agrees** — `hw/ip/entropy_src/doc/theory_of_operation.md` line 97 (prose):
  > By default, the threshold is set to two, such that the occurrence of two failing test cycles back-to-back would provide a very low &alpha; value.
  - Register: `ALERT_THRESHOLD.ALERT_THRESHOLD` (the only register named in the paragraph (line 95)).
  - Stated value: 2.
  - Design reset value: 2 (`hw/ip/entropy_src/rtl/entropy_src_reg_top.sv` line 1649).
- **agrees** — `hw/ip/pattgen/doc/programmers_guide.md` line 44 (prose):
  > By default, the `pcl` and `pda` outputs are zero when pattgen is inactive (i.e., when pattgen is disabled or after it has sent all data bits).
  - Register: `CTRL.INACTIVE_LEVEL_PCL` (named in the paragraph (line 45); shares inactive, level, pcl with the sentence and heading).
  - Stated value: 0.
  - Design reset value: 0 (`hw/ip/pattgen/rtl/pattgen_reg_top.sv` line 509, 2 instances).
- **agrees** — `hw/ip/pattgen/doc/programmers_guide.md` line 44 (prose):
  > By default, the `pcl` and `pda` outputs are zero when pattgen is inactive (i.e., when pattgen is disabled or after it has sent all data bits).
  - Register: `CTRL.INACTIVE_LEVEL_PDA` (named in the paragraph (line 45); shares inactive, level, pda with the sentence and heading).
  - Stated value: 0.
  - Design reset value: 0 (`hw/ip/pattgen/rtl/pattgen_reg_top.sv` line 537, 2 instances).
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
- **agrees** — `hw/ip_templates/pinmux/doc/programmers_guide.md` line 53 (prose):
  > The global default at reset is `2`, but the default of individual signals can be overridden at design time, if needed.
  - Register: `mio_outsel` (named on line 46 above).
  - Stated value: 2.
  - Design reset value: 2 (`hw/top_earlgrey/ip_autogen/pinmux/rtl/pinmux_reg_top.sv` line 12012, 47 instances).
- **agrees** — `hw/ip_templates/pinmux/doc/programmers_guide.md` line 66 (table row):
  > 0                             | -                              | Drive (default)
  - Register: `dio_pad_sleep_en` (table header, line 64).
  - Stated value: 0.
  - Design reset value: 0 (`hw/top_earlgrey/ip_autogen/pinmux/rtl/pinmux_reg_top.sv` line 32865, 16 instances).
- **agrees** — `hw/ip_templates/pinmux/doc/programmers_guide.md` line 66 (table row):
  > 0                             | -                              | Drive (default)
  - Register: `mio_pad_sleep_en` (table header, line 64).
  - Stated value: 0.
  - Design reset value: 0 (`hw/top_earlgrey/ip_autogen/pinmux/rtl/pinmux_reg_top.sv` line 28832, 47 instances).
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
