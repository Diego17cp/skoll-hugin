
# SKÖLL HUGIN — Annotation Guidelines

Version: 1.0
Dataset schema: 3

## 1. General principles

- Each record represents one complete user utterance.
- An utterance may contain zero, one, or multiple operations.
- Each operation has exactly one intent.
- Entities are annotated globally, relative to the complete utterance.
- Entity references connect operations with their entities.
- Entity IDs are unique within each record.

## 2. Operation intents

Supported intents:

- CREATE_EXPENSE
- CREATE_INCOME
- CREATE_TRANSFER
- UNKNOWN

Incomplete operations must retain their recognizable intent.

Use UNKNOWN when a relevant operation cannot be classified
with sufficient confidence.

Use an empty operations list for utterances without a relevant
transaction operation.

## 3. Entity annotation

All entity spans use:

- Unicode code-point offsets.
- Zero-based indexing.
- Inclusive start.
- Exclusive end.

The annotated value must match the original text exactly.

Do not normalize values during annotation.

## 4. Entity sharing

An entity may be associated with multiple operations when
the linguistic context clearly applies to all of them.

Shareable entities:

- date
- account
- sourceAccount
- destinationAccount
- incomeGroup

Non-shareable entities:

- amount
- description

Never infer shared context based only on proximity.

## 5. Operation association

Each entity must belong to at least one operation.

An operation may reference entities outside its own text span
when those entities express shared context.

An entity may not be duplicated to represent the same
textual mention across multiple operations.

## 6. Incomplete operations

Do not invent missing amounts, descriptions, accounts, dates,
or income groups.

Incomplete operations are valid training examples.

## 7. Description policy

Capture the complete transaction concept, including relevant
product, service, or establishment details.

Exclude amount, account, and date information.

## 8. Negative examples

Use an empty operations list for unrelated utterances.

Use UNKNOWN operations for relevant but unclassifiable
transaction requests.

UNKNOWN operations may contain recognizable entities.
