"""
Rule registry for AICodeGuard.

Manages registration and retrieval of all detection rules.
"""

from .base import Rule
from .python_rules import PYTHON_RULES
from .js_rules import JAVASCRIPT_RULES
from .ts_rules import TYPESCRIPT_RULES
from .go_rules import GO_RULES
from .rust_rules import RUST_RULES


# Language to rules mapping
LANGUAGE_RULES = {
    "python": PYTHON_RULES,
    "javascript": JAVASCRIPT_RULES,
    "typescript": TYPESCRIPT_RULES,
    "go": GO_RULES,
    "rust": RUST_RULES,
}

# All rules flattened
ALL_RULES = []
for rules in LANGUAGE_RULES.values():
    ALL_RULES.extend(rules)


def get_rules(language: str = None, severity: str = None) -> list[Rule]:
    """Get rules filtered by language and/or severity.

    Args:
        language: Language name to filter by (e.g., 'python').
                  If None, returns rules for all languages.
        severity: Severity level to filter by ('error', 'warning', 'info').
                  If None, returns rules of all severities.

    Returns:
        List of Rule objects matching the criteria.
    """
    if language:
        rules = LANGUAGE_RULES.get(language, [])
    else:
        rules = ALL_RULES

    if severity:
        severity = severity.lower()
        rules = [r for r in rules if r.severity == severity]

    return rules


def get_rule_by_id(rule_id: str) -> Rule | None:
    """Get a specific rule by its ID.

    Args:
        rule_id: Rule identifier (e.g., 'PY001').

    Returns:
        Rule object or None if not found.
    """
    for rule in ALL_RULES:
        if rule.id == rule_id:
            return rule
    return None


def get_languages() -> list[str]:
    """Get list of supported languages.

    Returns:
        List of supported language names.
    """
    return sorted(LANGUAGE_RULES.keys())


def get_rule_count() -> dict[str, int]:
    """Get count of rules per language.

    Returns:
        Dictionary mapping language names to rule counts.
    """
    return {lang: len(rules) for lang, rules in LANGUAGE_RULES.items()}


def get_total_rule_count() -> int:
    """Get total number of rules across all languages.

    Returns:
        Total rule count.
    """
    return len(ALL_RULES)
