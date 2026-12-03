from skoll_hugin.schemas.dataset import (
    SUPPORTED_ENTITIES,
    SUPPORTED_INTENTS,
    SUPPORTED_LOCALES,
    DatasetRecord,
)

ALLOWED_ENTITIES_BY_INTENT = {
    "CREATE_EXPENSE": {
        "amount",
        "description",
        "date",
        "account",
        "incomeGroup",
    },
    "CREATE_INCOME": {
        "amount",
        "description",
        "date",
        "account",
    },
    "CREATE_TRANSFER": {
        "amount",
        "description",
        "date",
        "sourceAccount",
        "destinationAccount",
    },
    "UNKNOWN": SUPPORTED_ENTITIES,
}


def validate_record(record: DatasetRecord) -> list[str]:
    errors: list[str] = []

    if not record.text.strip():
        errors.append("Text cannot be empty.")

    if record.localeTag not in SUPPORTED_LOCALES:
        errors.append(f"Unsupported locale: {record.localeTag}")

    operations = sorted(record.operations, key=lambda operation: operation.start)
    previous_operation_end = 0

    for operation_index, operation in enumerate(operations):
        prefix = f"Operation {operation_index}"
        if operation.intent not in SUPPORTED_INTENTS:
            errors.append(
                f"{prefix} has unsupported intent: {operation.intent}"
            )
            continue
        if operation.start < 0 or operation.end > len(record.text):
            errors.append(f"{prefix} has invalid boundaries.")
            continue
        if operation.start >= operation.end:
            errors.append(f"{prefix} has an invalid span.")
            continue
        if not record.text[operation.start:operation.end].strip():
            errors.append(f"{prefix} cannot contain only whitespace.")
            continue
        if operation.start < previous_operation_end:
            errors.append("Operation spans cannot overlap.")
        previous_operation_end = max(
            previous_operation_end,
            operation.end,
        )

        allowed_entities = ALLOWED_ENTITIES_BY_INTENT[operation.intent]
        entities = sorted(operation.entities, key=lambda entity: entity.start)

        previous_entity_end = operation.start
        seen_entity_types: set[str] = set()

        for entity_index, entity in enumerate(entities):
            entity_prefix = f"{prefix}, entity {entity_index}"

            if entity.type not in SUPPORTED_ENTITIES:
                errors.append(
                    f"{entity_prefix} has unsupported type: {entity.type}"
                )
                continue

            if entity.type not in allowed_entities:
                errors.append(
                    f"{entity_prefix} type {entity.type} "
                    f"is not allowed for {operation.intent}."
                )

            if entity.type in seen_entity_types:
                errors.append(
                    f"{prefix} contains duplicated entity type: {entity.type}"
                )

            seen_entity_types.add(entity.type)

            if not entity.value:
                errors.append(f"{entity_prefix} cannot be empty.")

            if (
                entity.start < operation.start
                or entity.end > operation.end
                or entity.start < 0
                or entity.end > len(record.text)
            ):
                errors.append(
                    f"{entity_prefix} is outside its operation boundaries."
                )
                continue

            if entity.start >= entity.end:
                errors.append(f"{entity_prefix} has an invalid span.")
                continue

            actual_value = record.text[entity.start:entity.end]

            if actual_value != entity.value:
                errors.append(
                    f"{entity_prefix} value does not match its text span."
                )

            if entity.start < previous_entity_end:
                errors.append(
                    f"{prefix} contains overlapping entity spans."
                )

            previous_entity_end = max(
                previous_entity_end,
                entity.end,
            )

    return errors
