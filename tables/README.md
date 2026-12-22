# Parameter and signal tables, checked against the RTL

Many of OpenTitan's hand-written documents describe a module's interface in tables: its parameters with their defaults and the values Earl Grey uses, and its signals with their direction and type. Nothing checks these tables against the RTL, and none of the other methods in this repository read them: the name checks look at register names, the review tool at reset values, and the AI model at register facts. The v0.2.0 comparison report found that two of the seven disagreements no method flagged were in a table or in a port list (cases 014 and 019).

[`check.py`](check.py) reads every table of the hand-written documentation and checks each row:

| Table | Recognized by its header | Checked against |
|---|---|---|
| Parameters | a "Parameter" (or "Localparam") column and a "Default" column, often also "Top Earlgrey" | the parameter's default in the module's RTL, and the value each Earl Grey instance of the module passes |
| Signals | a "Signal", "Port" or "Name" column and a "Direction" or "In/Out" column, sometimes also "Type" | the module's port list: the port must exist, with the same direction and type |

How it works ([`rtl.py`](rtl.py), standard library only):

- **The module a table describes** is the one, among the document's own module and the modules named in code style above the table, that has at least half of the table's names; if none has, any module with three quarters of them (this finds the pad wrapper of the pinmux document); if none has, a module named in the document with a third of them, so that a table whose names are mostly outdated is still checked. The report says how each module was chosen.
- **Parameters and ports** are read from the module's header. Constants are resolved through the module's own parameters, the localparams in its body, the packages it imports and the packages in its directory.
- **Earl Grey's values** come from the instances in its generated top-level RTL (`top_earlgrey.sv`, `earlgrey_pd_main.sv`, `earlgrey_pd_aon.sv`); a value passed from the top level is resolved through `top_earlgrey`'s parameters and any override by the ASIC chip top. A module instantiated below the top level (for example inside sram_ctrl) is not checked for its Earl Grey value.
- **Values** are evaluated only if they are simple constants: numbers in any SystemVerilog form, sizes like 32KiB, sums and products, replications, concatenations of sized constants and bit slices of them, and names that resolve to one of these. Anything else, such as "(see RTL)" or a `$clog2`, is reported as *not evaluated*, never guessed.
- **Types** agree if they are the same after dropping `logic`, or if one side omits the package; *type differs (package)* means the same type name in another package.
- For a localparam of a module rendered for Earl Grey from a template, the "Default" column is the template's default, which the rendered RTL does not show; only the Earl Grey column is checked.

Every finding was then read against the RTL and classified in [`review.json`](review.json).

## Results

At the recorded revision ([`results/report.md`](results/report.md)): 39 tables (12 parameter, 27 signal) with 378 rows and 477 checks.

| Outcome | Parameter checks | Signal checks |
|---|---:|---:|
| disagrees | 9 | 4 |
| type differs | 0 | 11 |
| type differs (package) | 0 | 2 |
| name not in design | 9 | 7 |
| agrees | 43 | 289 |
| not evaluated | 35 | 0 |
| not instantiated at the top level | 14 | 0 |
| module not identified | 0 | 54 |

Of the 42 findings (the first four rows), reading them showed:

| Class | Findings | What they are |
|---|---:|---|
| The documentation disagrees with the design | 35 | parameters the module does not have under that name (8), wrong defaults (5), wrong Earl Grey values (4), ports that do not exist (7), wrong directions (4), wrong types (7) |
| The design's declaration is inconsistent | 5 | the table gives the intended type and the port is declared with another type of the same width: lc_ctrl's escalation ports declare the response type for the request and the other way round (4), and `otp_manuf_state_i` is declared as a device ID |
| Not a disagreement | 2 | a Type cell that describes rather than names a type, and a parameter of a submodule listed with the module |

Some of the 35:

- **lc_ctrl signal table:** `lc_clk_byp_ack_i` and `lc_nvm_rma_ack_i` listed as outputs (both are inputs), and two OTP vendor-test ports with types that do not exist.
- **rv_core_ibex signal table:** `cfg_tl_d_i` listed as an output and `cfg_tl_d_o` as an input, described as an outgoing request and an incoming response. The same table lists both ports a second time, correctly.
- **bkdr_loader:** the table gives 13 RAM targets; the register description, the RTL and the list of targets give 7.
- **sram_ctrl:** `InstrExec` is 1 for Earl Grey according to the table, but two of the four instances pass 0.
- **AES:** the key sideload port's type is written `keymgr_pgk::hw_key_req_t`, a typo of the old key manager's package. Between the earlier revision (2026-05-01) and the recorded one, the design moved to `keymgr_dpe_pkg` and the row's link was updated to the new key manager, but its type was not.
- **prim_alert_sender/receiver:** one default, 1'b0, is given for `AsyncOn` in both; the sender's default is 1'b1.

Cases 021 to 031 record eleven groups of these findings as reference cases.

### Later and earlier revisions

[`revisions/`](../revisions/README.md) runs the same checks on OpenTitan's master branch of 2026-12-21 and on the earlier revision of 2026-05-01. Of the 40 findings that are disagreements or inconsistent declarations:

- 39 were already there on 2026-05-01;
- 17 of the 35 documentation disagreements are **corrected on master** (lc_ctrl's tables rewritten, the AES type, the prim_ram_1p_scr depth, the sram_ctrl Earl Grey value and port type, the OTP macro constants, and the otp_ctrl and lc_ctrl `AlertAsyncOn` defaults). None of them was reported upstream from this repository; they were corrected on OpenTitan's master branch independently. The other 18, and the 5 inconsistent declarations, are still there.

That about half of the documentation disagreements were corrected upstream within seven weeks, without any report, is evidence independent of this repository's own readings that they were real errors.

## Running

```sh
python3 tables/check.py --opentitan <checkout> --out report.md --json report.json
```

Any OpenTitan checkout with `hw/` works; it runs in under a second. CI re-runs it at the recorded revision and compares the report with [`results/report.md`](results/report.md).

## Limitations

- Only tables with a parameter or a signal column and a default or direction column are checked: 39 of the 215 tables in the hand-written documents. Tables of register fields, error codes, timings and protocol fields are not.
- 54 signal checks found no module: the table describes struct fields or an interface of a submodule that the document does not name.
- Values are evaluated only when they are simple constants; 35 parameter cells were not evaluated.
- Types are compared by name; two types with different names and the same width are reported, which is how the five inconsistent declarations were found, but also means a renamed type alias would be reported.
- The module choice is a heuristic and the report shows it for every table; a wrong choice would show up as rows whose names are not in the design.
- The classifications are the author's readings, each with the evidence it rests on.
