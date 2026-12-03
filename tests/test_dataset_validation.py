from skoll_hugin.preprocessing.validation import validate_record
from skoll_hugin.schemas.dataset import (
    DatasetRecord,
    EntitySpan,
    OperationAnnotation,
)


def test_valid_record_with_multiple_operations():
    text = (
        "Gasté 30 soles en comida desde BCP "
        "y recibí 1500 de sueldo en Interbank"
    )

    record = DatasetRecord(
        text=text,
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=34,
                entities=(
                    EntitySpan("amount", "30", 6, 8),
                    EntitySpan("description", "comida", 18, 24),
                    EntitySpan("account", "BCP", 31, 34),
                ),
            ),
            OperationAnnotation(
                intent="CREATE_INCOME",
                start=37,
                end=71,
                entities=(
                    EntitySpan("amount", "1500", 44, 48),
                    EntitySpan("description", "sueldo", 52, 58),
                    EntitySpan("account", "Interbank", 62, 71),
                ),
            ),
        ),
    )

    assert validate_record(record) == []


def test_unknown_operation_can_contain_entities():
    text = "¿Cuánto tengo en BCP?"

    record = DatasetRecord(
        text=text,
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="UNKNOWN",
                start=0,
                end=len(text),
                entities=(
                    EntitySpan("account", "BCP", 17, 20),
                ),
            ),
        ),
    )

    assert validate_record(record) == []


def test_record_without_operations_is_valid():
    record = DatasetRecord(
        text="What is the weather tomorrow?",
        localeTag="en",
        operations=(),
    )

    assert validate_record(record) == []


def test_unsupported_locale():
    record = DatasetRecord(
        text="I spent 25",
        localeTag="fr",
        operations=(),
    )

    assert "Unsupported locale: fr" in validate_record(record)


def test_unsupported_intent():
    record = DatasetRecord(
        text="I borrowed 25",
        localeTag="en",
        operations=(
            OperationAnnotation(
                intent="CREATE_DEBT",
                start=0,
                end=13,
                entities=(),
            ),
        ),
    )

    assert any(
        "unsupported intent" in error
        for error in validate_record(record)
    )


def test_entity_value_must_match_text():
    record = DatasetRecord(
        text="Gasté 25 soles",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=14,
                entities=(
                    EntitySpan("amount", "30", 6, 8),
                ),
            ),
        ),
    )

    assert any(
        "does not match its text span" in error
        for error in validate_record(record)
    )


def test_entity_must_be_inside_operation():
    record = DatasetRecord(
        text="Gasté 25 soles",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=5,
                entities=(
                    EntitySpan("amount", "25", 6, 8),
                ),
            ),
        ),
    )

    assert any(
        "outside its operation boundaries" in error
        for error in validate_record(record)
    )


def test_operation_spans_cannot_overlap():
    record = DatasetRecord(
        text="Gasté 25 y recibí 50",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=12,
                entities=(),
            ),
            OperationAnnotation(
                intent="CREATE_INCOME",
                start=10,
                end=20,
                entities=(),
            ),
        ),
    )

    assert "Operation spans cannot overlap." in validate_record(record)


def test_entity_spans_cannot_overlap():
    record = DatasetRecord(
        text="Gasté 25 soles",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=14,
                entities=(
                    EntitySpan("amount", "25", 6, 8),
                    EntitySpan("description", "25 soles", 6, 14),
                ),
            ),
        ),
    )

    assert any(
        "overlapping entity spans" in error
        for error in validate_record(record)
    )


def test_entity_type_must_be_allowed_for_intent():
    record = DatasetRecord(
        text="Recibí 1500 de sueldo",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_INCOME",
                start=0,
                end=21,
                entities=(
                    EntitySpan("incomeGroup", "sueldo", 15, 21),
                ),
            ),
        ),
    )

    assert any(
        "is not allowed for CREATE_INCOME" in error
        for error in validate_record(record)
    )


def test_entity_type_cannot_be_duplicated():
    record = DatasetRecord(
        text="Gasté 25 y 30 soles",
        localeTag="es",
        operations=(
            OperationAnnotation(
                intent="CREATE_EXPENSE",
                start=0,
                end=19,
                entities=(
                    EntitySpan("amount", "25", 6, 8),
                    EntitySpan("amount", "30", 11, 13),
                ),
            ),
        ),
    )

    assert any(
        "duplicated entity type: amount" in error
        for error in validate_record(record)
    )
