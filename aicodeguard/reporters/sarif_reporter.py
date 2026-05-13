"""
SARIF reporter for AICodeGuard.

Outputs SARIF (Static Analysis Results Interchange Format) compatible
with GitHub Code Scanning.
"""

import json
import os
from ..rules.base import Issue


class SARIFReporter:
    """Reports issues in SARIF format for GitHub Code Scanning integration."""

    SARIF_VERSION = "2.1.0"
    SARIF_SCHEMA = "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json"

    def generate_report(self, issues: list[Issue], scanner=None) -> str:
        """Generate a SARIF report.

        Args:
            issues: List of issues to report.
            scanner: Scanner instance (for metadata).

        Returns:
            SARIF-formatted JSON string.
        """
        # Group issues by file
        issues_by_file = {}
        for issue in issues:
            filepath = os.path.abspath(issue.filepath)
            issues_by_file.setdefault(filepath, []).append(issue)

        # Build rules list (deduplicated)
        rules_map = {}
        for issue in issues:
            if issue.rule_id not in rules_map:
                rules_map[issue.rule_id] = {
                    "id": issue.rule_id,
                    "name": issue.rule_name,
                    "shortDescription": {
                        "text": issue.rule_name,
                    },
                    "fullDescription": {
                        "text": issue.message,
                    },
                    "defaultConfiguration": {
                        "level": self._severity_to_level(issue.severity),
                    },
                    "properties": {
                        "language": issue.language,
                    },
                }

        # Build results
        results = []
        for issue in issues:
            result = {
                "ruleId": issue.rule_id,
                "level": self._severity_to_level(issue.severity),
                "message": {
                    "text": issue.message,
                },
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {
                                "uri": os.path.abspath(issue.filepath),
                            },
                            "region": {
                                "startLine": issue.line,
                                "startColumn": max(issue.column, 1),
                            },
                        },
                    }
                ],
            }
            results.append(result)

        # Build SARIF structure
        sarif = {
            "$schema": self.SARIF_SCHEMA,
            "version": self.SARIF_VERSION,
            "runs": [
                {
                    "tool": {
                        "driver": {
                            "name": "AICodeGuard",
                            "version": "1.0.0",
                            "informationUri": "https://github.com/aicodeguard/aicodeguard",
                            "rules": list(rules_map.values()),
                        },
                    },
                    "results": results,
                    "invocations": [
                        {
                            "executionSuccessful": True,
                        }
                    ],
                }
            ],
        }

        return json.dumps(sarif, indent=2, ensure_ascii=False)

    def _severity_to_level(self, severity: str) -> str:
        """Convert AICodeGuard severity to SARIF level.

        Args:
            severity: AICodeGuard severity string.

        Returns:
            SARIF level string.
        """
        return {
            "error": "error",
            "warning": "warning",
            "info": "note",
        }.get(severity, "none")
