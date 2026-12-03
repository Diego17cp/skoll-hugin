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

@dataclass(frozen=True)
class EntitySpan:
    type: EntityType
    value: str
    start: int
    end: int

@dataclass(frozen=True)
class OperationAnnotation:
    intent: Intent
    start: int
    end: int
    entities: tuple[EntitySpan, ...]

@dataclass(frozen=True)
class DatasetRecord:
    text: str
    localeTag: str
    operations: tuple[OperationAnnotation, ...]