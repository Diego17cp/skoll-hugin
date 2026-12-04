
from skoll_hugin.schemas.dataset import (
    ALLOWED_ENTITIES_BY_INTENT,
    SUPPORTED_ENTITIES,
    SUPPORTED_INTENTS,
    SUPPORTED_LOCALES,
    DatasetRecord,
)

SHARED_ENTITY_TYPES = {
    "date",
    "account",
    "sourceAccount",
    "destinationAccount",
    "incomeGroup",
}



def validate_record(record: DatasetRecord) -> list[str]:
    errors: list[str] = []
    entity_usage: dict[str, int] = {}

    if not record.text.strip():
        errors.append("Text cannot be empty.")

    if record.localeTag not in SUPPORTED_LOCALES:
        errors.append(f"Unsupported locale: {record.localeTag}")

    entity_by_id = {}
    entity_spans = sorted(record.entities, key=lambda entity: entity.start)

    for entity in record.entities:
        if not entity.id:
            errors.append("Entity ID cannot be empty.")
            continue

        if entity.id in entity_by_id:
            errors.append(f"Duplicated entity ID: {entity.id}")
            continue

        entity_by_id[entity.id] = entity

    previous_entity_end = 0

    for entity in entity_spans:
        prefix = f"Entity {entity.id}"

        if entity.type not in SUPPORTED_ENTITIES:
            errors.append(f"{prefix} has unsupported type: {entity.type}")
            continue

        if not entity.value:
            errors.append(f"{prefix} cannot be empty.")

        if entity.start < 0 or entity.end > len(record.text):
            errors.append(f"{prefix} has invalid boundaries.")
            continue

        if entity.start >= entity.end:
            errors.append(f"{prefix} has an invalid span.")
            continue

        actual_value = record.text[entity.start:entity.end]

        if actual_value != entity.value:
            errors.append(
                f"{prefix} value does not match its text span."
            )

        if entity.start < previous_entity_end:
            errors.append("Entity spans cannot overlap.")

        previous_entity_end = max(previous_entity_end, entity.end)

    operations = sorted(
        enumerate(record.operations),
        key=lambda item: item[1].start,
    )

    previous_operation_end = 0
    referenced_entity_ids: set[str] = set()

    for operation_index, operation in operations:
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
        if operation.start < previous_operation_end:
            errors.append("Operation spans cannot overlap.")
        previous_operation_end = max(
            previous_operation_end,
            operation.end,
        )

        seen_entity_types: set[str] = set()
        allowed_types = ALLOWED_ENTITIES_BY_INTENT[operation.intent]
        seen_entity_ids = set()

        for entity_id in operation.entity_ids:
            if entity_id in seen_entity_ids:
                errors.append(
                    f"Operation {operation_index} references the same "
                    f"entity more than once: {entity_id}."
                )
                continue
            seen_entity_ids.add(entity_id)

            if entity_id not in entity_by_id:
                errors.append(
                    f"{prefix} references unknown entity: {entity_id}"
                )
                continue

            entity = entity_by_id[entity_id]
            referenced_entity_ids.add(entity_id)
            entity_usage[entity_id] = entity_usage.get(entity_id, 0) + 1

            if entity.type not in SHARED_ENTITY_TYPES and (entity.start < operation.start or entity.end > operation.end):
                errors.append(
                    f"{prefix} references entity {entity_id} "
                    "outside its operation span."
                )

            if entity.type not in allowed_types:
                errors.append(
                    f"{prefix} cannot use entity type {entity.type}."
                )

            if entity.type in seen_entity_types:
                errors.append(
                    f"{prefix} contains duplicated entity type: {entity.type}"
                )

            seen_entity_types.add(entity.type)


    for entity in record.entities:
        if entity.id not in referenced_entity_ids:
            errors.append(
                f"Entity {entity.id} is not associated with any operation."
            )

    for entity_id, usage_count in entity_usage.items():
        entity = entity_by_id[entity_id]

        if usage_count > 1 and entity.type not in SHARED_ENTITY_TYPES:
            errors.append(
                f"Entity {entity_id} of type {entity.type} "
                "cannot be shared across operations."
            )
    return errors
