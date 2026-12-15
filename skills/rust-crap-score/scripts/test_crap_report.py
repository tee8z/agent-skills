#!/usr/bin/env python3
"""Check report arithmetic, coverage joins, and failure handling without Rust tools."""

import json
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("crap-report.sh").resolve()


class CrapReportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="crap report ")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "Cargo.toml").write_text(
            '[package]\nname = "report-fixture"\nversion = "0.1.0"\n'
        )
        (self.root / "src").mkdir()
        (self.root / "src/lib.rs").write_text(
            "pub fn choose(value: bool) -> u8 {\n"
            "    if value { 1 } else { 0 }\n"
            "}\n"
            "\n"
            "pub fn other() -> u8 {\n"
            "    1\n"
            "}\n"
        )
        self.inputs = self.root / "saved"
        self.inputs.mkdir()
        self.output = self.root / "target/crap"

    def function(self, complexity=2, **changes):
        return dict(
            {"file": "src/lib.rs", "function": "choose", "start_line": 1,
             "end_line": 3, "mccabe": complexity},
            **changes,
        )

    def lcov(self, lines, source="src/lib.rs"):
        return "SF:" + source + "\n" + "".join(
            f"DA:{line},{hits}\n" for line, hits in lines
        ) + "end_of_record\n"

    def inputs_for(self, functions, coverage):
        # Compact JSON is valid saved input, independent of Knots' pretty printer.
        (self.inputs / "complexity.json").write_text(json.dumps(functions))
        (self.inputs / "coverage.lcov").write_text(coverage)

    def run_report(self, *extra):
        return subprocess.run(
            ["bash", str(SCRIPT), "--root", str(self.root),
             "--input-dir", "saved", *extra],
            cwd=self.temp.name,
            text=True,
            capture_output=True,
            timeout=15,
        )

    def report(self):
        return json.loads((self.output / "crap.json").read_text())

    def test_formula_and_strict_threshold(self):
        for complexity, hits, expected, exit_code in [
            (3, (0, 0), 12.0, 0),
            (4, (0, 0), 20.0, 1),
            (10, (1, 0), 22.5, 1),
            (10, (1, 1), 10.0, 0),
            (20, (1, 1), 20.0, 1),
        ]:
            with self.subTest(complexity=complexity, hits=hits):
                self.inputs_for([self.function(complexity)], self.lcov(zip((1, 2), hits)))
                result = self.run_report()
                self.assertEqual(result.returncode, exit_code, result.stderr)
                row = self.report()["functions"][0]
                self.assertEqual(row["crap"], expected)
                self.assertEqual(row["executable_lines"], 2)
                self.assertTrue((self.output / "crap.md").exists())

    def test_duplicate_contexts_merge_by_canonical_file_and_line(self):
        coverage = self.lcov([(1, 1), (2, 0)]) + self.lcov(
            [(1, 0), (2, 1)], str(self.root / "src/../src/lib.rs")
        )
        function = self.function()
        self.inputs_for([function, function], coverage)
        result = self.run_report()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = self.report()
        self.assertEqual(len(report["functions"]), 1)
        self.assertEqual(report["functions"][0]["coverage_fraction"], 1)
        self.assertEqual(report["metadata"]["lcov_raw_workspace_record_count"], 2)
        self.assertEqual(report["metadata"]["lcov_executable_lines"], 2)

    def test_nested_function_lines_are_not_assigned_to_parent(self):
        self.inputs_for(
            [self.function(end_line=7), self.function(function="nested", start_line=2)],
            self.lcov([(1, 0), (2, 1), (3, 1), (6, 0)]),
        )
        result = self.run_report()
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = {row["function"]: row for row in self.report()["functions"]}
        self.assertEqual(rows["choose"]["executable_lines"], 2)
        self.assertEqual(rows["choose"]["covered_lines"], 0)
        self.assertEqual(rows["nested"]["coverage_fraction"], 1)

    def test_uninstrumented_functions_are_unknown_and_empty_measurement_fails(self):
        self.inputs_for([self.function()], self.lcov([(6, 1)]))
        result = self.run_report()
        self.assertEqual(result.returncode, 2, result.stderr)
        row = self.report()["functions"][0]
        self.assertEqual(row["status"], "zero_instrumented_lines")
        self.assertIsNone(row["crap"])
        self.assertIsNone(row["coverage_fraction"])
        self.assertIn("not a passing measurement", result.stderr)

    def test_conflicting_duplicate_complexities_are_rejected(self):
        self.inputs_for([self.function(2), self.function(3)], self.lcov([(1, 1)]))
        result = self.run_report()
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("conflicting Knots", result.stderr)
        self.assertFalse(self.output.exists())

    def test_invalid_json_and_lcov_do_not_replace_a_previous_report(self):
        self.inputs_for([self.function()], self.lcov([(1, 1)]))
        self.assertEqual(self.run_report().returncode, 0)
        previous = (self.output / "crap.json").read_bytes()
        (self.inputs / "complexity.json").write_text('[{"file":"src/lib.rs"}')
        self.assertEqual(self.run_report().returncode, 2)
        self.assertEqual((self.output / "crap.json").read_bytes(), previous)
        self.inputs_for([self.function()], "SF:src/lib.rs\nDA:1,-1\nend_of_record\n")
        self.assertEqual(self.run_report().returncode, 2)
        self.assertEqual((self.output / "crap.json").read_bytes(), previous)
        self.assertEqual(list((self.root / "target").glob(".crap-report.*")), [])

    def test_output_is_confined_to_target(self):
        self.inputs_for([self.function()], self.lcov([(1, 1)]))
        result = self.run_report("--output-dir", "src/report")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse((self.root / "src/report").exists())
        (self.root / "target").mkdir()
        (self.root / "target/escape").symlink_to(self.inputs, target_is_directory=True)
        self.assertEqual(self.run_report("--output-dir", "target/escape/report").returncode, 2)
        self.assertFalse((self.inputs / "report").exists())

    def test_saved_inputs_do_not_claim_live_tool_verification_or_a_new_scope(self):
        self.inputs_for([self.function()], self.lcov([(1, 1)]))
        self.assertEqual(self.run_report().returncode, 0)
        metadata = self.report()["metadata"]
        self.assertEqual(metadata["input_mode"], "saved")
        self.assertIsNone(metadata["coverage_tool"])
        self.assertIsNone(metadata["source_roots"])
        self.assertEqual(self.run_report("--source", "src").returncode, 2)


if __name__ == "__main__":
    unittest.main()
