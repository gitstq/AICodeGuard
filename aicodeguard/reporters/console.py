"""
Console reporter for AICodeGuard.

Outputs colored, formatted results to the terminal.
"""

from io import StringIO

from ..rules.base import Issue
from ..utils import Colors


class ConsoleReporter:
    """Reports issues to the console with colored output.

    Attributes:
        use_color: Whether to use ANSI color codes.
        quiet: Whether to suppress non-error output.
    """

    SEVERITY_ORDER = {"error": 0, "warning": 1, "info": 2}

    def __init__(self, use_color: bool = True, quiet: bool = False):
        """Initialize the console reporter.

        Args:
            use_color: Whether to use colored output.
            quiet: Whether to suppress non-error output.
        """
        self.use_color = use_color
        self.quiet = quiet

    def _color(self, text: str, color_code: str) -> str:
        """Apply color to text if colors are enabled.

        Args:
            text: Text to colorize.
            color_code: ANSI color code.

        Returns:
            Colorized text or plain text if colors are disabled.
        """
        if self.use_color:
            return f"{color_code}{text}{Colors.RESET}"
        return text

    def _severity_color(self, severity: str) -> str:
        """Get the color code for a severity level.

        Args:
            severity: Severity level string.

        Returns:
            ANSI color code.
        """
        return {
            "error": Colors.RED,
            "warning": Colors.YELLOW,
            "info": Colors.BLUE,
        }.get(severity, Colors.WHITE)

    def _severity_icon(self, severity: str) -> str:
        """Get an icon for a severity level.

        Args:
            severity: Severity level string.

        Returns:
            Icon string.
        """
        return {
            "error": "E",
            "warning": "W",
            "info": "I",
        }.get(severity, "?")

    def generate_report(self, issues: list[Issue], scanner=None) -> str:
        """Generate a console report as a string.

        Args:
            issues: List of issues to report.
            scanner: Scanner instance (for file count info).

        Returns:
            Formatted report string.
        """
        buf = StringIO()

        if self.quiet:
            # In quiet mode, only include errors
            errors = [i for i in issues if i.severity == "error"]
            for issue in errors:
                self._write_issue(buf, issue)
            return buf.getvalue()

        # Sort issues by severity then by file then by line
        sorted_issues = sorted(
            issues,
            key=lambda i: (self.SEVERITY_ORDER.get(i.severity, 99), i.filepath, i.line),
        )

        # Write header
        self._write_header(buf, scanner, len(sorted_issues))

        if not sorted_issues:
            self._write_no_issues(buf)
            return buf.getvalue()

        # Write issues grouped by file
        current_file = None
        for issue in sorted_issues:
            if issue.filepath != current_file:
                current_file = issue.filepath
                self._write_file_header(buf, current_file)
            self._write_issue(buf, issue)

        # Write summary
        self._write_summary(buf, sorted_issues)

        return buf.getvalue()

    def _write_header(self, buf: StringIO, scanner, total_issues: int):
        """Write the report header."""
        title = self._color("AICodeGuard", Colors.BOLD + Colors.CYAN)
        version = self._color("v1.0.0", Colors.DIM)
        buf.write(f"\n  {title} {version} - Scan Results\n")
        buf.write(f"  {'=' * 60}\n")

        if scanner:
            buf.write(f"  Files scanned: {scanner.scanned_files}\n")
            if scanner.skipped_files > 0:
                buf.write(f"  Files skipped: {scanner.skipped_files}\n")

        buf.write(f"  Issues found:  {total_issues}\n")
        buf.write("\n")

    def _write_no_issues(self, buf: StringIO):
        """Write message when no issues are found."""
        msg = self._color("  No issues found!", Colors.GREEN + Colors.BOLD)
        buf.write(f"{msg}\n\n")

    def _write_file_header(self, buf: StringIO, filepath: str):
        """Write a file header."""
        header = self._color(f"  {filepath}", Colors.BOLD + Colors.WHITE)
        buf.write(f"{header}\n")
        buf.write(f"  {'-' * 60}\n")

    def _write_issue(self, buf: StringIO, issue: Issue):
        """Write a single issue."""
        sev_color = self._severity_color(issue.severity)
        icon = self._color(f" [{self._severity_icon(issue.severity)}]", sev_color)

        location = self._color(f"{issue.line}:{issue.column}", Colors.DIM)
        rule_id = self._color(f"{issue.rule_id}", Colors.CYAN)

        buf.write(f"    {icon} {location}  {rule_id}  {issue.message}\n")

        if issue.snippet:
            snippet = self._color(f"         {issue.snippet}", Colors.DIM)
            buf.write(f"{snippet}\n")

    def _write_summary(self, buf: StringIO, issues: list[Issue]):
        """Write the issue summary."""
        buf.write("\n")
        buf.write(f"  {'=' * 60}\n")

        error_count = sum(1 for i in issues if i.severity == "error")
        warning_count = sum(1 for i in issues if i.severity == "warning")
        info_count = sum(1 for i in issues if i.severity == "info")

        if error_count > 0:
            buf.write(f"    {self._color(f'Errors:   {error_count}', Colors.RED)}\n")
        if warning_count > 0:
            buf.write(f"    {self._color(f'Warnings: {warning_count}', Colors.YELLOW)}\n")
        if info_count > 0:
            buf.write(f"    {self._color(f'Info:     {info_count}', Colors.BLUE)}\n")

        buf.write(f"    {'-' * 30}\n")
        total = len(issues)
        total_color = Colors.RED if error_count > 0 else (Colors.YELLOW if warning_count > 0 else Colors.GREEN)
        buf.write(f"    {self._color(f'Total:    {total}', total_color)}\n")
        buf.write("\n")
