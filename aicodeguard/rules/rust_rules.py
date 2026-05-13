"""
Rust detection rules for AICodeGuard.

Detects common quality issues in AI-generated Rust code.
"""

import re
from .base import Rule, Issue


class Rs001_UnwrapAbuse(Rule):
    """RS001: Detect excessive use of .unwrap().

    .unwrap() will panic on None/Err values. AI-generated Rust code
    frequently overuses unwrap() instead of proper error handling.
    """

    id = "RS001"
    name = "Unwrap Abuse"
    severity = "error"
    language = "rust"
    description = "Detects .unwrap() calls that should use proper error handling."
    pattern = re.compile(r'\.unwrap\(\)')
    message_template = ".unwrap() call detected. Use '?' operator or match/if-let for proper error handling."


class Rs002_ExpectWithoutContext(Rule):
    """RS002: Detect .expect() with empty or unhelpful messages.

    .expect() should provide a meaningful error message for debugging.
    """

    id = "RS002"
    name = "Expect Without Context"
    severity = "warning"
    language = "rust"
    description = "Detects .expect() calls with empty or generic error messages."
    pattern = re.compile(r'\.expect\(\s*["\'][^"\']{0,5}["\']\s*\)')
    message_template = ".expect() with minimal context detected. Provide a descriptive error message."


class Rs003_UnsafeBlock(Rule):
    """RS003: Detect unsafe blocks.

    Unsafe blocks bypass Rust's safety guarantees and should be minimized
    and well-documented.
    """

    id = "RS003"
    name = "Unsafe Block"
    severity = "error"
    language = "rust"
    description = "Detects unsafe blocks that bypass Rust's safety guarantees."
    pattern = re.compile(r'\bunsafe\b')
    message_template = "Unsafe block detected. Ensure this is absolutely necessary and add a SAFETY comment."


class Rs004_CloneOveruse(Rule):
    """RS004: Detect excessive use of .clone().

    Overusing clone() can indicate poor ownership design in Rust.
    """

    id = "RS004"
    name = "Clone Overuse"
    severity = "warning"
    language = "rust"
    description = "Detects excessive .clone() calls that may indicate poor ownership design."
    pattern = re.compile(r'\.clone\(\)')
    message_template = ".clone() call detected. Consider using references or borrowing instead."


class Rs005_PrintlnDebug(Rule):
    """RS005: Detect println! debugging macro usage.

    println! statements should not be used in production code.
    """

    id = "RS005"
    name = "Println Debug"
    severity = "warning"
    language = "rust"
    description = "Detects println! and dbg! macros used for debugging."
    pattern = re.compile(r'\b(?:println!|dbg!|eprintln!)\s*\(')
    message_template = "Debug print macro found. Use the log crate or tracing for production code."


class Rs006_TodoFixmeComment(Rule):
    """RS006: Detect TODO, FIXME, HACK, and XXX comments.

    AI models often leave placeholder comments indicating incomplete code.
    """

    id = "RS006"
    name = "TODO/FIXME Comment"
    severity = "info"
    language = "rust"
    description = "Detects TODO, FIXME, HACK, and XXX comments in Rust code."
    pattern = re.compile(r'//\s*(?:TODO|FIXME|HACK|XXX)\b', re.IGNORECASE)
    message_template = "Placeholder comment found: '{}'. Resolve or remove before production."


class Rs007_LongFunction(Rule):
    """RS007: Detect overly long functions (>50 lines).

    Rust encourages small, focused functions. Long functions are harder to
    understand and test.
    """

    id = "RS007"
    name = "Long Function"
    severity = "warning"
    language = "rust"
    description = "Detects functions longer than 50 lines."
    pattern = None
    message_template = "Function '{}' is {} lines long (max recommended: 50). Consider breaking it up."

    def check(self, content: str, filepath: str) -> list[Issue]:
        return []

    def check_advanced(self, content: str, filepath: str) -> list[Issue]:
        """Check for functions exceeding the maximum recommended length."""
        from ..utils import compute_function_lengths

        issues = []
        functions = compute_function_lengths(content, self.language)
        max_lines = 50

        for name, start, end, count in functions:
            if count > max_lines:
                issue = Issue(
                    rule_id=self.id,
                    rule_name=self.name,
                    severity=self.severity,
                    language=self.language,
                    filepath=filepath,
                    line=start,
                    message=self.message_template.format(name, count),
                    snippet=f"fn {name}() -> {count} lines",
                )
                issues.append(issue)

        return issues


class Rs008_UnusedMut(Rule):
    """RS008: Detect unnecessary 'mut' bindings.

    AI-generated Rust code sometimes marks variables as mut when they
    are never mutated.
    """

    id = "RS008"
    name = "Unused Mut"
    severity = "info"
    language = "rust"
    description = "Detects 'mut' bindings that may not need to be mutable."
    pattern = re.compile(r'\blet\s+mut\s+(\w+)')
    message_template = "Mutable binding '{}' detected. Verify that mutation is actually needed."

    def check(self, content: str, filepath: str) -> list[Issue]:
        """Check for potentially unnecessary mut bindings."""
        issues = []
        lines = content.splitlines()
        mut_pattern = re.compile(r'\blet\s+mut\s+(\w+)')

        for i, line in enumerate(lines, 1):
            match = mut_pattern.search(line)
            if not match:
                continue

            var_name = match.group(1)
            # Check if the variable is reassigned or mutated later
            reassign_pattern = re.compile(r'\b' + re.escape(var_name) + r'\s*=')
            ref_mut_pattern = re.compile(r'&mut\s+' + re.escape(var_name) + r'\b')

            has_mutation = False
            for j in range(i, len(lines)):
                if reassign_pattern.search(lines[j]) or ref_mut_pattern.search(lines[j]):
                    has_mutation = True
                    break

            if not has_mutation:
                issue = Issue(
                    rule_id=self.id,
                    rule_name=self.name,
                    severity=self.severity,
                    language=self.language,
                    filepath=filepath,
                    line=i,
                    message=self.message_template.format(var_name),
                    snippet=line.strip(),
                )
                issues.append(issue)

        return issues


# List of all Rust rules
RUST_RULES = [
    Rs001_UnwrapAbuse(),
    Rs002_ExpectWithoutContext(),
    Rs003_UnsafeBlock(),
    Rs004_CloneOveruse(),
    Rs005_PrintlnDebug(),
    Rs006_TodoFixmeComment(),
    Rs007_LongFunction(),
    Rs008_UnusedMut(),
]
