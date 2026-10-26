import tempfile
import unittest
from pathlib import Path

from experiment_insight.service import ExperimentService
from experiment_insight.store import ExperimentStore


class ExperimentServiceTests(unittest.TestCase):
    def test_import_and_analyze_csv(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            csv_path = root / "events.csv"
            csv_path.write_text(
                "participant_id,variant,converted\n"
                "a,control,0\n"
                "b,control,1\n"
                "c,treatment,1\n"
                "d,treatment,1\n",
                encoding="utf-8",
            )
            service = ExperimentService(ExperimentStore(root / "experiments.db"))
            self.assertEqual(service.import_csv("onboarding", csv_path), 4)
            result = service.analyze("onboarding", "control", "treatment")
            self.assertEqual(result.control.participants, 2)
            self.assertEqual(result.treatment.conversions, 2)

    def test_import_rejects_bad_schema(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            csv_path = root / "bad.csv"
            csv_path.write_text("user,group,outcome\na,a,1\n", encoding="utf-8")
            service = ExperimentService(ExperimentStore(root / "experiments.db"))
            with self.assertRaises(ValueError):
                service.import_csv("bad", csv_path)


if __name__ == "__main__":
    unittest.main()

