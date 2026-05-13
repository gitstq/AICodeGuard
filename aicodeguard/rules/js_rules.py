"""
JavaScript detection rules for AICodeGuard.

Detects common quality issues in AI-generated JavaScript code.
"""

import re
from .base import Rule, Issue


class Js001_ConsoleLog(Rule):
    """JS001: Detect console.log debugging statements.

    AI-generated code often leaves console.log statements that should be
    removed or replaced with proper logging.
    """

    id = "JS001"
    name = "Console.log Debug"
    severity = "warning"
    language = "javascript"
    description = "Detects console.log statements that may be leftover debug code."
    pattern = re.compile(r'\bconsole\.(?:log|debug|info|warn|error|trace)\s*\(')
    message_template = "Console logging statement found. Remove or replace with proper logging for production."


class Js002_VarDeclaration(Rule):
    """JS002: Detect var declarations.

    Modern JavaScript should use let or const instead of var to avoid
    hoisting-related bugs.
    """

    id = "JS002"
    name = "Var Declaration"
    severity = "warning"
    language = "javascript"
    description = "Detects var declarations that should use let or const."
    pattern = re.compile(r'\bvar\s+\w+')
    message_template = "'var' declaration found. Use 'let' or 'const' for block-scoped variables."


class Js003_EqualityOperator(Rule):
    """JS003: Detect == and != operators (should use === and !==).

    Loose equality can lead to unexpected type coercion bugs.
    """

    id = "JS003"
    name = "Loose Equality"
    severity = "warning"
    language = "javascript"
    description = "Detects == and != operators that should use === and !==."
    pattern = re.compile(r'[^=!]==[^=]|[^!]!=[^=]')
    message_template = "Loose equality operator detected. Use '===' or '!==' for strict comparison."


class Js004_HardcodedSecret(Rule):
    """JS004: Detect hardcoded API keys, tokens, and secrets.

    Hardcoded credentials in source code are a serious security risk.
    """

    id = "JS004"
    name = "Hardcoded Secret"
    severity = "error"
    language = "javascript"
    description = "Detects hardcoded API keys, tokens, and secrets."
    pattern = re.compile(
        r'(?:'
        r'(?:api[_-]?key|api[_-]?secret|access[_-]?token|auth[_-]?token|'
        r'private[_-]?key|secret[_-]?key|password|passwd|'
        r'bearer[_-]?token)\s*[:=]\s*["\'][^"\']{8,}["\']'
        r'|sk-[A-Za-z0-9]{20,}'
        r'|ghp_[A-Za-z0-9]{36,}'
        r'|["\'][A-Za-z0-9+/]{40,}["\']'
        r')',
        re.IGNORECASE,
    )
    message_template = "Hardcoded secret detected. Use environment variables or a secrets manager."


class Js005_EvalUsage(Rule):
    """JS005: Detect eval() usage.

    eval() can execute arbitrary code and is a security risk.
    """

    id = "JS005"
    name = "Eval Usage"
    severity = "error"
    language = "javascript"
    description = "Detects eval() calls which can execute arbitrary code."
    pattern = re.compile(r'\beval\s*\(')
    message_template = "eval() call detected. This is a security risk. Use JSON.parse() or safer alternatives."


class Js006_InnerHTML(Rule):
    """JS006: Detect innerHTML assignment (XSS risk).

    Setting innerHTML with user-provided data can lead to XSS vulnerabilities.
    """

    id = "JS006"
    name = "InnerHTML Assignment"
    severity = "error"
    language = "javascript"
    description = "Detects innerHTML assignments that may lead to XSS vulnerabilities."
    pattern = re.compile(r'\.innerHTML\s*=')
    message_template = (
        "innerHTML assignment detected. This can lead to XSS vulnerabilities. "
        "Use textContent or DOMPurify instead."
    )


class Js007_UnhandledPromise(Rule):
    """JS007: Detect potentially unhandled Promise rejections.

    Promises without .catch() or try/catch in async functions can silently fail.
    """

    id = "JS007"
    name = "Unhandled Promise"
    severity = "warning"
    language = "javascript"
    description = "Detects Promise chains that may lack error handling."
    pattern = re.compile(r'\.(?:then|catch)\s*\(')
    message_template = "Promise chain detected. Ensure all rejection paths are handled with .catch()."


class Js008_TodoFixmeComment(Rule):
    """JS008: Detect TODO, FIXME, HACK, and XXX comments.

    AI models often leave placeholder comments indicating incomplete code.
    """

    id = "JS008"
    name = "TODO/FIXME Comment"
    severity = "info"
    language = "javascript"
    description = "Detects TODO, FIXME, HACK, and XXX comments."
    pattern = re.compile(r'//\s*(?:TODO|FIXME|HACK|XXX)\b', re.IGNORECASE)
    message_template = "Placeholder comment found: '{}'. Resolve or remove before production."


class Js009_LongFunction(Rule):
    """JS009: Detect overly long functions (>50 lines).

    Long functions are harder to understand, test, and maintain.
    """

    id = "JS009"
    name = "Long Function"
    severity = "warning"
    language = "javascript"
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
                    snippet=f"function {name}() -> {count} lines",
                )
                issues.append(issue)

        return issues


class Js010_DuplicateCodeBlock(Rule):
    """JS010: Detect duplicate code blocks.

    AI models sometimes repeat similar code blocks.
    """

    id = "JS010"
    name = "Duplicate Code Block"
    severity = "warning"
    language = "javascript"
    description = "Detects duplicate code blocks of 4 or more lines."
    pattern = None
    message_template = "Duplicate code block detected starting at line {} ({} lines). Consider refactoring."

    def check(self, content: str, filepath: str) -> list[Issue]:
        return []

    def check_advanced(self, content: str, filepath: str) -> list[Issue]:
        """Check for duplicate code blocks."""
        from ..utils import find_duplicate_blocks

        issues = []
        duplicates = find_duplicate_blocks(content, min_lines=4)

        for line_num, block_len in duplicates:
            issue = Issue(
                rule_id=self.id,
                rule_name=self.name,
                severity=self.severity,
                language=self.language,
                filepath=filepath,
                line=line_num,
                message=self.message_template.format(line_num, block_len),
                snippet=f"Duplicate block of {block_len} lines",
            )
            issues.append(issue)

        return issues


class Js011_HardcodedUrl(Rule):
    """JS011: Detect hardcoded localhost or internal URLs.

    AI-generated code often contains hardcoded URLs for localhost or
    internal services that won't work in production.
    """

    id = "JS011"
    name = "Hardcoded URL"
    severity = "warning"
    language = "javascript"
    description = "Detects hardcoded localhost or internal service URLs."
    pattern = re.compile(r'["\'](?:https?://localhost|https?://127\.0\.0\.1|https?://192\.168\.|https?://10\.)\S+["\']')
    message_template = "Hardcoded URL detected. Use environment variables or configuration for service endpoints."


class Js012_DebuggerStatement(Rule):
    """JS012: Detect debugger statements.

    Debugger statements should never appear in production code.
    """

    id = "JS012"
    name = "Debugger Statement"
    severity = "error"
    language = "javascript"
    description = "Detects debugger statements that should be removed before production."
    pattern = re.compile(r'^\s*debugger\s*;?\s*$', re.MULTILINE)
    message_template = "Debugger statement detected. Remove before deploying to production."


# List of all JavaScript rules
JAVASCRIPT_RULES = [
    Js001_ConsoleLog(),
    Js002_VarDeclaration(),
    Js003_EqualityOperator(),
    Js004_HardcodedSecret(),
    Js005_EvalUsage(),
    Js006_InnerHTML(),
    Js007_UnhandledPromise(),
    Js008_TodoFixmeComment(),
    Js009_LongFunction(),
    Js010_DuplicateCodeBlock(),
    Js011_HardcodedUrl(),
    Js012_DebuggerStatement(),
]
