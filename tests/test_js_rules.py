"""
Tests for JavaScript detection rules.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aicodeguard.rules.js_rules import (
    Js001_ConsoleLog,
    Js002_VarDeclaration,
    Js003_EqualityOperator,
    Js004_HardcodedSecret,
    Js005_EvalUsage,
    Js006_InnerHTML,
    Js008_TodoFixmeComment,
)


class TestJs001_ConsoleLog(unittest.TestCase):
    """Tests for JS001 - Console.log detection."""

    def setUp(self):
        self.rule = Js001_ConsoleLog()

    def test_detects_console_log(self):
        content = 'console.log("debug");\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 1)

    def test_detects_console_error(self):
        content = 'console.error("error");\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 1)

    def test_detects_console_debug(self):
        content = 'console.debug("debug");\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 1)


class TestJs002_VarDeclaration(unittest.TestCase):
    """Tests for JS002 - Var declaration detection."""

    def setUp(self):
        self.rule = Js002_VarDeclaration()

    def test_detects_var(self):
        content = 'var x = 1;\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 1)

    def test_ignores_let(self):
        content = 'let x = 1;\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 0)

    def test_ignores_const(self):
        content = 'const x = 1;\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 0)


class TestJs003_EqualityOperator(unittest.TestCase):
    """Tests for JS003 - Loose equality detection."""

    def setUp(self):
        self.rule = Js003_EqualityOperator()

    def test_detects_double_equals(self):
        content = 'if (x == 1) {}\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 1)

    def test_detects_not_equals(self):
        content = 'if (x != 1) {}\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 1)

    def test_ignores_triple_equals(self):
        content = 'if (x === 1) {}\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 0)


class TestJs005_EvalUsage(unittest.TestCase):
    """Tests for JS005 - Eval usage detection."""

    def setUp(self):
        self.rule = Js005_EvalUsage()

    def test_detects_eval(self):
        content = 'eval("code");\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 1)


class TestJs006_InnerHTML(unittest.TestCase):
    """Tests for JS006 - innerHTML detection."""

    def setUp(self):
        self.rule = Js006_InnerHTML()

    def test_detects_innerHTML(self):
        content = 'document.getElementById("app").innerHTML = data;\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 1)


class TestJs008_TodoFixmeComment(unittest.TestCase):
    """Tests for JS008 - TODO/FIXME comment detection."""

    def setUp(self):
        self.rule = Js008_TodoFixmeComment()

    def test_detects_todo(self):
        content = '// TODO: implement\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 1)

    def test_detects_fixme(self):
        content = '// FIXME: broken\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 1)

    def test_ignores_regular_comment(self):
        content = '// This is a comment\n'
        issues = self.rule.check(content, "test.js")
        self.assertEqual(len(issues), 0)


class TestJsRuleCount(unittest.TestCase):
    """Verify that we have the expected number of JavaScript rules."""

    def test_js_rule_count(self):
        from aicodeguard.rules.js_rules import JAVASCRIPT_RULES
        self.assertGreaterEqual(len(JAVASCRIPT_RULES), 10)


if __name__ == "__main__":
    unittest.main()
