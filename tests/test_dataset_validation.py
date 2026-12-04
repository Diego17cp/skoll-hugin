from skoll_hugin.preprocessing.validation import validate_record
from skoll_hugin.schemas.dataset import (
    DatasetRecord,
    EntitySpan,
    OperationAnnotation,
)


def test_shared_entity_can_belong_to_multiple_operations():
    record = DatasetRecord(
        text="Gasté 20 en café y 15 en pan desde BCP",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=16,
                entity_ids=("e1", "e2", "e4"),
            ),
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=19,
                end=28,
                entity_ids=("e3", "e4"),
            ),
        ),
        entities=(
            EntitySpan("e1", "amount", "20", 6, 8),
            EntitySpan("e2", "description", "café", 12, 16),
            EntitySpan("e3", "amount", "15", 19, 21),
            EntitySpan("e4", "account", "BCP", 35, 38),
        ),
    )

    assert validate_record(record) == []


def test_operation_cannot_reference_unknown_entity():
    record = DatasetRecord(
        text="Gasté 20 soles",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=14,
                entity_ids=("missing",),
            ),
        ),
        entities=(),
    )

    assert any(
        "references unknown entity" in error
        for error in validate_record(record)
    )


def test_entity_must_belong_to_an_operation():
    record = DatasetRecord(
        text="Gasté 20 soles",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=14,
                entity_ids=(),
            ),
        ),
        entities=(
            EntitySpan("e1", "amount", "20", 6, 8),
        ),
    )

    assert any(
        "not associated with any operation" in error
        for error in validate_record(record)
    )


def test_amount_cannot_be_shared():
    record = DatasetRecord(
        text="Gasté 20 en café y 15 en pan",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=16,
                entity_ids=("e1", "e2"),
            ),
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=19,
                end=28,
                entity_ids=("e1", "e3"),
            ),
        ),
        entities=(
            EntitySpan("e1", "amount", "20", 6, 8),
            EntitySpan("e2", "description", "café", 12, 16),
            EntitySpan("e3", "description", "pan", 25, 28),
        ),
    )

    assert any(
        "cannot be shared across operations" in error
        for error in validate_record(record)
    )


def test_description_cannot_be_shared():
    record = DatasetRecord(
        text="Gasté 20 en café y 15 en pan",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=16,
                entity_ids=("e1", "e2"),
            ),
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=19,
                end=28,
                entity_ids=("e3", "e2"),
            ),
        ),
        entities=(
            EntitySpan("e1", "amount", "20", 6, 8),
            EntitySpan("e2", "description", "café", 12, 16),
            EntitySpan("e3", "amount", "15", 19, 21),
        ),
    )

    assert any(
        "cannot be shared across operations" in error
        for error in validate_record(record)
    )


def test_date_can_be_shared():
    record = DatasetRecord(
        text="Ayer gasté 20 en café y 15 en pan",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=5,
                end=21,
                entity_ids=("e1", "e2", "e3"),
            ),
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=24,
                end=33,
                entity_ids=("e4", "e5", "e3"),
            ),
        ),
        entities=(
            EntitySpan("e1", "amount", "20", 11, 13),
            EntitySpan("e2", "description", "café", 17, 21),
            EntitySpan("e3", "date", "Ayer", 0, 4),
            EntitySpan("e4", "amount", "15", 24, 26),
            EntitySpan("e5", "description", "pan", 30, 33),
        ),
    )

    assert validate_record(record) == []


def test_operation_cannot_reference_same_entity_twice():
    record = DatasetRecord(
        text="Gasté 20 soles",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=14,
                entity_ids=("e1", "e1"),
            ),
        ),
        entities=(
            EntitySpan("e1", "amount", "20", 6, 8),
        ),
    )

    assert any(
        "references the same entity more than once" in error
        for error in validate_record(record)
    )

def test_non_shared_entity_must_be_inside_operation_span():
    record = DatasetRecord(
        text="Gasté 20 en café",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=5,
                entity_ids=("e1",),
            ),
        ),
        entities=(
            EntitySpan("e1", "amount", "20", 6, 8),
        ),
    )

    assert any(
        "outside its operation span" in error
        for error in validate_record(record)
    )