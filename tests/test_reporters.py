"""
Tests for reporter modules.
"""

import os
import sys
import json
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aicodeguard.rules.base import Issue
from aicodeguard.reporters.console import ConsoleReporter
from aicodeguard.reporters.json_reporter import JSONReporter
from aicodeguard.reporters.sarif_reporter import SARIFReporter
from aicodeguard.reporters.html_reporter import HTMLReporter


def make_issue(rule_id="PY001", rule_name="Test Rule", severity="error",
               language="python", filepath="/test/test.py", line=1,
               column=1, message="Test message", snippet="test snippet"):
    """Create a test Issue object."""
    return Issue(
        rule_id=rule_id,
        rule_name=rule_name,
        severity=severity,
        language=language,
        filepath=filepath,
        line=line,
        column=column,
        message=message,
        snippet=snippet,
    )


class TestConsoleReporter(unittest.TestCase):
    """Tests for the console reporter."""

    def test_empty_issues(self):
        reporter = ConsoleReporter(use_color=False)
        output = reporter.generate_report([])
        self.assertIn("No issues found", output)

    def test_with_issues(self):
        issues = [
            make_issue(severity="error"),
            make_issue(rule_id="PY003", severity="info"),
        ]
        reporter = ConsoleReporter(use_color=False)
        output = reporter.generate_report(issues)
        self.assertIn("PY001", output)
        self.assertIn("PY003", output)

    def test_quiet_mode(self):
        issues = [
            make_issue(severity="error"),
            make_issue(rule_id="PY003", severity="info"),
        ]
        reporter = ConsoleReporter(use_color=False, quiet=True)
        output = reporter.generate_report(issues)
        # Quiet mode should only show errors
        self.assertIn("PY001", output)
        self.assertNotIn("PY003", output)


class TestJSONReporter(unittest.TestCase):
    """Tests for the JSON reporter."""

    def test_valid_json(self):
        issues = [make_issue()]
        reporter = JSONReporter()
        output = reporter.generate_report(issues)
        # Should not raise
        data = json.loads(output)
        self.assertIn("tool", data)
        self.assertIn("summary", data)
        self.assertIn("issues", data)
        self.assertEqual(len(data["issues"]), 1)

    def test_empty_issues(self):
        reporter = JSONReporter()
        output = reporter.generate_report([])
        data = json.loads(output)
        self.assertEqual(data["summary"]["totalIssues"], 0)
        self.assertEqual(data["issues"], [])

    def test_summary_counts(self):
        issues = [
            make_issue(severity="error"),
            make_issue(severity="warning"),
            make_issue(severity="info"),
        ]
        reporter = JSONReporter()
        output = reporter.generate_report(issues)
        data = json.loads(output)
        self.assertEqual(data["summary"]["errors"], 1)
        self.assertEqual(data["summary"]["warnings"], 1)
        self.assertEqual(data["summary"]["info"], 1)


class TestSARIFReporter(unittest.TestCase):
    """Tests for the SARIF reporter."""

    def test_valid_sarif(self):
        issues = [make_issue()]
        reporter = SARIFReporter()
        output = reporter.generate_report(issues)
        data = json.loads(output)
        self.assertEqual(data["version"], "2.1.0")
        self.assertEqual(len(data["runs"]), 1)
        self.assertIn("tool", data["runs"][0])
        self.assertIn("results", data["runs"][0])
        self.assertEqual(len(data["runs"][0]["results"]), 1)

    def test_sarif_severity_mapping(self):
        issues = [
            make_issue(severity="error"),
            make_issue(rule_id="PY003", severity="warning"),
            make_issue(rule_id="PY005", severity="info"),
        ]
        reporter = SARIFReporter()
        output = reporter.generate_report(issues)
        data = json.loads(output)
        results = data["runs"][0]["results"]
        self.assertEqual(results[0]["level"], "error")
        self.assertEqual(results[1]["level"], "warning")
        self.assertEqual(results[2]["level"], "note")

    def test_sarif_empty(self):
        reporter = SARIFReporter()
        output = reporter.generate_report([])
        data = json.loads(output)
        self.assertEqual(len(data["runs"][0]["results"]), 0)


class TestHTMLReporter(unittest.TestCase):
    """Tests for the HTML reporter."""

    def test_valid_html(self):
        issues = [make_issue()]
        reporter = HTMLReporter()
        output = reporter.generate_report(issues)
        self.assertIn("<!DOCTYPE html>", output)
        self.assertIn("</html>", output)
        self.assertIn("AICodeGuard", output)
        self.assertIn("PY001", output)

    def test_html_no_issues(self):
        reporter = HTMLReporter()
        output = reporter.generate_report([])
        self.assertIn("No issues found", output)

    def test_html_escaping(self):
        issues = [make_issue(message='Test <script>alert("xss")</script>')]
        reporter = HTMLReporter()
        output = reporter.generate_report(issues)
        self.assertNotIn('<script>', output)
        self.assertIn("&lt;script&gt;", output)

    def test_html_contains_css(self):
        reporter = HTMLReporter()
        output = reporter.generate_report([])
        self.assertIn("<style>", output)
        self.assertIn("</style>", output)

    def test_html_contains_summary(self):
        issues = [
            make_issue(severity="error"),
            make_issue(severity="warning"),
        ]
        reporter = HTMLReporter()
        output = reporter.generate_report(issues)
        self.assertIn("Total Issues", output)
        self.assertIn("Errors", output)
        self.assertIn("Warnings", output)


if __name__ == "__main__":
    unittest.main()
