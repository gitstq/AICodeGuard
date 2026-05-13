"""
Rule base class for AICodeGuard detection rules.
"""

import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Issue:
    """Represents a single issue found by a detection rule.

    Attributes:
        rule_id: Unique identifier of the rule that found this issue.
        rule_name: Human-readable name of the rule.
        severity: Severity level - 'error', 'warning', or 'info'.
        language: Programming language of the source file.
        filepath: Path to the file where the issue was found.
        line: Line number where the issue was found (1-indexed).
        column: Column number (1-indexed, optional).
        message: Human-readable description of the issue.
        snippet: The relevant line of code (optional).
    """
    rule_id: str
    rule_name: str
    severity: str
    language: str
    filepath: str
    line: int
    column: int = 0
    message: str = ""
    snippet: str = ""

    def to_dict(self) -> dict:
        """Convert issue to a dictionary for serialization.

        Returns:
            Dictionary representation of the issue.
        """
        return {
            "ruleId": self.rule_id,
            "ruleName": self.rule_name,
            "severity": self.severity,
            "language": self.language,
            "filepath": self.filepath,
            "line": self.line,
            "column": self.column,
            "message": self.message,
            "snippet": self.snippet,
        }


class Rule:
    """Base class for all AICodeGuard detection rules.

    Each rule defines a pattern for detecting a specific code quality issue
    commonly found in AI-generated code. Rules use regex-based pattern matching
    combined with contextual analysis.

    Attributes:
        id: Unique rule identifier (e.g., 'PY001').
        name: Human-readable rule name.
        severity: Severity level - 'error', 'warning', or 'info'.
        language: Target programming language.
        description: Explanation of what the rule detects.
        pattern: Compiled regex pattern for initial matching.
        message_template: Template string for issue messages.
    """

    id: str = ""
    name: str = ""
    severity: str = "warning"
    language: str = ""
    description: str = ""
    pattern: Optional[re.Pattern] = field(default=None, repr=False)
    message_template: str = ""

    def check(self, content: str, filepath: str) -> list[Issue]:
        """Check source content for issues matching this rule.

        Args:
            content: Full source file content as string.
            filepath: Path to the source file being checked.

        Returns:
            List of Issue objects found in the content.
        """
        if self.pattern is None:
            return []

        issues = []
        lines = content.splitlines()

        for i, line in enumerate(lines, 1):
            match = self.pattern.search(line)
            if match:
                message = self.message_template
                # Allow pattern groups to be referenced in message
                try:
                    message = self.message_template.format(*match.groups())
                except (IndexError, KeyError):
                    pass

                issue = Issue(
                    rule_id=self.id,
                    rule_name=self.name,
                    severity=self.severity,
                    language=self.language,
                    filepath=filepath,
                    line=i,
                    column=match.start() + 1,
                    message=message,
                    snippet=line.strip(),
                )
                issues.append(issue)

        return issues

    def check_advanced(self, content: str, filepath: str) -> list[Issue]:
        """Advanced check that goes beyond simple line-by-line regex matching.

        Override this method in subclasses to implement multi-line or
        contextual analysis (e.g., function length, duplicate blocks).

        Args:
            content: Full source file content as string.
            filepath: Path to the source file being checked.

        Returns:
            List of Issue objects found in the content.
        """
        return []

    def check_all(self, content: str, filepath: str) -> list[Issue]:
        """Run both basic and advanced checks.

        Args:
            content: Full source file content as string.
            filepath: Path to the source file being checked.

        Returns:
            Combined list of issues from both check methods.
        """
        issues = self.check(content, filepath)
        issues.extend(self.check_advanced(content, filepath))
        return issues

    def __repr__(self) -> str:
        return f"<Rule {self.id}: {self.name} ({self.severity})>"
