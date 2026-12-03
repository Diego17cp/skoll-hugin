from dataclasses import dataclass
from typing import Literal

Intent = Literal[
    "CREATE_EXPENSE",
    "CREATE_INCOME",
    "CREATE_TRANSFER",
    "UNKNOWN"
]

EntityType = Literal[
    "amount",
    "description",
    "date",
    "account",
    "sourceAccount",
    "destinationAccount",
    "incomeGroup",
]

SUPPORTED_LOCALES = {"es", "en"}

SUPPORTED_INTENTS = {
    "CREATE_EXPENSE",
    "CREATE_INCOME",
    "CREATE_TRANSFER",
    "UNKNOWN"
}

SUPPORTED_ENTITIES = {
    "amount",
    "description",
    "date",
    "account",
    "sourceAccount",
    "destinationAccount",
    "incomeGroup",
}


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

@dataclass(frozen=True)
class EntitySpan:
    id: str
    type: EntityType
    value: str
    start: int
    end: int

@dataclass(frozen=True)
class OperationAnnotation:
    intent: Intent
    start: int
    end: int
    entity_ids: tuple[str, ...]

@dataclass(frozen=True)
class DatasetRecord:
    text: str
    localeTag: str
    operations: tuple[OperationAnnotation, ...]
    entities: tuple[EntitySpan, ...]