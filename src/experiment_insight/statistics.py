import math
from statistics import NormalDist

from .models import ExperimentResult, VariantSummary


def _validate_counts(participants: int, conversions: int) -> None:
    if participants <= 0:
        raise ValueError("participants must be greater than zero")
    if conversions < 0 or conversions > participants:
        raise ValueError("conversions must be between zero and participants")


def two_proportion_test(
    experiment: str,
    control_name: str,
    control_participants: int,
    control_conversions: int,
    treatment_name: str,
    treatment_participants: int,
    treatment_conversions: int,
    confidence_level: float = 0.95,
) -> ExperimentResult:
    """Compare two conversion rates with a two-sided z-test and Wald interval."""
    _validate_counts(control_participants, control_conversions)
    _validate_counts(treatment_participants, treatment_conversions)
    if not 0.5 < confidence_level < 1.0:
        raise ValueError("confidence_level must be between 0.5 and 1.0")

    control_rate = control_conversions / control_participants
    treatment_rate = treatment_conversions / treatment_participants
    difference = treatment_rate - control_rate
    relative_lift = difference / control_rate if control_rate else None

    pooled_rate = (control_conversions + treatment_conversions) / (
        control_participants + treatment_participants
    )
    pooled_se = math.sqrt(
        pooled_rate
        * (1 - pooled_rate)
        * (1 / control_participants + 1 / treatment_participants)
    )
    if pooled_se == 0:
        z_score = 0.0
        p_value = 1.0
    else:
        z_score = difference / pooled_se
        p_value = 2 * (1 - NormalDist().cdf(abs(z_score)))

    interval_se = math.sqrt(
        control_rate * (1 - control_rate) / control_participants
        + treatment_rate * (1 - treatment_rate) / treatment_participants
    )
    critical_value = NormalDist().inv_cdf(0.5 + confidence_level / 2)
    interval = (
        difference - critical_value * interval_se,
        difference + critical_value * interval_se,
    )
    alpha = 1 - confidence_level
    significant = p_value < alpha

    if significant and difference > 0:
        recommendation = "Ship treatment: statistically significant positive lift."
    elif significant:
        recommendation = "Keep control: treatment caused a statistically significant decline."
    else:
        recommendation = "Continue experiment: evidence is not yet statistically significant."

    return ExperimentResult(
        experiment=experiment,
        control=VariantSummary(
            name=control_name,
            participants=control_participants,
            conversions=control_conversions,
            conversion_rate=control_rate,
        ),
        treatment=VariantSummary(
            name=treatment_name,
            participants=treatment_participants,
            conversions=treatment_conversions,
            conversion_rate=treatment_rate,
        ),
        absolute_lift=difference,
        relative_lift=relative_lift,
        z_score=z_score,
        p_value=max(0.0, min(1.0, p_value)),
        confidence_level=confidence_level,
        difference_confidence_interval=interval,
        significant=significant,
        recommendation=recommendation,
    )

