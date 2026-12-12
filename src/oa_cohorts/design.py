"""Public catalogue of choices for authoring cohort and indicator definitions."""

from .core.enums import (
    INDICATOR_POLICIES,
    WINDOW_POLICIES,
    DescribedEnum,
    IndicatorGrain,
    MatchingScope,
    ResultDateSource,
    RuleCombination,
    RuleMatcher,
    RuleTarget,
    RuleTemporality,
    ThresholdDirection,
    WindowPickStrategy,
)

_AUTHORING_ENUMS: tuple[type[DescribedEnum], ...] = (
    IndicatorGrain,
    RuleTarget,
    RuleTemporality,
    RuleMatcher,
    RuleCombination,
    ThresholdDirection,
    WindowPickStrategy,
    ResultDateSource,
)


def design_vocabulary() -> dict[str, list[dict[str, str]]]:
    """Return JSON-ready entries with the name, value and description of each choice.

    Groups are keyed by enum name or policy field name. The catalogue describes
    configuration choices, including reserved targets. Date roles without a
    binding on the selected measurable use its default event date.
    """
    groups = {
        **{choices.__name__: choices for choices in _AUTHORING_ENUMS},
        "matching_scope": MatchingScope,
        **WINDOW_POLICIES,
        **INDICATOR_POLICIES,
    }
    return {
        key: [
            {"name": member.name, "value": member.value, "description": member.description}
            for member in choices
        ]
        for key, choices in groups.items()
    }
