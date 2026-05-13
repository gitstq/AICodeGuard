"""
Tests for the file scanner module.
"""

import os
import sys
import tempfile
import unittest

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aicodeguard.scanner import Scanner
from aicodeguard.utils import get_language_from_file, should_exclude_dir


class TestLanguageDetection(unittest.TestCase):
    """Tests for language detection from file extensions."""

    def test_python_extension(self):
        self.assertEqual(get_language_from_file("test.py"), "python")

    def test_javascript_extension(self):
        self.assertEqual(get_language_from_file("app.js"), "javascript")
        self.assertEqual(get_language_from_file("app.jsx"), "javascript")
        self.assertEqual(get_language_from_file("app.mjs"), "javascript")

    def test_typescript_extension(self):
        self.assertEqual(get_language_from_file("app.ts"), "typescript")
        self.assertEqual(get_language_from_file("app.tsx"), "typescript")

    def test_go_extension(self):
        self.assertEqual(get_language_from_file("main.go"), "go")

    def test_rust_extension(self):
        self.assertEqual(get_language_from_file("main.rs"), "rust")

    def test_unknown_extension(self):
        self.assertIsNone(get_language_from_file("readme.md"))
        self.assertIsNone(get_language_from_file("data.txt"))


class TestExcludeDirs(unittest.TestCase):
    """Tests for directory exclusion logic."""

    def test_exclude_node_modules(self):
        self.assertTrue(should_exclude_dir("node_modules"))

    def test_exclude_git(self):
        self.assertTrue(should_exclude_dir(".git"))

    def test_exclude_pycache(self):
        self.assertTrue(should_exclude_dir("__pycache__"))

    def test_exclude_vendor(self):
        self.assertTrue(should_exclude_dir("vendor"))

    def test_not_exclude_src(self):
        self.assertFalse(should_exclude_dir("src"))

    def test_not_exclude_lib(self):
        self.assertFalse(should_exclude_dir("lib"))


class TestScanner(unittest.TestCase):
    """Tests for the Scanner class."""

    def _create_temp_file(self, content: str, suffix: str) -> str:
        """Create a temporary file with given content.

        Args:
            content: File content.
            suffix: File extension.

        Returns:
            Path to the temporary file.
        """
        fd, path = tempfile.mkstemp(suffix=suffix)
        with os.fdopen(fd, "w") as f:
            f.write(content)
        return path

    def test_scan_python_file(self):
        """Test scanning a Python file with known issues."""
        content = (
            'import requests\n'
            'print("hello")\n'
            'api_key = "sk-1234567890abcdef"\n'
            'try:\n'
            '    pass\n'
            'except:\n'
            '    pass\n'
        )
        path = self._create_temp_file(content, ".py")
        try:
            scanner = Scanner(language="python")
            issues = scanner.scan_path(path)
            self.assertGreater(len(issues), 0)
            rule_ids = [i.rule_id for i in issues]
            self.assertIn("PY001", rule_ids)  # hallucinated import
            self.assertIn("PY002", rule_ids)  # hardcoded key
            self.assertIn("PY004", rule_ids)  # bare except
        finally:
            os.unlink(path)

    def test_scan_javascript_file(self):
        """Test scanning a JavaScript file with known issues."""
        content = (
            'var x = 1;\n'
            'console.log("debug");\n'
            'if (x == 1) {}\n'
            'eval("code");\n'
        )
        path = self._create_temp_file(content, ".js")
        try:
            scanner = Scanner(language="javascript")
            issues = scanner.scan_path(path)
            self.assertGreater(len(issues), 0)
            rule_ids = [i.rule_id for i in issues]
            self.assertIn("JS001", rule_ids)  # console.log
            self.assertIn("JS002", rule_ids)  # var
            self.assertIn("JS005", rule_ids)  # eval
        finally:
            os.unlink(path)

    def test_scan_directory(self):
        """Test scanning a directory with multiple files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create Python file
            py_path = os.path.join(tmpdir, "test.py")
            with open(py_path, "w") as f:
                f.write('print("hello")\n')

            # Create JS file
            js_path = os.path.join(tmpdir, "test.js")
            with open(js_path, "w") as f:
                f.write('console.log("test");\n')

            scanner = Scanner()
            issues = scanner.scan_path(tmpdir)
            self.assertGreater(len(issues), 0)

    def test_scan_nonexistent_path(self):
        """Test scanning a path that doesn't exist."""
        scanner = Scanner()
        issues = scanner.scan_path("/nonexistent/path")
        self.assertEqual(len(issues), 0)

    def test_scan_with_language_filter(self):
        """Test that language filter works correctly."""
        content = 'print("hello")\n'
        path = self._create_temp_file(content, ".py")
        try:
            scanner = Scanner(language="javascript")
            issues = scanner.scan_path(path)
            self.assertEqual(len(issues), 0)
        finally:
            os.unlink(path)

    def test_scan_with_severity_filter(self):
        """Test that severity filter works correctly."""
        content = (
            'import requests\n'
            '# TODO: fix this\n'
        )
        path = self._create_temp_file(content, ".py")
        try:
            scanner = Scanner(language="python", severity="error")
            issues = scanner.scan_path(path)
            for issue in issues:
                self.assertEqual(issue.severity, "error")
        finally:
            os.unlink(path)

    def test_scan_empty_file(self):
        """Test scanning an empty file."""
        path = self._create_temp_file("", ".py")
        try:
            scanner = Scanner(language="python")
            issues = scanner.scan_path(path)
            self.assertEqual(len(issues), 0)
        finally:
            os.unlink(path)

    def test_scanned_files_count(self):
        """Test that scanned files count is tracked."""
        content = 'print("hello")\n'
        path = self._create_temp_file(content, ".py")
        try:
            scanner = Scanner(language="python")
            scanner.scan_path(path)
            self.assertEqual(scanner.scanned_files, 1)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
