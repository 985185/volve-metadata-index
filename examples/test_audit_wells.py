import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from audit_wells import classify, compare, read_labels


class WellAuditTests(unittest.TestCase):
    def test_only_block_separator_is_equivalent(self):
        for suffix in ("F-1", "F-11T2", "19SR"):
            with self.subTest(suffix=suffix):
                a, b = "15_9-" + suffix, "15/9-" + suffix
                self.assertEqual(classify(a, b), "separator_only")
                self.assertEqual(classify(b, a), "separator_only")
                self.assertEqual(classify(a, a), "same_label")

    def test_distinct_labels(self):
        for a, b in [("15_9-F-1", "15/9-F-10"),
                     ("15_9-F-1", "15/9-F-1A"),
                     ("15_9-F-11", "15/9-F-11T2"),
                     ("15_9_19_S", "15/9-19SR")]:
            with self.subTest(pair=(a, b)):
                self.assertEqual(classify(a, b), "different_label")

    def test_group_is_not_resolved_to_a_single_branch(self):
        self.assertEqual(classify("", "15/9-19S&SR"), "grouped")
        self.assertEqual(classify("15/9-19S&SR", "15/9-19S"), "grouped")

    def test_blank_is_not_a_match_or_an_absent_path(self):
        self.assertEqual(classify("", " "), "both_blank")
        self.assertEqual(classify("15_9_19_S", ""), "one_blank")
        self.assertEqual(classify(None, ""), "path_not_in_catalog")

    def test_exact_paths_and_original_values(self):
        catalog = {"a/log": "15_9-F-1", "b/log": "15_9-F-10", "extra": ""}
        export = {"a/log": "15/9-F-1", "b/log": "15/9-F-1", "A/log": ""}
        stream = io.StringIO()
        with redirect_stdout(stream):
            result = compare(catalog, export, details=True)
        self.assertEqual(result, {"export_rows": 3, "counts": {
            "separator_only": 1, "different_label": 1, "path_not_in_catalog": 1}})
        first, second = map(json.loads, stream.getvalue().splitlines())
        self.assertEqual(first, {"status": "different_label", "path": "b/log",
                                 "catalog": "15_9-F-10", "export": "15/9-F-1"})
        self.assertIsNone(second["catalog"])

    def test_named_columns_bom_and_quoted_paths(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "input.csv"
            path.write_text('\ufeffwell,bucket,path\n15/9-F-1,logs,"a,b"\n', encoding="utf-8")
            self.assertEqual(read_labels(path), {"a,b": "15/9-F-1"})

    def test_reject_ambiguous_or_invalid_input(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "input.csv"
            for text in ["well\na", "path,well,well\na,x,y", "path,well\na",
                         "path,well\na,b,c", "path,well\n,x", "path,well\na,x\na,y"]:
                with self.subTest(text=text), self.assertRaises(ValueError):
                    path.write_text(text, encoding="utf-8")
                    read_labels(path)
