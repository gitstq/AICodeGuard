"""
CLI entry point for AICodeGuard.

Provides command-line interface for scanning source files and managing rules.
"""

import argparse
import sys
import os

from . import __version__
from .scanner import Scanner
from .rules import get_rules, get_languages, get_rule_count, get_total_rule_count
from .reporters.console import ConsoleReporter
from .reporters.json_reporter import JSONReporter
from .reporters.sarif_reporter import SARIFReporter
from .reporters.html_reporter import HTMLReporter


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the CLI.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="aicodeguard",
        description="AICodeGuard - AI-Generated Code Quality Detection Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  aicodeguard scan ./src --language python\n"
            "  aicodeguard scan ./project --format json --output report.json\n"
            "  aicodeguard scan ./project --severity error\n"
            "  aicodeguard rules --language python\n"
            "  aicodeguard version\n"
        ),
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Scan command
    scan_parser = subparsers.add_parser(
        "scan",
        help="Scan files or directories for code quality issues",
    )
    scan_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="File or directory path to scan (default: current directory)",
    )
    scan_parser.add_argument(
        "-l", "--language",
        choices=get_languages(),
        default=None,
        help="Target language to scan (default: all supported languages)",
    )
    scan_parser.add_argument(
        "-f", "--format",
        choices=["console", "json", "sarif", "html"],
        default="console",
        help="Output format (default: console)",
    )
    scan_parser.add_argument(
        "-o", "--output",
        default=None,
        help="Output file path (required for json, sarif, html formats)",
    )
    scan_parser.add_argument(
        "-s", "--severity",
        choices=["error", "warning", "info"],
        default=None,
        help="Minimum severity level to report (default: all)",
    )
    scan_parser.add_argument(
        "-e", "--exclude",
        action="append",
        default=[],
        help="Glob patterns to exclude (can be specified multiple times)",
    )
    scan_parser.add_argument(
        "-i", "--include",
        action="append",
        default=[],
        help="Glob patterns to include (can be specified multiple times)",
    )
    scan_parser.add_argument(
        "--no-color",
        action="store_true",
        default=False,
        help="Disable colored output",
    )
    scan_parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        default=False,
        help="Suppress all output except errors",
    )

    # Rules command
    rules_parser = subparsers.add_parser(
        "rules",
        help="List available detection rules",
    )
    rules_parser.add_argument(
        "-l", "--language",
        choices=get_languages(),
        default=None,
        help="Filter rules by language",
    )
    rules_parser.add_argument(
        "-s", "--severity",
        choices=["error", "warning", "info"],
        default=None,
        help="Filter rules by severity",
    )

    # Version command
    subparsers.add_parser(
        "version",
        help="Show version information",
    )

    return parser


def cmd_scan(args: argparse.Namespace) -> int:
    """Execute the scan command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 if issues found, 2 for errors).
    """
    path = args.path
    if not os.path.exists(path):
        print(f"Error: Path '{path}' does not exist.", file=sys.stderr)
        return 2

    scanner = Scanner(
        language=args.language,
        severity=args.severity,
        exclude_patterns=args.exclude,
        include_patterns=args.include,
    )

    issues = scanner.scan_path(path)

    # Select reporter
    use_color = not args.no_color and args.format == "console"
    if args.format == "console":
        reporter = ConsoleReporter(use_color=use_color, quiet=args.quiet)
    elif args.format == "json":
        reporter = JSONReporter()
    elif args.format == "sarif":
        reporter = SARIFReporter()
    elif args.format == "html":
        reporter = HTMLReporter()
    else:
        reporter = ConsoleReporter(use_color=use_color, quiet=args.quiet)

    # Generate report
    output = reporter.generate_report(issues, scanner)

    # Write to file or stdout
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        if not args.quiet:
            print(f"Report written to: {args.output}")
    else:
        print(output, end="")

    # Return exit code based on issue severity
    error_count = sum(1 for i in issues if i.severity == "error")
    if error_count > 0:
        return 1
    return 0


def cmd_rules(args: argparse.Namespace) -> int:
    """Execute the rules command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (always 0).
    """
    rules = get_rules(language=args.language, severity=args.severity)

    if not rules:
        print("No rules found matching the specified filters.")
        return 0

    # Group by language
    by_language = {}
    for rule in rules:
        by_language.setdefault(rule.language, []).append(rule)

    for lang in sorted(by_language.keys()):
        print(f"\n  {lang.upper()} ({len(by_language[lang])} rules):")
        print(f"  {'-' * 60}")
        for rule in by_language[lang]:
            severity_icon = {"error": "[E]", "warning": "[W]", "info": "[I]"}[rule.severity]
            print(f"    {severity_icon} {rule.id}: {rule.name}")
            print(f"        {rule.description}")

    print(f"\n  Total: {len(rules)} rules")
    return 0


def cmd_version(args: argparse.Namespace) -> int:
    """Execute the version command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (always 0).
    """
    rule_counts = get_rule_count()
    total = get_total_rule_count()
    langs = ", ".join(get_languages())

    print(f"AICodeGuard v{__version__}")
    print(f"  Supported languages: {langs}")
    print(f"  Total detection rules: {total}")
    for lang, count in sorted(rule_counts.items()):
        print(f"    {lang}: {count} rules")
    return 0


def main() -> int:
    """Main entry point for the CLI.

    Returns:
        Exit code.
    """
    parser = create_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "scan":
        return cmd_scan(args)
    elif args.command == "rules":
        return cmd_rules(args)
    elif args.command == "version":
        return cmd_version(args)
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())
