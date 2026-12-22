"""Tests for the table checks (tables/), on small made-up inputs."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tables"))

import importlib.util  # noqa: E402

import rtl  # noqa: E402

# claims/ also has a check.py, which other tests import as "check".
_spec = importlib.util.spec_from_file_location("table_check", ROOT / "tables/check.py")
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)

MODULE = """
module foo
  import foo_pkg::*;
#(
  parameter int unsigned Depth = 16*1024, // words
  parameter logic [NumAlerts-1:0] AlertAsyncOn = {NumAlerts{1'b1}},
  parameter bit Exec = 1
) (
  input  logic          clk_i,
  input  foo_pkg::req_t req_i,
  output foo_pkg::rsp_t rsp_o,
  input  logic [3:0]    ack_i
);
endmodule
"""

PKG = """
package foo_pkg;
  parameter int NumAlerts = 3;
  localparam logic [7:0] Bits = {4'h1, 1'b0, 3'b101};
endpackage
"""

TOP = """
module top_earlgrey (
);
  foo #(
    .Exec(1'b0)
  ) u_foo_a (
  );
  foo #(
  ) u_foo_b (
  );
endmodule
"""

DOC = """# Interfaces

Parameter      | Default | Top Earlgrey | Description
---------------|---------|--------------|------------
`Depth`        | 512     | multiple     | Words.
`AlertAsyncOn` | 2'b11   | (see RTL)    |
`Exec`         | 1       | 1            | Execute.
`Missing`      | 4       | 4            |

Signal   | Direction | Type             | Description
---------|-----------|------------------|------------
`req_i`  | `input`   | `foo_pkg::req_t` | Request.
`rsp_o`  | `input`   | `rsp_t`          | Response.
`ack_i`  | `input`   | `bar_pkg::ack_t` | Ack.
`gone_o` | `output`  | `logic`          | Removed.
"""


def checkout(tmp: Path) -> Path:
    (tmp / "hw/ip/foo/rtl").mkdir(parents=True)
    (tmp / "hw/ip/foo/doc").mkdir(parents=True)
    (tmp / "hw/top_earlgrey/rtl/autogen").mkdir(parents=True)
    (tmp / "hw/ip/foo/rtl/foo.sv").write_text(MODULE)
    (tmp / "hw/ip/foo/rtl/foo_pkg.sv").write_text(PKG)
    (tmp / "hw/top_earlgrey/rtl/autogen/top_earlgrey.sv").write_text(TOP)
    (tmp / "hw/ip/foo/doc/interfaces.md").write_text(DOC)
    return tmp


class RtlTest(unittest.TestCase):
    def test_module_header(self):
        mod = rtl.parse_module(MODULE, "foo.sv")
        self.assertEqual(list(mod.params), ["Depth", "AlertAsyncOn", "Exec"])
        self.assertEqual(mod.params["Depth"].default, "16*1024")
        self.assertEqual(mod.ports["rsp_o"].direction, "output")
        self.assertEqual(mod.ports["ack_i"].type, "logic [3:0]")

    def test_evaluate(self):
        consts = {"NumAlerts": "3"}
        self.assertEqual(rtl.evaluate("16*1024"), 16384)
        self.assertEqual(rtl.evaluate("{NumAlerts{1'b1}}", consts), 7)
        self.assertEqual(rtl.evaluate("32KiB"), 32768)
        self.assertEqual(rtl.evaluate("0x1000_0000 + 1"), 0x10000001)
        self.assertEqual(rtl.evaluate("{4'h1, 1'b0, 3'b101}"), 0b00010101)
        self.assertEqual(rtl.evaluate("Bits[2:0]", {"Bits": "{4'h1, 1'b0, 3'b101}"}), 5)
        self.assertIsNone(rtl.evaluate("$clog2(Depth)"))

    def test_types(self):
        self.assertEqual(check.compare_types("rsp_t", "foo_pkg::rsp_t"), "agrees")
        self.assertEqual(check.compare_types("bar_pkg::ack_t", "foo_pkg::ack_t"),
                         "type differs (package)")
        self.assertEqual(check.compare_types("esc_tx_t", "esc_rx_t"), "type differs")


class ScanTest(unittest.TestCase):
    def test_parameter_and_signal_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            findings, tables = check.scan(checkout(Path(tmp)))
        got = {(f["name"], f.get("column")): f["outcome"] for f in findings}
        self.assertEqual(got[("Depth", "default")], "disagrees")           # 512 vs 16384
        self.assertEqual(got[("Depth", "top earlgrey")], "disagrees")      # both instances 16384
        self.assertEqual(got[("AlertAsyncOn", "default")], "disagrees")    # 2'b11 vs 3'b111
        self.assertEqual(got[("AlertAsyncOn", "top earlgrey")], "not evaluated")
        self.assertEqual(got[("Exec", "default")], "agrees")
        self.assertEqual(got[("Exec", "top earlgrey")], "disagrees")       # instance a passes 0
        self.assertEqual(got[("Missing", "default")], "name not in design")
        self.assertEqual(got[("req_i", "type")], "agrees")
        self.assertEqual(got[("rsp_o", "direction")], "disagrees")
        self.assertEqual(got[("rsp_o", "type")], "agrees")
        self.assertEqual(got[("ack_i", "type")], "type differs")
        self.assertEqual(got[("gone_o", "signal")], "name not in design")
        self.assertEqual([t["module"] for t in tables], ["foo", "foo"])


if __name__ == "__main__":
    unittest.main()
