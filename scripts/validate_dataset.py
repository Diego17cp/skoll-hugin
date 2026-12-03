import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from skoll_hugin.schemas.dataset import DatasetRecord, EntitySpan
from skoll_hugin.preprocessing.validation import validate_record

def load_record(data: dict) -> DatasetRecord:
    return DatasetRecord(
        text=data["text"],
        localeTag=data["localeTag"],
        intent=data["intent"],
        entities=tuple(
            EntitySpan(
                type=entity["type"],
                value=entity["value"],
                start=entity["start"],
                end=entity["end"],
            )
            for entity in data.get("entities", [])
        ),
    )

def main() -> int:
    dataset_path = ROOT / "data" / "raw" / "dataset.jsonl"

    if not dataset_path.exists():
        print(f"Dataset not found: {dataset_path}")
        return 1

    total = 0
    invalid = 0

    with dataset_path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            total += 1

            try:
                record = load_record(json.loads(line))
                errors = validate_record(record)
            except (json.JSONDecodeError, KeyError, TypeError) as error:
                errors = [f"Invalid record structure: {error}"]

            if errors:
                invalid += 1
                for error in errors:
                    print(f"[Line {line_number}] {error}")

    print()
    print(f"Total records: {total}")
    print(f"Invlaid records: {invalid}")
    print(f"Valid records: {total - invalid}")

    return 1 if invalid else 0


if __name__ == "__main__":
    raise SystemExit(main())