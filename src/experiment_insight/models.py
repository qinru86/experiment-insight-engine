from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class VariantSummary:
    name: str
    participants: int
    conversions: int
    conversion_rate: float


@dataclass(frozen=True)
class ExperimentResult:
    experiment: str
    control: VariantSummary
    treatment: VariantSummary
    absolute_lift: float
    relative_lift: float | None
    z_score: float
    p_value: float
    confidence_level: float
    difference_confidence_interval: tuple[float, float]
    significant: bool
    recommendation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

