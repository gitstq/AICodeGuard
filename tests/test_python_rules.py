"""
Tests for Python detection rules.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aicodeguard.rules.python_rules import (
    Py001_HallucinatedImport,
    Py002_HardcodedApiKey,
    Py003_TodoFixmeComment,
    Py004_BareExcept,
    Py005_PrintDebug,
    Py006_UnusedImport,
    Py007_UnsafeEvalExec,
    Py008_HardcodedFilePath,
    Py009_LongFunction,
    Py010_DuplicateCodeBlock,
    Py011_UnsafePickleYaml,
    Py012_DeadCode,
)


class TestPy001_HallucinatedImport(unittest.TestCase):
    """Tests for PY001 - Hallucinated Import detection."""

    def setUp(self):
        self.rule = Py001_HallucinatedImport()

    def test_detects_requests_import(self):
        content = "import requests\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].rule_id, "PY001")

    def test_detects_numpy_import(self):
        content = "import numpy as np\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_ignores_stdlib_import(self):
        content = "import os\nimport sys\nimport json\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 0)

    def test_detects_from_import(self):
        content = "from flask import Flask\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)


class TestPy002_HardcodedApiKey(unittest.TestCase):
    """Tests for PY002 - Hardcoded API Key detection."""

    def setUp(self):
        self.rule = Py002_HardcodedApiKey()

    def test_detects_api_key_assignment(self):
        content = 'api_key = "sk-1234567890abcdefghijklmnop"\n'
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_detects_password_assignment(self):
        content = 'password = "mysecretpassword123"\n'
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_ignores_short_strings(self):
        content = 'name = "hello"\n'
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 0)


class TestPy003_TodoFixmeComment(unittest.TestCase):
    """Tests for PY003 - TODO/FIXME comment detection."""

    def setUp(self):
        self.rule = Py003_TodoFixmeComment()

    def test_detects_todo(self):
        content = "# TODO: implement this\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_detects_fixme(self):
        content = "# FIXME: broken code\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_detects_hack(self):
        content = "# HACK: workaround for bug\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_ignores_regular_comments(self):
        content = "# This is a normal comment\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 0)


class TestPy004_BareExcept(unittest.TestCase):
    """Tests for PY004 - Bare except detection."""

    def setUp(self):
        self.rule = Py004_BareExcept()

    def test_detects_bare_except(self):
        content = "except:\n    pass\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_ignores_except_exception(self):
        content = "except Exception:\n    pass\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 0)


class TestPy005_PrintDebug(unittest.TestCase):
    """Tests for PY005 - Print debug statement detection."""

    def setUp(self):
        self.rule = Py005_PrintDebug()

    def test_detects_print(self):
        content = 'print("debug")\n'
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_detects_indented_print(self):
        content = '    print("debug")\n'
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)


class TestPy007_UnsafeEvalExec(unittest.TestCase):
    """Tests for PY007 - Unsafe eval/exec detection."""

    def setUp(self):
        self.rule = Py007_UnsafeEvalExec()

    def test_detects_eval(self):
        content = 'eval("1+1")\n'
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_detects_exec(self):
        content = 'exec(code)\n'
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)


class TestPy011_UnsafePickleYaml(unittest.TestCase):
    """Tests for PY011 - Unsafe pickle/yaml.load detection."""

    def setUp(self):
        self.rule = Py011_UnsafePickleYaml()

    def test_detects_pickle_load(self):
        content = "data = pickle.load(f)\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_detects_yaml_load(self):
        content = "data = yaml.load(stream)\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_ignores_yaml_safe_load(self):
        content = "data = yaml.safe_load(stream)\n"
        issues = self.rule.check(content, "test.py")
        self.assertEqual(len(issues), 0)


class TestPy009_LongFunction(unittest.TestCase):
    """Tests for PY009 - Long function detection."""

    def setUp(self):
        self.rule = Py009_LongFunction()

    def test_detects_long_function(self):
        lines = ["def long_function():"]
        for i in range(55):
            lines.append(f"    x = {i}")
        content = "\n".join(lines)
        issues = self.rule.check_advanced(content, "test.py")
        self.assertEqual(len(issues), 1)

    def test_ignores_short_function(self):
        content = "def short_function():\n    return 1\n"
        issues = self.rule.check_advanced(content, "test.py")
        self.assertEqual(len(issues), 0)


class TestPy010_DuplicateCodeBlock(unittest.TestCase):
    """Tests for PY010 - Duplicate code block detection."""

    def setUp(self):
        self.rule = Py010_DuplicateCodeBlock()

    def test_detects_duplicate_blocks(self):
        block = "    x = 1\n    y = 2\n    z = 3\n    w = 4\n"
        content = block + "\n" + block
        issues = self.rule.check_advanced(content, "test.py")
        self.assertGreater(len(issues), 0)


class TestRuleCount(unittest.TestCase):
    """Verify that we have the expected number of Python rules."""

    def test_python_rule_count(self):
        from aicodeguard.rules.python_rules import PYTHON_RULES
        self.assertGreaterEqual(len(PYTHON_RULES), 12)


if __name__ == "__main__":
    unittest.main()
