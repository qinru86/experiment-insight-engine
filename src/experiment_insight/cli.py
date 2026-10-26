import argparse
import json
from pathlib import Path

from .service import ExperimentService
from .store import ExperimentStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="experiment-insight",
        description="Import and analyze two-variant product experiments.",
    )
    parser.add_argument("--database", default="experiments.db")
    subparsers = parser.add_subparsers(dest="command", required=True)

    import_parser = subparsers.add_parser("import", help="Import event data from CSV")
    import_parser.add_argument("experiment")
    import_parser.add_argument("csv_path", type=Path)

    analyze_parser = subparsers.add_parser("analyze", help="Analyze an experiment")
    analyze_parser.add_argument("experiment")
    analyze_parser.add_argument("--control", default="control")
    analyze_parser.add_argument("--treatment", default="treatment")
    analyze_parser.add_argument("--confidence", type=float, default=0.95)
    analyze_parser.add_argument("--output", type=Path)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    service = ExperimentService(ExperimentStore(args.database))
    if args.command == "import":
        count = service.import_csv(args.experiment, args.csv_path)
        print(f"Imported {count} events for {args.experiment}.")
        return

    result = service.analyze(
        args.experiment,
        control_variant=args.control,
        treatment_variant=args.treatment,
        confidence_level=args.confidence,
    )
    rendered = json.dumps(result.to_dict(), indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
        print(f"Report written to {args.output}.")
    else:
        print(rendered)

