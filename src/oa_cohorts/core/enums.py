import enum
from typing import Self


class DescribedEnum(str, enum.Enum):
    """A string-valued choice with authoring guidance attached to each member."""

    description: str

    def __new__(cls, value: str, description: str) -> Self:
        member = str.__new__(cls, value)
        member._value_ = value
        member.description = description
        return member

    @classmethod
    def values(cls) -> tuple[str, ...]:
        return tuple(member.value for member in cls)


class IndicatorGrain(DescribedEnum):
    episode = "episode", "Count each eligible cancer episode."
    patient = "patient", "Evaluate each cancer separately, then count each patient once if any cancer is eligible."


class RuleMatcher(DescribedEnum):
    substring = "substring", "Search the target's text field for the rule concept's code, ignoring case."
    exact = "exact", "Match the target value exactly to the rule's concept_id."
    hierarchy = "hierarchy", "Match a concept or any of its descendants."
    absence = "absence", "Match rows whose target field is NULL."
    presence = "presence", "Match rows with any non-NULL value in the target field."
    hierarchyexclusion = "hierarchyexclusion", "Exclude a concept and all of its descendants."
    scalar = (
        "scalar",
        "Compare the field selected by threshold_comparator. Use concept_id 0 for threshold-only matching.",
    )
    phenotype = "phenotype", "Match any concept in the selected phenotype."
    predicate = "predicate", "Match the target's boolean predicate. Use concept_id 0 for false or 1 for true."
    obs_context = (
        "obs_context",
        (
            "Match the observation question concept on the same row as its coded answer. "
            "Use exactly one context rule, only with obs_value_concept."
        ),
    )


class RuleTemporality(DescribedEnum):
    """Requested event dates. Unbound roles use the target's default event date."""

    dt_any = "dt_any", "Use the target's default event date."

    # Diagnosis-related anchors
    dt_current_start = "dt_current_start", "Request the diagnosis episode start, including on tx_concurrent."
    dt_stage = "dt_stage", "Request the staging date."
    dt_mets = "dt_mets", "Request the date metastatic disease was recorded."

    # Treatment anchors
    dt_treatment_start = "dt_treatment_start", "Request the treatment start date."
    dt_treatment_end = (
        "dt_treatment_end",
        "Use the treatment end on intent_rt and intent_concurrent_rt, or the default event date on other shipped targets.",
    )
    dt_concurrent = "dt_concurrent", "On tx_concurrent, use the first RT exposure of the earliest qualifying course."
    dt_treat = "dt_treat", "Request the treatment event date."
    dt_rad = "dt_rad", "Request the radiotherapy start date."
    dt_surg = "dt_surg", "Request the surgery date."

    # Observation / measurement anchors
    dt_obs = "dt_obs", "Request the observation date."
    dt_proc_start = "dt_proc_start", "Request the procedure start date."
    dt_meas = "dt_meas", "Request the measurement date."
    dt_consult = (
        "dt_consult",
        "Request the consultation date. On referral_to_specialist_window, this uses the initial GP referral date.",
    )

    # Person anchors
    dt_death = "dt_death", "Request the date of death."

    # Numerator / denominator semantics
    dt_numerator = "dt_numerator", "Reserved numerator date role. Shipped targets use their default event date."
    dt_denominator = "dt_denominator", "Reserved denominator date role. Shipped targets use their default event date."

    dt_visit = "dt_visit", "Request the visit start date."


class RuleTarget(DescribedEnum):
    # Diagnosis-related
    dx_any = "dx_any", "Match diagnoses on any disease episode, dated by the condition start."
    dx_primary = (
        "dx_primary",
        (
            "Match diagnoses linked to a top-level episode of care, including later rows on that episode. "
            "Return the episode start date. Use dx_any to include nested episodes."
        ),
    )
    dx_first_primary = "dx_first_primary", "Reserved for the earliest primary diagnosis per person."
    dx_mets = "dx_mets", "Metastatic disease linked to a diagnosis episode, dated by the metastatic disease event."
    dx_stage = "dx_stage", "Staging recorded for the diagnosis, including restaging."

    # Treatment-related
    tx_any = "tx_any", "Reserved for any treatment record."
    tx_first_line = "tx_first_line", "Reserved for first-line treatment."
    tx_current_episode = "tx_current_episode", "Treatment start and regimen count for the current diagnosis episode."
    tx_chemotherapy = "tx_chemotherapy", "Systemic therapy regimen number and label, dated by the regimen start."
    tx_radiotherapy = "tx_radiotherapy", "Radiotherapy course count and label, dated by the course start."
    tx_surgical = "tx_surgical", "Cancer-linked surgical procedures, dated by surgery time."
    tx_concurrent = (
        "tx_concurrent",
        (
            "Episode-level predicate for systemic therapy exposure starting during a radiotherapy course, "
            "including either boundary day. Defaults to the first RT exposure of the earliest qualifying course."
        ),
    )

    # Demographics / person
    demog_gender = "demog_gender", "Reserved for recorded gender."
    demog_death = (
        "demog_death",
        "OMOP death record linked to the person's cancers. Dates use death_datetime, falling back to death_date.",
    )
    demog_age_at_dx = (
        "demog_age_at_dx",
        (
            "Age in completed years at cancer episode start. With only a birth year, the year difference "
            "can read one year high. Use scalar with concept_id 0 and threshold_comparator demog_age_at_dx."
        ),
    )

    # Observation / procedure / measurement
    obs_value = (
        "obs_value",
        "Reserved for observation values. Use obs_value_concept for coded answers or obs_concept with scalar for numbers.",
    )
    obs_concept = "obs_concept", "Diagnosis-linked observation concept, with value_as_number for scalar rules."
    obs_value_concept = (
        "obs_value_concept",
        (
            "A diagnosis-linked observation's coded answer (value_as_concept_id). Supply one obs_context rule "
            "for the observation question and at least one rule for its answer."
        ),
    )
    proc_concept = "proc_concept", "The concept of a diagnosis-linked procedure."
    meas_concept = "meas_concept", "Diagnosis-linked measurement concept, with value_as_number for scalar rules."
    meas_value_num = "meas_value_num", "Reserved for numeric measurement values. Use meas_concept with a scalar rule."
    meas_value_concept = "meas_value_concept", "Match the coded answer of a diagnosis-linked measurement directly."

    # Windows / derived scalars
    tx_to_death_window = (
        "tx_to_death_window",
        (
            "Calendar days from the episode's latest surgery, systemic therapy or radiotherapy to death. "
            "The emitted date is the condition start."
        ),
    )
    dx_to_tx_window = (
        "dx_to_tx_window",
        (
            "Calendar days from the condition start to the earliest surgery, systemic therapy or radiotherapy. "
            "The emitted date is the condition start."
        ),
    )
    referral_to_tx_window = "referral_to_tx_window", "Reserved for days from referral to treatment."
    referral_to_specialist_window = (
        "referral_to_specialist_window",
        (
            "Days from the initial GP referral to first specialist contact, dated by the referral. "
            "Use a threshold-only scalar rule."
        ),
    )

    # Intent modifiers
    intent_rt = "intent_rt", "Radiotherapy episode intent. Episodes with conflicting intents are excluded."
    intent_sact = "intent_sact", "Systemic therapy episode intent. Episodes with conflicting intents are excluded."
    intent_concurrent_rt = (
        "intent_concurrent_rt",
        (
            "Intent for an RT course with systemic therapy exposure starting during the course. "
            "Courses with conflicting intents are excluded."
        ),
    )

    ev_visit = "ev_visit", "Filter diagnosis-linked visits by provider specialty, dated by visit start."


class ThresholdDirection(DescribedEnum):
    gt = ">", "Greater than the threshold."
    lt = "<", "Less than the threshold."
    eq = "=", "Equal to the threshold."
    neq = "!=", "Unequal to the threshold."


class RuleCombination(DescribedEnum):
    rule_or = "or", "Keep evidence from any matching child measure."
    rule_and = "and", "Require every child measure to match within the configured matching scope."
    rule_except = "except", "Keep first-child evidence unless another child matches within the configured scope."

    @property
    def label(self) -> str:
        return self.value.upper()


class ReportStatus(str, enum.Enum):
    st_current = 'current'
    st_draft = 'draft'
    st_historical = 'historical'


class WindowPickStrategy(DescribedEnum):
    any = "any", "Keep all qualifying candidates for each anchor."
    earliest = "earliest", "Keep the earliest qualifying candidate for each anchor."
    latest = "latest", "Keep the latest qualifying candidate for each anchor."
    closest = "closest", "Keep the candidate closest to each anchor within the window. Break ties by earlier date."


class ResultDateSource(DescribedEnum):
    anchor = "anchor", "Return the configured anchor date as the measure date."
    candidate = "candidate", "Return the configured candidate date as the measure date."
    greatest = "greatest", "Return the later of the configured anchor and candidate dates."
    least = "least", "Return the earlier of the configured anchor and candidate dates."


class MatchingScope(DescribedEnum):
    cancer = "cancer", "Match AND and EXCEPT child evidence within the same cancer."
    treatment = "treatment", "Match AND and EXCEPT evidence within the same cancer and non-null treatment opportunity."


class AnchorSelection(DescribedEnum):
    first = "first", "Use the earliest anchor by the configured ordering date."
    latest = "latest", "Use the latest anchor by the configured ordering date."
    all = "all", "Evaluate every anchor."


class EvidenceDateRole(DescribedEnum):
    measure = "measure", "Use the date returned by the measure."
    start = "start", "Use the recorded treatment opportunity start, where the evidence provides one."
    end = "end", "Use the recorded treatment opportunity end, where the evidence provides one."
    completion = "completion", "Use the date by which all required evidence was present."


class OpportunitySelection(DescribedEnum):
    any = (
        "any",
        (
            "Check any eligible opportunity when the numerator is denominator-relative. "
            "A whole-cohort denominator uses the earliest cohort date."
        ),
    )
    first = "first", "Evaluate only the earliest eligible denominator opportunity."


class NumeratorReference(DescribedEnum):
    cohort = "cohort", "Measure the numerator window relative to the earliest cohort date for the cancer."
    denominator = (
        "denominator",
        (
            "Measure the numerator window relative to the eligible denominator date. "
            "Numerator evidence carrying a treatment ID must match that opportunity."
        ),
    )


class PeriodDateSource(DescribedEnum):
    cohort = "cohort", "Group results by the cohort date."
    denominator = "denominator", "Group results by the earliest eligible denominator date."
    numerator = "numerator", "Use the matched numerator date. Without a dated numerator, the period date is missing."
    completion = (
        "completion",
        "Use the completion date of both matched criteria, or the denominator alone if no numerator matches.",
    )


class UndatedNumeratorPolicy(DescribedEnum):
    exclude = "exclude", "Exclude undated numerator evidence."
    presence = "presence", "Allow undated numerator evidence when the numerator window is unbounded."


WINDOW_POLICIES: dict[str, type[DescribedEnum]] = {
    "anchor_selection": AnchorSelection,
    "anchor_order_date_role": EvidenceDateRole,
    "anchor_date_role": EvidenceDateRole,
    "candidate_date_role": EvidenceDateRole,
}

INDICATOR_POLICIES: dict[str, type[DescribedEnum]] = {
    "opportunity_selection": OpportunitySelection,
    "numerator_reference": NumeratorReference,
    "period_date_source": PeriodDateSource,
    "undated_numerator_policy": UndatedNumeratorPolicy,
}
