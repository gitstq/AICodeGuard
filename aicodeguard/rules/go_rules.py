"""
Go detection rules for AICodeGuard.

Detects common quality issues in AI-generated Go code.
"""

import re
from .base import Rule, Issue


class Go001_UnhandledError(Rule):
    """GO001: Detect unhandled error return values.

    In Go, errors must be explicitly handled. Ignoring returned errors
    is a common mistake in AI-generated code.
    """

    id = "GO001"
    name = "Unhandled Error Return"
    severity = "error"
    language = "go"
    description = "Detects function calls that return errors where the error is not handled."
    pattern = re.compile(r'^\s*(?:\w+\s*[:=]\s*)?\w+\.\w+\((?!.*err)')
    message_template = "Function call may return an unhandled error. Use 'if err != nil' to check."

    def check(self, content: str, filepath: str) -> list[Issue]:
        """Check for unhandled error return values using context-aware analysis."""
        issues = []
        lines = content.splitlines()

        # Common Go functions that return errors
        error_returning_funcs = re.compile(
            r'(?:os\.(?:Open|Create|Read|Write|Remove|MkdirAll|Stat|Chmod)|'
            r'net\.(?:Dial|Listen|ResolveIP)|'
            r'json\.(?:Marshal|Unmarshal|NewDecoder|NewEncoder)|'
            r'http\.(?:Get|Post|NewRequest|Do)|'
            r'database/sql\.\w+|'
            r'io\.(?:Copy|ReadAll|Write|Read)|'
            r'exec\.Command|'
            r'time\.Parse|'
            r'ioutil\.\w+|'
            r'os\.exec\.Command|'
            r'filepath\.(?:Glob|Walk|Abs|Rel)|'
            r'strconv\.(?:ParseInt|ParseFloat|ParseBool|Atoi)|'
            r'fmt\.(?:Fscanf|Sscanf)|'
            r'encoding/\w+\.\w+)'
        )

        for i, line in enumerate(lines, 1):
            if error_returning_funcs.search(line):
                # Check if the line handles the error
                stripped = line.strip()
                # If line starts with _ = or just calls without assignment
                if stripped.startswith("_ =") or (not "=" in stripped and not ":=" in stripped):
                    # Check if it's inside an if err != nil block
                    issue = Issue(
                        rule_id=self.id,
                        rule_name=self.name,
                        severity=self.severity,
                        language=self.language,
                        filepath=filepath,
                        line=i,
                        message=self.message_template,
                        snippet=stripped,
                    )
                    issues.append(issue)

        return issues


class Go002_HardcodedSecret(Rule):
    """GO002: Detect hardcoded API keys, tokens, and secrets.

    Hardcoded credentials in Go source code are a serious security risk.
    """

    id = "GO002"
    name = "Hardcoded Secret"
    severity = "error"
    language = "go"
    description = "Detects hardcoded API keys, tokens, and secrets in Go code."
    pattern = re.compile(
        r'(?:'
        r'(?:api[_-]?key|api[_-]?secret|access[_-]?token|auth[_-]?token|'
        r'private[_-]?key|secret[_-]?key|password|passwd|'
        r'bearer[_-]?token)\s*[:=]\s*["\'][^"\']{8,}["\']'
        r'|sk-[A-Za-z0-9]{20,}'
        r'|["\'][A-Za-z0-9+/]{40,}["\']'
        r')',
        re.IGNORECASE,
    )
    message_template = "Hardcoded secret detected. Use environment variables or a secrets manager."


class Go003_FmtPrintlnDebug(Rule):
    """GO003: Detect fmt.Println/Printf debugging statements.

    AI-generated Go code often leaves fmt.Println debugging statements
    that should be removed for production.
    """

    id = "GO003"
    name = "Fmt Print Debug"
    severity = "warning"
    language = "go"
    description = "Detects fmt.Println/Printf statements used for debugging."
    pattern = re.compile(r'\bfmt\.(?:Println|Printf|Fprintf|Sprintf)\s*\(')
    message_template = "Debug print statement found. Use a proper logging package (e.g., log/slog) for production."


class Go004_EmptyDefer(Rule):
    """GO004: Detect empty or no-op defer statements.

    Empty defer statements serve no purpose and clutter the code.
    """

    id = "GO004"
    name = "Empty Defer"
    severity = "info"
    language = "go"
    description = "Detects empty or no-op defer statements."
    pattern = re.compile(r'\bdefer\s+(?:func\(\)\s*\{\s*\}|nil)')
    message_template = "Empty defer statement detected. Remove or implement proper cleanup logic."


class Go005_TodoFixmeComment(Rule):
    """GO005: Detect TODO, FIXME, HACK, and XXX comments.

    AI models often leave placeholder comments indicating incomplete code.
    """

    id = "GO005"
    name = "TODO/FIXME Comment"
    severity = "info"
    language = "go"
    description = "Detects TODO, FIXME, HACK, and XXX comments in Go code."
    pattern = re.compile(r'//\s*(?:TODO|FIXME|HACK|XXX)\b', re.IGNORECASE)
    message_template = "Placeholder comment found: '{}'. Resolve or remove before production."


class Go006_LongFunction(Rule):
    """GO006: Detect overly long functions (>50 lines).

    Go encourages small, focused functions. Long functions are harder to
    understand and test.
    """

    id = "GO006"
    name = "Long Function"
    severity = "warning"
    language = "go"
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
                    snippet=f"func {name}() -> {count} lines",
                )
                issues.append(issue)

        return issues


class Go007_GlobalVariable(Rule):
    """GO007: Detect excessive use of global variables.

    Global variables make code harder to test and can lead to race conditions.
    """

    id = "GO007"
    name = "Global Variable Abuse"
    severity = "warning"
    language = "go"
    description = "Detects global variable declarations outside of functions."
    pattern = re.compile(r'^(?:var|const)\s+\w+')
    message_template = "Global variable detected. Consider encapsulating state within structs or passing as parameters."

    def check(self, content: str, filepath: str) -> list[Issue]:
        """Check for global variable declarations."""
        issues = []
        lines = content.splitlines()
        in_function = False
        brace_count = 0

        for i, line in enumerate(lines, 1):
            stripped = line.strip()

            # Track function boundaries
            if re.match(r'func\s+', stripped):
                in_function = True
                brace_count += stripped.count("{") - stripped.count("}")
                continue

            if in_function:
                brace_count += stripped.count("{") - stripped.count("}")
                if brace_count <= 0:
                    in_function = False
                    brace_count = 0
                continue

            # Check for global var/const declarations
            if re.match(r'^(?:var|const)\s+\w+', stripped):
                # Skip common acceptable globals like init(), main() package declarations
                if not stripped.startswith("const (") and not stripped.startswith("var ("):
                    issue = Issue(
                        rule_id=self.id,
                        rule_name=self.name,
                        severity=self.severity,
                        language=self.language,
                        filepath=filepath,
                        line=i,
                        message=self.message_template,
                        snippet=stripped,
                    )
                    issues.append(issue)

        return issues


class Go008_UnsafeCryptoRand(Rule):
    """GO008: Detect usage of math/rand instead of crypto/rand for security purposes.

    math/rand is not cryptographically secure and should not be used for
    tokens, passwords, or security-sensitive operations.
    """

    id = "GO008"
    name = "Insecure Random"
    severity = "error"
    language = "go"
    description = "Detects math/rand usage that should use crypto/rand for security-sensitive operations."
    pattern = re.compile(r'math/rand\b')
    message_template = (
        "math/rand detected. For security-sensitive operations (tokens, passwords), "
        "use crypto/rand instead."
    )


# List of all Go rules
GO_RULES = [
    Go001_UnhandledError(),
    Go002_HardcodedSecret(),
    Go003_FmtPrintlnDebug(),
    Go004_EmptyDefer(),
    Go005_TodoFixmeComment(),
    Go006_LongFunction(),
    Go007_GlobalVariable(),
    Go008_UnsafeCryptoRand(),
]
