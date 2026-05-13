"""
HTML reporter for AICodeGuard.

Generates a standalone HTML report with embedded CSS and statistics.
"""

import os
from ..rules.base import Issue


class HTMLReporter:
    """Reports issues in a standalone HTML format with embedded CSS."""

    def generate_report(self, issues: list[Issue], scanner=None) -> str:
        """Generate an HTML report.

        Args:
            issues: List of issues to report.
            scanner: Scanner instance (for metadata).

        Returns:
            Complete HTML document string.
        """
        # Sort issues by severity, file, and line
        severity_order = {"error": 0, "warning": 1, "info": 2}
        sorted_issues = sorted(
            issues,
            key=lambda i: (severity_order.get(i.severity, 99), i.filepath, i.line),
        )

        # Compute statistics
        stats = {
            "total": len(sorted_issues),
            "errors": sum(1 for i in sorted_issues if i.severity == "error"),
            "warnings": sum(1 for i in sorted_issues if i.severity == "warning"),
            "info": sum(1 for i in sorted_issues if i.severity == "info"),
            "files_scanned": scanner.scanned_files if scanner else 0,
            "files_with_issues": len(set(i.filepath for i in sorted_issues)),
        }

        # Group issues by file
        issues_by_file = {}
        for issue in sorted_issues:
            issues_by_file.setdefault(issue.filepath, []).append(issue)

        # Build HTML
        html_parts = [
            self._html_header(),
            self._html_css(),
            self._html_body_open(stats),
            self._html_summary(stats),
            self._html_chart(stats),
            self._html_issues(issues_by_file),
            self._html_footer(),
        ]

        return "\n".join(html_parts)

    def _html_header(self) -> str:
        """Generate HTML document header."""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AICodeGuard - Scan Report</title>"""

    def _html_css(self) -> str:
        """Generate embedded CSS styles."""
        return """
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: #f5f7fa;
            color: #2d3748;
            line-height: 1.6;
            padding: 20px;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        .header {
            background: linear-gradient(135deg, #1a365d 0%, #2b6cb0 100%);
            color: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 24px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .header h1 { font-size: 28px; margin-bottom: 8px; }
        .header .version { opacity: 0.8; font-size: 14px; }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }
        .summary-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            text-align: center;
            border-left: 4px solid #cbd5e0;
        }
        .summary-card.total { border-left-color: #4a5568; }
        .summary-card.errors { border-left-color: #e53e3e; }
        .summary-card.warnings { border-left-color: #dd6b20; }
        .summary-card.info { border-left-color: #3182ce; }
        .summary-card .number { font-size: 36px; font-weight: 700; }
        .summary-card.total .number { color: #4a5568; }
        .summary-card.errors .number { color: #e53e3e; }
        .summary-card.warnings .number { color: #dd6b20; }
        .summary-card.info .number { color: #3182ce; }
        .summary-card .label { font-size: 14px; color: #718096; margin-top: 4px; }
        .chart-section {
            background: white;
            padding: 24px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            margin-bottom: 24px;
        }
        .chart-section h2 { font-size: 18px; margin-bottom: 16px; color: #2d3748; }
        .bar-chart { display: flex; flex-direction: column; gap: 12px; }
        .bar-row { display: flex; align-items: center; gap: 12px; }
        .bar-label { width: 80px; font-size: 14px; text-align: right; color: #4a5568; }
        .bar-track { flex: 1; height: 28px; background: #edf2f7; border-radius: 14px; overflow: hidden; }
        .bar-fill {
            height: 100%;
            border-radius: 14px;
            transition: width 0.3s ease;
            display: flex;
            align-items: center;
            padding-left: 12px;
            font-size: 13px;
            font-weight: 600;
            color: white;
            min-width: 40px;
        }
        .bar-fill.error { background: linear-gradient(90deg, #fc8181, #e53e3e); }
        .bar-fill.warning { background: linear-gradient(90deg, #f6ad55, #dd6b20); }
        .bar-fill.info { background: linear-gradient(90deg, #63b3ed, #3182ce); }
        .issues-section {
            background: white;
            padding: 24px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }
        .issues-section h2 { font-size: 18px; margin-bottom: 16px; color: #2d3748; }
        .file-group { margin-bottom: 24px; }
        .file-group:last-child { margin-bottom: 0; }
        .file-header {
            background: #edf2f7;
            padding: 10px 16px;
            border-radius: 8px;
            font-family: 'SFMono-Regular', Consolas, monospace;
            font-size: 14px;
            color: #2d3748;
            margin-bottom: 8px;
            font-weight: 600;
        }
        .issue-row {
            display: grid;
            grid-template-columns: 60px 80px 80px 1fr;
            gap: 12px;
            padding: 10px 16px;
            border-bottom: 1px solid #edf2f7;
            font-size: 14px;
            align-items: start;
        }
        .issue-row:hover { background: #f7fafc; }
        .issue-row:last-child { border-bottom: none; }
        .badge {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
        }
        .badge.error { background: #fed7d7; color: #c53030; }
        .badge.warning { background: #feebc8; color: #c05621; }
        .badge.info { background: #bee3f8; color: #2b6cb0; }
        .issue-location {
            font-family: 'SFMono-Regular', Consolas, monospace;
            color: #718096;
            font-size: 13px;
        }
        .issue-rule {
            font-family: 'SFMono-Regular', Consolas, monospace;
            color: #2b6cb0;
            font-size: 13px;
        }
        .issue-message { color: #4a5568; }
        .issue-snippet {
            font-family: 'SFMono-Regular', Consolas, monospace;
            background: #f7fafc;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            color: #718096;
            margin-top: 4px;
            grid-column: 1 / -1;
            overflow-x: auto;
        }
        .footer {
            text-align: center;
            padding: 20px;
            color: #a0aec0;
            font-size: 13px;
            margin-top: 24px;
        }
        .no-issues {
            text-align: center;
            padding: 60px 20px;
            color: #48bb78;
            font-size: 18px;
        }
        .no-issues .icon { font-size: 48px; margin-bottom: 16px; }
    </style>
</head>"""

    def _html_body_open(self, stats: dict) -> str:
        """Generate the opening body tag and container."""
        return """
<body>
    <div class="container">
        <div class="header">
            <h1>AICodeGuard Scan Report</h1>
            <span class="version">v1.0.0 - AI-Generated Code Quality Detection Engine</span>
        </div>"""

    def _html_summary(self, stats: dict) -> str:
        """Generate the summary cards section."""
        return f"""
        <div class="summary-grid">
            <div class="summary-card total">
                <div class="number">{stats['total']}</div>
                <div class="label">Total Issues</div>
            </div>
            <div class="summary-card errors">
                <div class="number">{stats['errors']}</div>
                <div class="label">Errors</div>
            </div>
            <div class="summary-card warnings">
                <div class="number">{stats['warnings']}</div>
                <div class="label">Warnings</div>
            </div>
            <div class="summary-card info">
                <div class="number">{stats['info']}</div>
                <div class="label">Info</div>
            </div>
        </div>
        <div class="summary-grid" style="margin-top:-8px">
            <div class="summary-card">
                <div class="number" style="font-size:24px;color:#4a5568">{stats['files_scanned']}</div>
                <div class="label">Files Scanned</div>
            </div>
            <div class="summary-card">
                <div class="number" style="font-size:24px;color:#4a5568">{stats['files_with_issues']}</div>
                <div class="label">Files with Issues</div>
            </div>
        </div>"""

    def _html_chart(self, stats: dict) -> str:
        """Generate the severity distribution bar chart."""
        total = max(stats["total"], 1)

        def bar_width(count):
            return max(int((count / total) * 100), 5) if count > 0 else 0

        return f"""
        <div class="chart-section">
            <h2>Severity Distribution</h2>
            <div class="bar-chart">
                <div class="bar-row">
                    <span class="bar-label">Errors</span>
                    <div class="bar-track">
                        <div class="bar-fill error" style="width:{bar_width(stats['errors'])}%">
                            {stats['errors']}
                        </div>
                    </div>
                </div>
                <div class="bar-row">
                    <span class="bar-label">Warnings</span>
                    <div class="bar-track">
                        <div class="bar-fill warning" style="width:{bar_width(stats['warnings'])}%">
                            {stats['warnings']}
                        </div>
                    </div>
                </div>
                <div class="bar-row">
                    <span class="bar-label">Info</span>
                    <div class="bar-track">
                        <div class="bar-fill info" style="width:{bar_width(stats['info'])}%">
                            {stats['info']}
                        </div>
                    </div>
                </div>
            </div>
        </div>"""

    def _html_issues(self, issues_by_file: dict) -> str:
        """Generate the issues list grouped by file."""
        if not issues_by_file:
            return """
        <div class="issues-section">
            <div class="no-issues">
                <div class="icon">&#10003;</div>
                No issues found! Your code looks clean.
            </div>
        </div>"""

        html = ['<div class="issues-section"><h2>Issues</h2>']

        for filepath, file_issues in issues_by_file.items():
            html.append('<div class="file-group">')
            html.append(f'<div class="file-header">{self._escape(filepath)}</div>')

            for issue in file_issues:
                html.append('<div class="issue-row">')
                html.append(f'<span><span class="badge {issue.severity}">{issue.severity}</span></span>')
                html.append(f'<span class="issue-location">{issue.line}:{issue.column}</span>')
                html.append(f'<span class="issue-rule">{issue.rule_id}</span>')
                html.append(f'<span class="issue-message">{self._escape(issue.message)}</span>')
                if issue.snippet:
                    html.append(f'<div class="issue-snippet">{self._escape(issue.snippet)}</div>')
                html.append('</div>')

            html.append('</div>')

        html.append('</div>')
        return "\n".join(html)

    def _html_footer(self) -> str:
        """Generate the page footer."""
        return """
        <div class="footer">
            Generated by AICodeGuard v1.0.0
        </div>
    </div>
</body>
</html>"""

    def _escape(self, text: str) -> str:
        """Escape HTML special characters.

        Args:
            text: Raw text to escape.

        Returns:
            HTML-safe string.
        """
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )
