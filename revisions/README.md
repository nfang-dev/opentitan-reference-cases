# Findings across revisions: persistent, resolved or not yet reverified

Documentation and design keep changing after the revision a finding is recorded at. Case 002 already showed a register the documentation described before the design had it, and case 001's table entry was corrected on master two weeks after the case was recorded. A finding is only useful if it says whether it still holds.

[`status.py`](status.py) takes every finding at the recorded revision ([`0ea5236fe749`](https://github.com/lowRISC/opentitan/tree/0ea5236fe749e70ba18f56ba19c4be982ef46da7), 2026-11-03) and runs the check that found it again on two other checkouts: an earlier revision ([`63c8a5025a0b`](https://github.com/lowRISC/opentitan/tree/63c8a5025a0b02f50c3502e8ae0653cfd4a36ff9), 2026-05-01, the one the retrieval experiment and case 020 use) and a later one (OpenTitan's master branch, [`f4e698640560`](https://github.com/lowRISC/opentitan/tree/f4e6986405601a74d1a2f009a4209996733fd74b), 2026-12-21).

| Finding | Re-checked by | Present at another revision if |
|---|---|---|
| a case claim labeled *disagrees* | `tools/check_case.py` | all of the claim's quoted requirement and design lines are found unchanged (they may move) |
| a name-check finding of a name the description does not have, or the wrong register | `claims/names.py`, in its own process with that checkout's register tool | the same IP has the same finding |
| a table finding read as a disagreement or an inconsistent declaration | `tables/check.py` | the same row gives the same outcome |
| a review-tool statement that does not agree | `review/statements.py` | the same document has a statement about the same name with the same outcome |

At the later revision a finding still reported is **persistent**. One that is not is **not yet reverified**: the check no longer reports it, but only reading the later revision tells whether the documentation was corrected, the design changed to match, or the text merely moved out of the check's reach. Each of those was read, and the reading is recorded in [`review.json`](review.json); a finding read and found corrected is **resolved**.

## Results

[`results/status.md`](results/status.md):

| Source | Findings | Persistent | Not yet reverified | ... read: resolved | ... read: still there |
|---|---:|---:|---:|---:|---:|
| Reference cases | 55 | 36 | 18 | 14 | 4 |
| Name checks | 38 | 31 | 7 | 7 | 0 |
| Table checks | 40 | 23 | 17 | 17 | 0 |
| Review tool | 4 | 3 | 1 | 1 | 0 |

The sources overlap (some case claims are also name-check findings), so the rows do not add up to distinct errors. Case 020's disagreeing claim is quoted from the earlier revision by design and is counted as resolved before the recorded revision.

What the readings showed:

- **Corrected in the documentation** (35, counting each source separately): case 001's table default; case 019's escalation section, rewritten to name the two channels the design has; the AES, lc_ctrl, prim_ram_1p_scr, sram_ctrl and OTP tables (17 table findings, and 11 claims of cases 021, 022, 023, 026 and 031); three register names (two of them also proposed in lowRISC/opentitan#32162, which is not merged).
- **Resolved by a design change** (4): csrng's internal-state write registers, which the documentation described before the design had them.
- **Still there although the check no longer matches** (4): case 004's sentence is unchanged while the design lines it was compared with were reworded; case 013's text is unchanged while Earl Grey's alert count went from 69 to 70, and the bit widths it gives still do not fit (2 claims); case 022's escalation row changed its description but still gives the type the RTL does not declare.

None of these corrections came through this repository: its pull requests to OpenTitan (named in the main README) are not merged, and the table findings were never reported.

At the earlier revision, 39 of the 40 table findings and 34 of the 38 name findings were already there (the exceptions are documents or registers that did not exist yet). For case claims the count is lower, 37 of 55, because a claim is counted as present only if all its quoted lines are found word for word; several design lines were worded differently in May, although the disagreement may have existed.

## Running

```sh
# OpenTitan at the earlier revision and at a later one (hw/, doc/ and util/ are enough).
python3 revisions/status.py --earlier ot-earlier --later ot-master --out status.md --json status.json
```

The name checks need reggen's Python dependencies (`pip install hjson mako semantic_version tabulate`). The run takes about 15 seconds. CI runs it on every change with the later revision fixed to the commit above, so the report is reproduced exactly; running it on a newer master gives a newer status, and findings it newly reports as not yet reverified need reading.

## Limitations

- A finding is matched by the same check finding the same thing. A finding that moved to another document, or whose name changed, is reported as not yet reverified even if the error is still there; that is why each one is read.
- The readings are the author's, each with the evidence in the later revision it rests on.
- Only findings at the recorded revision are tracked. New errors introduced on master after 2026-11-03 are not looked for here.
