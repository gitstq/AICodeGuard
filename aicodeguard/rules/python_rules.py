"""
Python detection rules for AICodeGuard.

Detects common quality issues in AI-generated Python code.
"""

import re
from .base import Rule, Issue


class Py001_HallucinatedImport(Rule):
    """PY001: Detect imports of non-standard-library modules that may be hallucinated.

    AI models sometimes import modules that don't exist in the standard library
    or suggest third-party packages without proper requirements. This rule flags
    imports of common third-party packages that are frequently hallucinated.
    """

    id = "PY001"
    name = "Hallucinated Import"
    severity = "error"
    language = "python"
    description = (
        "Detects imports of modules that are commonly hallucinated by AI models. "
        "These are third-party packages that may not be installed."
    )
    pattern = re.compile(
        r'^\s*(?:from|import)\s+(?:'
        r'requests|numpy|pandas|flask|django|fastapi|pydantic|'
        r'scipy|sklearn|tensorflow|torch|cv2|PIL|'
        r'boto3|aiohttp|httpx|rich|typer|click|'
        r'pytest|black|isort|mypy|flake8|'
        r'sqlalchemy|alembic|celery|redis|'
        r'yaml|toml|dotenv|python_dotenv'
        r')\b'
    )
    message_template = (
        "Possible hallucinated import: '{}' is a third-party package. "
        "Ensure it is listed in requirements.txt or pyproject.toml."
    )


class Py002_HardcodedApiKey(Rule):
    """PY002: Detect hardcoded API keys, tokens, and secrets.

    AI-generated code often contains placeholder or hardcoded credentials
    which is a serious security risk.
    """

    id = "PY002"
    name = "Hardcoded API Key"
    severity = "error"
    language = "python"
    description = "Detects hardcoded API keys, tokens, passwords, and secrets."
    pattern = re.compile(
        r'(?:'
        r'(?:api[_-]?key|api[_-]?secret|access[_-]?token|auth[_-]?token|'
        r'private[_-]?key|secret[_-]?key|password|passwd|db[_-]?password|'
        r'bearer[_-]?token)\s*=\s*["\'][^"\']{8,}["\']'
        r'|["\'][A-Za-z0-9+/]{40,}["\']'
        r'|sk-[A-Za-z0-9]{20,}'
        r'|ghp_[A-Za-z0-9]{36,}'
        r'|gho_[A-Za-z0-9]{36,}'
        r'|AKIA[A-Z0-9]{16}'
        r')',
        re.IGNORECASE,
    )
    message_template = (
        "Hardcoded secret detected. Use environment variables or a secrets manager."
    )


class Py003_TodoFixmeComment(Rule):
    """PY003: Detect TODO, FIXME, HACK, and XXX comments.

    AI models often leave placeholder comments indicating incomplete code.
    """

    id = "PY003"
    name = "TODO/FIXME Comment"
    severity = "info"
    language = "python"
    description = "Detects TODO, FIXME, HACK, and XXX comments that indicate incomplete code."
    pattern = re.compile(r'#\s*(?:TODO|FIXME|HACK|XXX)\b', re.IGNORECASE)
    message_template = "Placeholder comment found: '{}'. Resolve or remove before production."


class Py004_BareExcept(Rule):
    """PY004: Detect bare except clauses.

    Bare except clauses catch all exceptions including SystemExit and
    KeyboardInterrupt, which can hide real bugs.
    """

    id = "PY004"
    name = "Bare Except"
    severity = "warning"
    language = "python"
    description = "Detects bare except clauses that catch all exceptions."
    pattern = re.compile(r'except\s*:')
    message_template = "Bare except catches all exceptions including SystemExit. Use 'except Exception:' instead."


class Py005_PrintDebug(Rule):
    """PY005: Detect print() statements used for debugging.

    AI-generated code often leaves print() debugging statements that
    should be replaced with proper logging.
    """

    id = "PY005"
    name = "Print Debug Statement"
    severity = "warning"
    language = "python"
    description = "Detects print() statements that may be leftover debug code."
    pattern = re.compile(r'^\s*print\s*\(')
    message_template = "Debug print statement found. Replace with logging module for production code."


class Py006_UnusedImport(Rule):
    """PY006: Detect potentially unused imports.

    AI-generated code sometimes imports modules that are never used in the file.
    This rule uses a simple heuristic: if an import name doesn't appear elsewhere
    in the file, it may be unused.
    """

    id = "PY006"
    name = "Unused Import"
    severity = "info"
    language = "python"
    description = "Detects imports that appear to be unused in the file."
    pattern = re.compile(r'^\s*(?:from\s+(\S+)\s+import\s+(.+)|import\s+(\S+))')
    message_template = "Potentially unused import: '{}'. Verify this import is needed."

    def check(self, content: str, filepath: str) -> list[Issue]:
        """Check for unused imports by comparing import names against usage."""
        issues = []
        lines = content.splitlines()
        import_pattern = re.compile(
            r'^\s*(?:from\s+(\S+)\s+import\s+(.+)|import\s+(\S+))'
        )

        for i, line in enumerate(lines, 1):
            match = import_pattern.match(line)
            if not match:
                continue

            # Extract imported names
            names = []
            if match.group(2):
                # from X import a, b, c
                raw = match.group(2)
                for part in raw.split(","):
                    part = part.strip()
                    if " as " in part:
                        names.append(part.split(" as ")[1].strip())
                    else:
                        names.append(part.split(".")[0])
            elif match.group(3):
                # import X
                raw = match.group(3)
                if " as " in raw:
                    names.append(raw.split(" as ")[1].strip())
                else:
                    names.append(raw.split(".")[0])

            # Check if each name is used elsewhere in the file
            for name in names:
                if not name or name == "*":
                    continue
                # Count occurrences - the import line itself counts as 1
                name_pattern = re.compile(r'\b' + re.escape(name) + r'\b')
                count = sum(1 for l in lines if name_pattern.search(l))
                if count <= 1:
                    issue = Issue(
                        rule_id=self.id,
                        rule_name=self.name,
                        severity=self.severity,
                        language=self.language,
                        filepath=filepath,
                        line=i,
                        message=self.message_template.format(name),
                        snippet=line.strip(),
                    )
                    issues.append(issue)

        return issues


class Py007_UnsafeEvalExec(Rule):
    """PY007: Detect unsafe eval() and exec() calls.

    Using eval() or exec() with untrusted input is a critical security vulnerability.
    """

    id = "PY007"
    name = "Unsafe eval/exec"
    severity = "error"
    language = "python"
    description = "Detects use of eval() and exec() which are dangerous with untrusted input."
    pattern = re.compile(r'\b(?:eval|exec)\s*\(')
    message_template = "Unsafe '{}' call detected. This can execute arbitrary code. Use safer alternatives."


class Py008_HardcodedFilePath(Rule):
    """PY008: Detect hardcoded file paths.

    AI-generated code often contains hardcoded file paths that won't work
    across different environments.
    """

    id = "PY008"
    name = "Hardcoded File Path"
    severity = "warning"
    language = "python"
    description = "Detects hardcoded file paths that should use configuration or constants."
    pattern = re.compile(
        r'["\'](?:/home/|/Users/|/tmp/|/var/|C:\\\\|D:\\\\)[^"\']+["\']'
    )
    message_template = "Hardcoded file path detected. Use configuration files or environment variables."


class Py009_LongFunction(Rule):
    """PY009: Detect overly long functions (>50 lines).

    Long functions are harder to understand, test, and maintain.
    AI-generated code tends to produce monolithic functions.
    """

    id = "PY009"
    name = "Long Function"
    severity = "warning"
    language = "python"
    description = "Detects functions longer than 50 lines."
    pattern = None  # Uses advanced check only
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
                    snippet=f"def {name}() -> {count} lines",
                )
                issues.append(issue)

        return issues


class Py010_DuplicateCodeBlock(Rule):
    """PY010: Detect duplicate code blocks.

    AI models sometimes repeat similar code blocks instead of abstracting
    them into reusable functions.
    """

    id = "PY010"
    name = "Duplicate Code Block"
    severity = "warning"
    language = "python"
    description = "Detects duplicate code blocks of 4 or more lines."
    pattern = None  # Uses advanced check only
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


class Py011_UnsafePickleYaml(Rule):
    """PY011: Detect unsafe pickle/yaml.load calls.

    pickle.load() and yaml.load() without a safe Loader can execute
    arbitrary code.
    """

    id = "PY011"
    name = "Unsafe pickle/yaml.load"
    severity = "error"
    language = "python"
    description = "Detects unsafe pickle.load() and yaml.load() calls that can execute arbitrary code."
    pattern = re.compile(
        r'(?:pickle\.load|yaml\.load(?:_all)?)\s*\((?!.*Loader)'
    )
    message_template = (
        "Unsafe deserialization call detected. "
        "Use pickle.loads with trusted data only, or yaml.safe_load()."
    )


class Py012_DeadCode(Rule):
    """PY012: Detect dead code (unreachable code after return/raise/break).

    AI-generated code sometimes has statements after return, raise, or break
    that can never be executed.
    """

    id = "PY012"
    name = "Dead Code"
    severity = "warning"
    language = "python"
    description = "Detects unreachable code after return, raise, or break statements."
    pattern = None  # Uses advanced check only
    message_template = "Unreachable code detected after '{}' at line {}. This code will never execute."

    def check(self, content: str, filepath: str) -> list[Issue]:
        return []

    def check_advanced(self, content: str, filepath: str) -> list[Issue]:
        """Check for dead code after return/raise/break."""
        issues = []
        lines = content.splitlines()
        terminators = re.compile(r'^\s*(?:return|raise|break|continue)\b')

        for i, line in enumerate(lines):
            if terminators.match(line):
                # Check if the return/raise is not inside a conditional
                stripped = line.strip()
                if stripped.startswith("return ") or stripped == "return":
                    # Simple return (not inside if/else)
                    indent = len(line) - len(line.lstrip())
                    # Look at next non-empty line
                    j = i + 1
                    while j < len(lines) and lines[j].strip() == "":
                        j += 1
                    if j < len(lines):
                        next_indent = len(lines[j]) - len(lines[j].lstrip())
                        if next_indent >= indent and lines[j].strip():
                            issue = Issue(
                                rule_id=self.id,
                                rule_name=self.name,
                                severity=self.severity,
                                language=self.language,
                                filepath=filepath,
                                line=j + 1,
                                message=self.message_template.format(
                                    stripped.split("(")[0], i + 1
                                ),
                                snippet=lines[j].strip(),
                            )
                            issues.append(issue)

        return issues


class Py013_MutableDefaultArgument(Rule):
    """PY013: Detect mutable default arguments.

    Using mutable objects (list, dict, set) as default arguments is a common
    Python pitfall. The default is shared across all calls.
    """

    id = "PY013"
    name = "Mutable Default Argument"
    severity = "warning"
    language = "python"
    description = "Detects mutable default arguments (list, dict, set) which are shared across calls."
    pattern = re.compile(r'def\s+\w+\s*\([^)]*=\s*(?:\[\]|\{\}|set\(\))')
    message_template = (
        "Mutable default argument detected. Use None as default and initialize inside the function."
    )


class Py014_SubprocessShell(Rule):
    """PY014: Detect subprocess with shell=True.

    Using shell=True with subprocess can lead to shell injection vulnerabilities.
    """

    id = "PY014"
    name = "Subprocess Shell Injection"
    severity = "error"
    language = "python"
    description = "Detects subprocess calls with shell=True which can lead to shell injection."
    pattern = re.compile(r'subprocess\.(?:call|run|Popen|check_output|check_call)\s*\([^)]*shell\s*=\s*True')
    message_template = (
        "subprocess with shell=True detected. This is a shell injection risk. "
        "Use shell=False with a list of arguments."
    )


# List of all Python rules
PYTHON_RULES = [
    Py001_HallucinatedImport(),
    Py002_HardcodedApiKey(),
    Py003_TodoFixmeComment(),
    Py004_BareExcept(),
    Py005_PrintDebug(),
    Py006_UnusedImport(),
    Py007_UnsafeEvalExec(),
    Py008_HardcodedFilePath(),
    Py009_LongFunction(),
    Py010_DuplicateCodeBlock(),
    Py011_UnsafePickleYaml(),
    Py012_DeadCode(),
    Py013_MutableDefaultArgument(),
    Py014_SubprocessShell(),
]
