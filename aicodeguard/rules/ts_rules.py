"""
TypeScript detection rules for AICodeGuard.

Detects common quality issues in AI-generated TypeScript code.
"""

import re
from .base import Rule, Issue


class Ts001_AnyTypeAbuse(Rule):
    """TS001: Detect excessive use of 'any' type.

    Using 'any' defeats the purpose of TypeScript's type system.
    """

    id = "TS001"
    name = "Any Type Abuse"
    severity = "warning"
    language = "typescript"
    description = "Detects excessive use of 'any' type which defeats TypeScript's type safety."
    pattern = re.compile(r':\s*any\b|<any>|as\s+any\b')
    message_template = "'any' type detected. Use a specific type or 'unknown' for truly unknown types."


class Ts002_MissingTypeAnnotation(Rule):
    """TS002: Detect function parameters without type annotations.

    AI-generated TypeScript code sometimes omits type annotations on function parameters.
    """

    id = "TS002"
    name = "Missing Type Annotation"
    severity = "warning"
    language = "typescript"
    description = "Detects function parameters that lack type annotations."
    pattern = re.compile(
        r'(?:function\s+\w+|=>)\s*\((?:[^)]*?\b(\w+)\s*(?::\s*\w+)?\s*,?\s*)*\)'
    )
    message_template = "Function parameter may be missing type annotation. Add explicit types for type safety."

    def check(self, content: str, filepath: str) -> list[Issue]:
        """Check for function parameters without type annotations."""
        issues = []
        lines = content.splitlines()
        # Match function declarations and arrow functions with untyped params
        func_pattern = re.compile(
            r'(?:function\s+\w+|(?:const|let|var)\s+\w+\s*=\s*(?:async\s+)?)'
            r'\s*\(([^)]*)\)'
        )

        for i, line in enumerate(lines, 1):
            match = func_pattern.search(line)
            if not match:
                continue

            params_str = match.group(1)
            if not params_str or params_str.strip() == "":
                continue

            # Check each parameter for type annotation
            params = params_str.split(",")
            for param in params:
                param = param.strip()
                if not param:
                    continue
                # Skip destructuring, rest params, and default values without type
                if param.startswith("...") or param.startswith("{") or param.startswith("["):
                    continue
                # Simple check: if there's no colon before any = or , it's untyped
                name_part = param.split("=")[0].strip()
                if ":" not in name_part and name_part:
                    issue = Issue(
                        rule_id=self.id,
                        rule_name=self.name,
                        severity=self.severity,
                        language=self.language,
                        filepath=filepath,
                        line=i,
                        message=self.message_template,
                        snippet=line.strip(),
                    )
                    issues.append(issue)
                    break  # One issue per function declaration

        return issues


class Ts003_NonNullAssertion(Rule):
    """TS003: Detect excessive non-null assertions (!).

    Overusing the ! operator suppresses null checks and can cause runtime errors.
    """

    id = "TS003"
    name = "Non-null Assertion Abuse"
    severity = "warning"
    language = "typescript"
    description = "Detects excessive non-null assertion operator (!) usage."
    pattern = re.compile(r'\w+!(?:\.|\[|;|\)|,|$)')
    message_template = "Non-null assertion (!) detected. Consider proper null checking instead."


class Ts004_EnumVsConstEnum(Rule):
    """TS004: Suggest using const enum for performance.

    Regular enums generate runtime code; const enums are inlined by the compiler.
    """

    id = "TS004"
    name = "Enum vs Const Enum"
    severity = "info"
    language = "typescript"
    description = "Suggests using const enum instead of regular enum for better performance."
    pattern = re.compile(r'\benum\s+\w+')
    message_template = "Regular enum detected. Consider using 'const enum' for compile-time inlining."


class Ts005_UnusedInterfaceType(Rule):
    """TS005: Detect potentially unused interfaces and type aliases.

    AI-generated code often defines types that are never referenced.
    """

    id = "TS005"
    name = "Unused Interface/Type"
    severity = "info"
    language = "typescript"
    description = "Detects interfaces and type aliases that may be unused."
    pattern = re.compile(r'(?:interface|type)\s+(\w+)')
    message_template = "Type '{}' may be unused. Verify it is referenced elsewhere in the codebase."

    def check(self, content: str, filepath: str) -> list[Issue]:
        """Check for unused interfaces and type aliases."""
        issues = []
        lines = content.splitlines()
        type_pattern = re.compile(r'(?:interface|type)\s+(\w+)')

        for i, line in enumerate(lines, 1):
            match = type_pattern.search(line)
            if not match:
                continue

            type_name = match.group(1)
            # Count occurrences in the file
            name_pattern = re.compile(r'\b' + re.escape(type_name) + r'\b')
            count = sum(1 for l in lines if name_pattern.search(l))

            if count <= 1:
                issue = Issue(
                    rule_id=self.id,
                    rule_name=self.name,
                    severity=self.severity,
                    language=self.language,
                    filepath=filepath,
                    line=i,
                    message=self.message_template.format(type_name),
                    snippet=line.strip(),
                )
                issues.append(issue)

        return issues


class Ts006_ComplexCondition(Rule):
    """TS006: Detect overly complex conditional expressions.

    Complex boolean expressions are hard to read and error-prone.
    """

    id = "TS006"
    name = "Complex Condition"
    severity = "warning"
    language = "typescript"
    description = "Detects conditional expressions with more than 3 logical operators."
    pattern = re.compile(r'(?:&&|\|\|){3,}')
    message_template = "Complex conditional expression detected. Extract into a well-named variable or function."


class Ts007_UnsafeTypeAssertion(Rule):
    """TS007: Detect unsafe type assertions using 'as'.

    Type assertions bypass TypeScript's type checking and can hide bugs.
    """

    id = "TS007"
    name = "Unsafe Type Assertion"
    severity = "warning"
    language = "typescript"
    description = "Detects type assertions using 'as' that may be unsafe."
    pattern = re.compile(r'\bas\s+\w+\b')
    message_template = "Type assertion detected. Consider using type guards or unknown intermediate type."


class Ts008_MissingReturnType(Rule):
    """TS008: Detect functions without explicit return type annotations.

    Explicit return types improve readability and catch unintended return values.
    """

    id = "TS008"
    name = "Missing Return Type"
    severity = "info"
    language = "typescript"
    description = "Detects functions and methods without explicit return type annotations."
    pattern = re.compile(
        r'(?:function\s+\w+|(?:const|let|var)\s+\w+\s*=\s*(?:async\s+)?)'
        r'(?:\([^)]*\)|\w+)\s*(?::\s*\w+[^{]*)?\s*\{'
    )
    message_template = "Function may be missing explicit return type annotation. Add return type for clarity."

    def check(self, content: str, filepath: str) -> list[Issue]:
        """Check for functions without return type annotations."""
        issues = []
        lines = content.splitlines()
        func_pattern = re.compile(
            r'(?:function\s+(\w+)\s*\([^)]*\)|'
            r'(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:\([^)]*\)|[^=])\s*=>)'
        )

        for i, line in enumerate(lines, 1):
            match = func_pattern.search(line)
            if not match:
                continue

            # Check if there's a return type annotation
            # Look for : type before { or =>
            func_name = match.group(1) or match.group(2) or ""
            if not func_name:
                continue

            # Simple heuristic: if the line doesn't have : before { or =>
            # and it's not a constructor
            if func_name == "constructor":
                continue

            before_brace = line[:line.find("{")] if "{" in line else line
            if ":" not in before_brace.split(func_name)[-1]:
                issue = Issue(
                    rule_id=self.id,
                    rule_name=self.name,
                    severity=self.severity,
                    language=self.language,
                    filepath=filepath,
                    line=i,
                    message=self.message_template,
                    snippet=line.strip(),
                )
                issues.append(issue)

        return issues


class Ts009_ConsoleLog(Rule):
    """TS009: Detect console.log debugging statements in TypeScript.

    TypeScript code should use a proper logging framework instead of console.log.
    """

    id = "TS009"
    name = "Console.log Debug"
    severity = "warning"
    language = "typescript"
    description = "Detects console.log statements that may be leftover debug code."
    pattern = re.compile(r'\bconsole\.(?:log|debug|info|warn|error|trace)\s*\(')
    message_template = "Console logging statement found. Remove or replace with proper logging for production."


class Ts010_HardcodedSecret(Rule):
    """TS010: Detect hardcoded API keys, tokens, and secrets in TypeScript.

    Hardcoded credentials in TypeScript source code are a serious security risk.
    """

    id = "TS010"
    name = "Hardcoded Secret"
    severity = "error"
    language = "typescript"
    description = "Detects hardcoded API keys, tokens, and secrets."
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


# List of all TypeScript rules
TYPESCRIPT_RULES = [
    Ts001_AnyTypeAbuse(),
    Ts002_MissingTypeAnnotation(),
    Ts003_NonNullAssertion(),
    Ts004_EnumVsConstEnum(),
    Ts005_UnusedInterfaceType(),
    Ts006_ComplexCondition(),
    Ts007_UnsafeTypeAssertion(),
    Ts008_MissingReturnType(),
    Ts009_ConsoleLog(),
    Ts010_HardcodedSecret(),
]
