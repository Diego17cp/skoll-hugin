
from skoll_hugin.schemas.dataset import DatasetRecord, EntitySpan
from skoll_hugin.preprocessing.validation import validate_record


def test_valid_expense_record():
    record = DatasetRecord(
        text="Gasté 25 soles en almuerzo desde BCP",
        localeTag="es",
        intent="CREATE_EXPENSE",
        entities=(
            EntitySpan("amount", "25", 6, 8),
            EntitySpan("description", "almuerzo", 18, 26),
            EntitySpan("account", "BCP", 33, 36),
        ),
    )

    assert validate_record(record) == []


def test_valid_unknown_record():
    record = DatasetRecord(
        text="¿Cuánto dinero tengo?",
        localeTag="es",
        intent="UNKNOWN",
        entities=(),
    )

    assert validate_record(record) == []


def test_rejects_unsupported_locale():
    record = DatasetRecord(
        text="I spent 25",
        localeTag="fr",
        intent="CREATE_EXPENSE",
        entities=(),
    )

    errors = validate_record(record)

    assert any("Unsupported locale" in error for error in errors)


def test_rejects_entity_with_wrong_value():
    record = DatasetRecord(
        text="Gasté 25 soles",
        localeTag="es",
        intent="CREATE_EXPENSE",
        entities=(
            EntitySpan("amount", "30", 6, 8),
        ),
    )

    errors = validate_record(record)

    assert any("does not match" in error for error in errors)


def test_rejects_overlapping_entities():
    record = DatasetRecord(
        text="Gasté 25 soles",
        localeTag="es",
        intent="CREATE_EXPENSE",
        entities=(
            EntitySpan("amount", "25", 6, 8),
            EntitySpan("description", "25 soles", 6, 14),
        ),
    )

    errors = validate_record(record)

    assert any("overlap" in error for error in errors)


def test_unknown_cannot_have_entities():
    record = DatasetRecord(
        text="¿Cuánto dinero tengo?",
        localeTag="es",
        intent="UNKNOWN",
        entities=(
            EntitySpan("amount", "100", 0, 3),
        ),
    )

    errors = validate_record(record)

    assert any("UNKNOWN" in error for error in errors)


def test_unknown_intent_can_contain_entities():
    text = "Gasté 25 soles"

    record = DatasetRecord(
        text=text,
        localeTag="es",
        intent="UNKNOWN",
        entities=(
            EntitySpan(
                type="amount",
                value="25",
                start=6,
                end=8,
            ),
        ),
    )

    assert validate_record(record) == []
