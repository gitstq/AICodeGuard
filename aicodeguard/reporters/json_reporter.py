"""
JSON reporter for AICodeGuard.

Outputs structured JSON report of detected issues.
"""

import json
from ..rules.base import Issue


class JSONReporter:
    """Reports issues in JSON format."""

    def generate_report(self, issues: list[Issue], scanner=None) -> str:
        """Generate a JSON report.

        Args:
            issues: List of issues to report.
            scanner: Scanner instance (for metadata).

        Returns:
            JSON-formatted string.
        """
        # Sort issues by severity, file, and line
        severity_order = {"error": 0, "warning": 1, "info": 2}
        sorted_issues = sorted(
            issues,
            key=lambda i: (severity_order.get(i.severity, 99), i.filepath, i.line),
        )

        # Build report structure
        report = {
            "tool": {
                "name": "AICodeGuard",
                "version": "1.0.0",
                "description": "AI-Generated Code Quality Detection Engine",
            },
            "summary": {
                "totalIssues": len(sorted_issues),
                "errors": sum(1 for i in sorted_issues if i.severity == "error"),
                "warnings": sum(1 for i in sorted_issues if i.severity == "warning"),
                "info": sum(1 for i in sorted_issues if i.severity == "info"),
                "filesScanned": scanner.scanned_files if scanner else 0,
                "filesSkipped": scanner.skipped_files if scanner else 0,
            },
            "issues": [issue.to_dict() for issue in sorted_issues],
        }

        return json.dumps(report, indent=2, ensure_ascii=False)
