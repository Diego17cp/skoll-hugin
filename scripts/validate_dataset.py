import json
from pathlib import Path

from skoll_hugin.preprocessing.validation import validate_record
from skoll_hugin.schemas.dataset import (
    DatasetRecord,
    EntitySpan,
    OperationAnnotation,
)

ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT / "data" / "raw" / "dataset.jsonl"


def parse_record(payload: dict) -> DatasetRecord:
    entities = tuple(
        EntitySpan(**entity)
        for entity in payload["entities"]
    )
    operations = tuple(
        OperationAnnotation(
            intent=operation["intent"],
            start=operation["start"],
            end=operation["end"],
            entity_ids=tuple(operation["entity_ids"]),
        )
        for operation in payload["operations"]
    )
    return DatasetRecord(
        text=payload["text"],
        localeTag=payload["localeTag"],
        operations=operations,
        entities=entities,
    )


def main() -> None:
    total_records = 0
    valid_records = 0
    invalid_records = 0

    with DATASET_PATH.open("r", encoding="utf-8") as dataset_file:
        for line_number, line in enumerate(dataset_file, start=1):
            if not line.strip():
                continue

            total_records += 1

            try:
                payload = json.loads(line)
                record = parse_record(payload)
                errors = validate_record(record)

            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
                errors = [f"Invalid JSONL structure: {error}"]

            if errors:
                invalid_records += 1
                print(f"\nLine {line_number}: INVALID")

                for error in errors:
                    print(f"  - {error}")
            else:
                valid_records += 1

    print("\nDataset validation summary")
    print("--------------------------")
    print(f"Total records: {total_records}")
    print(f"Valid records: {valid_records}")
    print(f"Invalid records: {invalid_records}")


if __name__ == "__main__":
    main()