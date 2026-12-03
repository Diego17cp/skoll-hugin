from skoll_hugin.schemas.dataset import (
    DatasetRecord,
    SUPPORTED_ENTITIES,
    SUPPORTED_INTENTS,
    SUPPORTED_LOCALES,
)

def validate_record(record: DatasetRecord) -> list[str]:
    errors: list[str] = []

    if not record.text.strip():
        errors.append("Text cannot be empty.")

    if record.localeTag not in SUPPORTED_LOCALES:
        errors.append(f"Unsupported localeTag: {record.localeTag}")

    if record.intent not in SUPPORTED_INTENTS:
        errors.append(f"Unsupported intent: {record.intent}")

    if record.intent == "UNKNOWN" and record.entities:
        errors.append("UNKNOWN records cannot contain transaction entities.")

    spans = sorted(record.entities, key=lambda entity: entity.start)

    previous_end = 0

    for entity in spans:
        if entity.type not in SUPPORTED_ENTITIES:
            errors.append(f"Unsupported entity type: {entity.type}")
            continue

        if not entity.value:
            errors.append(f"Entity {entity.type} cannot be empty.")

        if entity.start < 0 or entity.end > len(record.text):
            errors.append(f"Entity {entity.type} has invalid boundaries.")
            continue

        if entity.start >= entity.end:
            errors.append(f"Entity {entity.type} has an invalid span.")

        actual_value = record.text[entity.start:entity.end]

        if actual_value != entity.value:
            errors.append(
                f"Entity {entity.type} value does not match its text span."
            )

        if entity.start < previous_end:
            errors.append("Entity spans cannot overlap.")

        previous_end = max(previous_end, entity.end)

    return errors
