"""
Utility functions for AICodeGuard.
"""

import os
import re
from typing import Optional


# Default directories to exclude during scanning
DEFAULT_EXCLUDE_DIRS = {
    "node_modules",
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    "vendor",
    "dist",
    "build",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
    ".eggs",
    "*.egg-info",
    ".idea",
    ".vscode",
    "target",
    "coverage",
    ".next",
    ".nuxt",
}

# File extension to language mapping
EXTENSION_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".go": "go",
    ".rs": "rust",
}

# ANSI color codes for terminal output
class Colors:
    """ANSI color codes for terminal output."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BG_RED = "\033[41m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"


def get_language_from_file(filepath: str) -> Optional[str]:
    """Determine the programming language based on file extension.

    Args:
        filepath: Path to the source file.

    Returns:
        Language name string or None if unrecognized.
    """
    _, ext = os.path.splitext(filepath)
    return EXTENSION_MAP.get(ext.lower())


def should_exclude_dir(dirname: str) -> bool:
    """Check if a directory should be excluded from scanning.

    Args:
        dirname: Name of the directory.

    Returns:
        True if the directory should be excluded.
    """
    return dirname in DEFAULT_EXCLUDE_DIRS


def matches_glob(filepath: str, patterns: list[str]) -> bool:
    """Check if a filepath matches any of the given glob patterns.

    Args:
        filepath: Path to check.
        patterns: List of glob patterns.

    Returns:
        True if filepath matches any pattern.
    """
    import fnmatch
    for pattern in patterns:
        if fnmatch.fnmatch(filepath, pattern):
            return True
        # Also check just the basename
        if fnmatch.fnmatch(os.path.basename(filepath), pattern):
            return True
    return False


def count_lines(content: str) -> int:
    """Count the number of lines in content.

    Args:
        content: String content.

    Returns:
        Number of lines.
    """
    return len(content.splitlines())


def get_line(content: str, line_number: int) -> str:
    """Get a specific line from content (1-indexed).

    Args:
        content: Full file content.
        line_number: 1-indexed line number.

    Returns:
        The line content or empty string if out of range.
    """
    lines = content.splitlines()
    if 1 <= line_number <= len(lines):
        return lines[line_number - 1]
    return ""


def find_matching_lines(content: str, pattern: re.Pattern) -> list[tuple[int, str]]:
    """Find all lines matching a regex pattern.

    Args:
        content: Full file content.
        pattern: Compiled regex pattern.

    Returns:
        List of (line_number, line_content) tuples.
    """
    matches = []
    for i, line in enumerate(content.splitlines(), 1):
        if pattern.search(line):
            matches.append((i, line))
    return matches


def strip_comments(content: str, language: str) -> str:
    """Strip comments from source code for analysis purposes.

    This is a simple comment stripper that handles common comment patterns.
    It does not handle all edge cases (e.g., strings containing comment markers).

    Args:
        content: Source code content.
        language: Programming language.

    Returns:
        Content with comments removed.
    """
    lines = content.splitlines()
    result = []

    for line in lines:
        stripped = _strip_line_comment(line, language)
        result.append(stripped)

    return "\n".join(result)


def _strip_line_comment(line: str, language: str) -> str:
    """Strip line comment from a single line of code.

    Args:
        line: Single line of code.
        language: Programming language.

    Returns:
        Line with comment removed.
    """
    # Simple approach: find comment start outside of strings
    in_string = None
    escape_next = False
    i = 0

    while i < len(line):
        char = line[i]

        if escape_next:
            escape_next = False
            i += 1
            continue

        if char == "\\":
            escape_next = True
            i += 1
            continue

        if in_string:
            if char == in_string:
                in_string = None
        else:
            if char in ('"', "'"):
                in_string = char
            elif char == "#" and language == "python":
                return line[:i].rstrip()
            elif char == "/" and i + 1 < len(line) and line[i + 1] == "/":
                if language in ("javascript", "typescript", "go", "rust"):
                    return line[:i].rstrip()
            elif language == "python" and i + 2 < len(line):
                triple = line[i:i+3]
                if triple in ('"""', "'''"):
                    return line[:i].rstrip()

        i += 1

    return line


def compute_function_lengths(content: str, language: str) -> list[tuple[str, int, int, int]]:
    """Compute function/method lengths in source code.

    Returns list of (function_name, start_line, end_line, line_count).

    Args:
        content: Source code content.
        language: Programming language.

    Returns:
        List of tuples with function info.
    """
    functions = []
    lines = content.splitlines()

    if language == "python":
        functions = _python_function_lengths(lines)
    elif language in ("javascript", "typescript"):
        functions = _js_ts_function_lengths(lines)
    elif language == "go":
        functions = _go_function_lengths(lines)
    elif language == "rust":
        functions = _rust_function_lengths(lines)

    return functions


def _python_function_lengths(lines: list[str]) -> list[tuple[str, int, int, int]]:
    """Detect Python function lengths."""
    functions = []
    func_pattern = re.compile(r'^(\s*)def\s+(\w+)\s*\(')
    class_pattern = re.compile(r'^(\s*)class\s+\w+')
    dedent_pattern = re.compile(r'^(\s*)')

    i = 0
    while i < len(lines):
        match = func_pattern.match(lines[i])
        if match:
            indent = len(match.group(1))
            name = match.group(2)
            start = i + 1
            i += 1
            while i < len(lines):
                if lines[i].strip() == "":
                    i += 1
                    continue
                current_indent = len(dedent_pattern.match(lines[i]).group(1))
                if current_indent <= indent:
                    break
                i += 1
            end = i
            functions.append((name, start, end, end - start + 1))
        else:
            i += 1
    return functions


def _js_ts_function_lengths(lines: list[str]) -> list[tuple[str, int, int, int]]:
    """Detect JavaScript/TypeScript function lengths."""
    functions = []
    func_pattern = re.compile(
        r'(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>|\w+\s*=>))'
    )
    brace_count = 0
    func_start = -1
    func_name = ""

    for i, line in enumerate(lines):
        match = func_pattern.search(line)
        if match and brace_count == 0:
            func_name = match.group(1) or match.group(2) or "anonymous"
            func_start = i + 1
            brace_count = line.count("{") - line.count("}")

        if func_start > 0:
            brace_count += line.count("{") - line.count("}")
            if brace_count <= 0:
                functions.append((func_name, func_start, i + 1, i + 1 - func_start + 1))
                func_start = -1
                brace_count = 0

    return functions


def _go_function_lengths(lines: list[str]) -> list[tuple[str, int, int, int]]:
    """Detect Go function lengths."""
    functions = []
    func_pattern = re.compile(r'func\s+(?:\([^)]+\)\s+)?(\w+)\s*\(')
    brace_count = 0
    func_start = -1
    func_name = ""

    for i, line in enumerate(lines):
        match = func_pattern.search(line)
        if match and brace_count == 0:
            func_name = match.group(1)
            func_start = i + 1
            brace_count = line.count("{") - line.count("}")

        if func_start > 0:
            brace_count += line.count("{") - line.count("}")
            if brace_count <= 0:
                functions.append((func_name, func_start, i + 1, i + 1 - func_start + 1))
                func_start = -1
                brace_count = 0

    return functions


def _rust_function_lengths(lines: list[str]) -> list[tuple[str, int, int, int]]:
    """Detect Rust function lengths."""
    functions = []
    func_pattern = re.compile(r'fn\s+(\w+)\s*[<(]')
    brace_count = 0
    func_start = -1
    func_name = ""

    for i, line in enumerate(lines):
        match = func_pattern.search(line)
        if match and brace_count == 0:
            func_name = match.group(1)
            func_start = i + 1
            brace_count = line.count("{") - line.count("}")

        if func_start > 0:
            brace_count += line.count("{") - line.count("}")
            if brace_count <= 0:
                functions.append((func_name, func_start, i + 1, i + 1 - func_start + 1))
                func_start = -1
                brace_count = 0

    return functions


def find_duplicate_blocks(content: str, min_lines: int = 4) -> list[tuple[int, int]]:
    """Find duplicate code blocks in source content.

    Args:
        content: Source code content.
        min_lines: Minimum number of lines for a block to be considered.

    Returns:
        List of (line_number, block_length) tuples for duplicate blocks.
    """
    lines = content.splitlines()
    duplicates = []
    seen_blocks = {}

    for i in range(len(lines) - min_lines + 1):
        block = tuple(lines[i:i + min_lines])
        # Normalize whitespace for comparison
        normalized = tuple(l.strip() for l in block if l.strip())
        if len(normalized) < min_lines:
            continue

        key = "\n".join(normalized)
        if key in seen_blocks:
            duplicates.append((i + 1, min_lines))
        else:
            seen_blocks[key] = i + 1

    return duplicates
