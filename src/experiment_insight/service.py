import csv
from pathlib import Path

from .models import ExperimentResult
from .statistics import two_proportion_test
from .store import ExperimentStore


class ExperimentService:
    REQUIRED_COLUMNS = {"participant_id", "variant", "converted"}

    def __init__(self, store: ExperimentStore) -> None:
        self.store = store
        self.store.initialize()

    def import_csv(self, experiment: str, csv_path: str | Path) -> int:
        events: list[tuple[str, str, int]] = []
        with Path(csv_path).open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames or not self.REQUIRED_COLUMNS.issubset(reader.fieldnames):
                raise ValueError(
                    "CSV must contain participant_id, variant, and converted columns"
                )
            for line_number, row in enumerate(reader, start=2):
                participant_id = (row["participant_id"] or "").strip()
                variant = (row["variant"] or "").strip()
                converted_text = (row["converted"] or "").strip()
                if not participant_id or not variant:
                    raise ValueError(f"missing participant or variant on line {line_number}")
                if converted_text not in {"0", "1"}:
                    raise ValueError(f"converted must be 0 or 1 on line {line_number}")
                events.append((participant_id, variant, int(converted_text)))
        if not events:
            raise ValueError("CSV contains no experiment events")
        return self.store.replace_events(experiment, events)

    def analyze(
        self,
        experiment: str,
        control_variant: str,
        treatment_variant: str,
        confidence_level: float = 0.95,
    ) -> ExperimentResult:
        summary = self.store.summarize(experiment)
        missing = [
            variant
            for variant in (control_variant, treatment_variant)
            if variant not in summary
        ]
        if missing:
            raise ValueError(f"missing variant data: {', '.join(missing)}")
        control_participants, control_conversions = summary[control_variant]
        treatment_participants, treatment_conversions = summary[treatment_variant]
        return two_proportion_test(
            experiment=experiment,
            control_name=control_variant,
            control_participants=control_participants,
            control_conversions=control_conversions,
            treatment_name=treatment_variant,
            treatment_participants=treatment_participants,
            treatment_conversions=treatment_conversions,
            confidence_level=confidence_level,
        )

