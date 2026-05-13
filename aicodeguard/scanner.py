"""
File scanner for AICodeGuard.

Recursively scans directories for source files and applies detection rules.
"""

import os
from typing import Optional

from .rules import get_rules
from .rules.base import Issue
from .utils import (
    get_language_from_file,
    should_exclude_dir,
    matches_glob,
)


class Scanner:
    """Scans source files and applies detection rules.

    Attributes:
        language: Target language filter (None for all languages).
        severity: Minimum severity level filter.
        exclude_patterns: Glob patterns for files/directories to exclude.
        include_patterns: Glob patterns for files to include.
    """

    def __init__(
        self,
        language: Optional[str] = None,
        severity: Optional[str] = None,
        exclude_patterns: Optional[list[str]] = None,
        include_patterns: Optional[list[str]] = None,
    ):
        """Initialize the scanner.

        Args:
            language: Language to scan (None for all).
            severity: Minimum severity level.
            exclude_patterns: Glob patterns to exclude.
            include_patterns: Glob patterns to include.
        """
        self.language = language
        self.severity = severity
        self.exclude_patterns = exclude_patterns or []
        self.include_patterns = include_patterns or []
        self.rules = get_rules(language=language, severity=severity)
        self._scanned_files = 0
        self._skipped_files = 0

    def scan_path(self, path: str) -> list[Issue]:
        """Scan a file or directory path for issues.

        Args:
            path: File or directory path to scan.

        Returns:
            List of Issue objects found.
        """
        if os.path.isfile(path):
            return self._scan_file(path)
        elif os.path.isdir(path):
            return self._scan_directory(path)
        else:
            return []

    def _scan_directory(self, dirpath: str) -> list[Issue]:
        """Recursively scan a directory for issues.

        Args:
            dirpath: Directory path to scan.

        Returns:
            List of all issues found.
        """
        all_issues = []

        for root, dirs, files in os.walk(dirpath):
            # Filter out excluded directories (modify in-place)
            dirs[:] = [
                d for d in dirs
                if not should_exclude_dir(d) and not self._is_excluded(os.path.join(root, d))
            ]

            for filename in sorted(files):
                filepath = os.path.join(root, filename)

                # Skip excluded files
                if self._is_excluded(filepath):
                    continue

                # Skip if include patterns are specified and file doesn't match
                if self.include_patterns and not matches_glob(filepath, self.include_patterns):
                    continue

                # Check if file has a recognized extension
                language = get_language_from_file(filepath)
                if language is None:
                    continue

                # Skip if language filter is set and doesn't match
                if self.language and language != self.language:
                    continue

                issues = self._scan_file(filepath)
                all_issues.extend(issues)

        return all_issues

    def _scan_file(self, filepath: str) -> list[Issue]:
        """Scan a single file for issues.

        Args:
            filepath: Path to the file to scan.

        Returns:
            List of issues found in the file.
        """
        self._scanned_files += 1

        language = get_language_from_file(filepath)
        if language is None:
            self._skipped_files += 1
            return []

        # Skip if language filter is set and doesn't match
        if self.language and language != self.language:
            self._skipped_files += 1
            return []

        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except (IOError, OSError):
            self._skipped_files += 1
            return []

        # Get rules for this language
        lang_rules = [r for r in self.rules if r.language == language]

        issues = []
        for rule in lang_rules:
            rule_issues = rule.check_all(content, filepath)
            issues.extend(rule_issues)

        return issues

    def _is_excluded(self, filepath: str) -> bool:
        """Check if a filepath matches any exclude pattern.

        Args:
            filepath: Path to check.

        Returns:
            True if the file should be excluded.
        """
        if not self.exclude_patterns:
            return False
        return matches_glob(filepath, self.exclude_patterns)

    @property
    def scanned_files(self) -> int:
        """Number of files scanned."""
        return self._scanned_files

    @property
    def skipped_files(self) -> int:
        """Number of files skipped."""
        return self._skipped_files
