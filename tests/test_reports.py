"""Tests for reports/methods.py."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "reports"))

import methods  # noqa: E402
import retrieval_pairs  # noqa: E402


class MethodsTest(unittest.TestCase):

    def test_template_and_earlgrey_copy_share_a_key(self):
        self.assertEqual(methods.doc_key("hw/ip_templates/alert_handler/doc/programmers_guide.md"),
                         methods.doc_key("hw/top_earlgrey/ip_autogen/alert_handler/doc/programmers_guide.md"))
        self.assertEqual(methods.doc_key("hw/ip/uart/doc/theory_of_operation.md"),
                         "uart/doc/theory_of_operation.md")

    def test_name_hits_by_name_or_place_and_same_ip_only(self):
        findings = [
            {"ip": "uart", "name": "STATUS.BREAK", "kind": "not in description",
             "places": ["hw/ip/uart/doc/theory_of_operation.md:159"]},
            {"ip": "uart", "name": "CTRL.X", "kind": "not in description",
             "places": ["hw/ip/uart/doc/theory_of_operation.md:7"]},
            {"ip": "i2c", "name": "STATUS.BREAK", "kind": "not in description", "places": []},
        ]
        by_name = {"file": "hw/ip/uart/doc/theory_of_operation.md", "line": 160,
                   "text": "can be read from the `STATUS.BREAK` bit"}
        by_place = {"file": "hw/ip/uart/doc/theory_of_operation.md", "line": 7, "text": "no names"}
        self.assertEqual(methods.name_hits(by_name, "uart", findings),
                         ["STATUS.BREAK (not in description)"])
        self.assertEqual(methods.name_hits(by_place, "uart", findings),
                         ["CTRL.X (not in description)"])
        self.assertEqual(methods.name_hits(by_name, "pinmux", findings[2:]), [])


class FlagsTest(unittest.TestCase):

    def test_what_counts_as_flagging_a_disagreement(self):
        row = {"names": ["X.Y (not in description)"], "review": ["agrees"], "context": [],
               "tables": ["agrees", "disagrees"], "ai": []}
        self.assertTrue(methods.flags(row, "names"))
        self.assertFalse(methods.flags(row, "review"))      # agreement is not a flag
        self.assertFalse(methods.flags(row, "context"))
        self.assertTrue(methods.flags(row, "tables"))
        self.assertEqual(methods.flagged(row), ["names", "tables"])
        rows = [dict(row, label="disagrees"), {**{m: None for m in methods.METHODS}, "label": "disagrees"}]
        c = methods.counts(rows, methods.METHODS)
        self.assertEqual((c["scanned"], c["names"], c["tables"], c["none"]), (1, 1, 1, 0))


class RetrievalPairsTest(unittest.TestCase):

    def test_exact_mcnemar(self):
        self.assertEqual(retrieval_pairs.mcnemar_exact(0, 0), 1.0)
        self.assertAlmostEqual(retrieval_pairs.mcnemar_exact(0, 5), 0.0625)
        self.assertAlmostEqual(retrieval_pairs.mcnemar_exact(10, 14), 0.5413, places=4)
        self.assertEqual(retrieval_pairs.mcnemar_exact(3, 6), retrieval_pairs.mcnemar_exact(6, 3))


if __name__ == "__main__":
    unittest.main()
