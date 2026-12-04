# SKÖLL HUGIN — Corpus Development Plan

**Project:** SKÖLL HUGIN DialCash  
**Dataset schema:** 3  
**Plan version:** 1.0  
**Languages:** Spanish (`es`) and English (`en`)  
**Status:** Planning

---

## 1. Objective

Build a multilingual financial Natural Language Understanding dataset for SKÖLL HUGIN.

The dataset must teach the model to:

- Identify supported financial transaction intents.
- Extract transaction entities.
- Recognize multiple operations in a single utterance.
- Associate shared context with the correct operations.
- Preserve recognizable information in incomplete or unclassifiable requests.
- Distinguish supported transactions from unrelated or unsupported requests.
- Handle natural language, colloquial expressions and imperfect speech-to-text transcripts.

The dataset must represent natural user language rather than artificially generated sentence patterns.

## 2. Supported intents

| Intent | Description |
|---|---|
| `CREATE_EXPENSE` | Register an expense |
| `CREATE_INCOME` | Register an income |
| `CREATE_TRANSFER` | Transfer money between accounts |
| `UNKNOWN` | Relevant but unsupported, unclassifiable or non-transactional financial request |

An utterance may contain zero, one or multiple operations.

An operation must retain its recognizable intent even when some entities are missing.

An utterance unrelated to the supported financial domain must use an empty `operations` list.

## 3. Target dataset size

Initial target: 300 examples per intent and language.

| Intent | Spanish | English |
|---|---:|---:|
| `CREATE_EXPENSE` | 300 | 300 |
| `CREATE_INCOME` | 300 | 300 |
| `CREATE_TRANSFER` | 300 | 300 |
| `UNKNOWN` | 300 | 300 |
| **Nominal total** | **1,200** | **1,200** |

The initial target is 2,400 intent-coverage examples across both languages.

These are coverage targets, not a requirement to generate artificial examples to reach a number.

### Counting policy

Maintain two separate metrics:

1. Unique utterance records.
2. Utterances containing each supported intent.

A multi-operation utterance may contribute to more than one intent-coverage count.

Do not count operations as independent utterances.

Track the actual number of unique records separately from the intent-coverage totals.

## 4. Language coverage

Spanish and English must be developed and evaluated independently.

Do not assume that translating a Spanish expression produces a natural English expression.

### Spanish coverage

Include:

- Neutral Spanish.
- Natural conversational Spanish.
- Peruvian expressions and colloquialisms.
- Common banking terminology.
- Informal ways of expressing amounts and transactions.
- Variations in word order.

Examples of expressions to investigate:

- Me depositaron.
- Me cayó el sueldo.
- Me pagaron.
- Me compré.
- Se me fueron 30 soles.
- Pagué con BCP.
- Pasé plata de BCP a Yape.
- Cargué el gasto al bono.
- Me transfirieron.

### English coverage

Include:

- Neutral conversational English.
- Informal financial expressions.
- Banking terminology.
- Different ways of expressing amounts and accounts.
- Variations in word order.

Examples:

- I got paid.
- They deposited my salary.
- I got charged.
- I spent some money.
- Move money from BCP to Yape.
- I paid using my debit account.
- Charge it to my bonus.

These examples are starting points, not automatic intent-labeling rules.

## 5. Intent diversity

Each intent must contain multiple linguistic structures.

### CREATE_EXPENSE

Cover:

- Direct expense statements.
- Purchases.
- Payments.
- Charges.
- Informal spending expressions.
- Expenses associated with an income group.
- Expenses with and without an account.
- Expenses with relative or explicit dates.
- Incomplete expenses.
- Multiple expenses in one utterance.

### CREATE_INCOME

Cover:

- Salary payments.
- Freelance income.
- Bonuses.
- Debt repayments.
- Deposits.
- Received transfers when expressed as income.
- Informal ways of describing received money.
- Incomplete income requests.
- Multiple income operations in one utterance.

### CREATE_TRANSFER

Cover:

- Explicit transfers.
- Moving money between accounts.
- Sending money.
- Different source and destination expressions.
- Incomplete transfers.
- Transfers with explicit amounts.
- Multiple transfers in one utterance.

### UNKNOWN

Cover:

- Financial balance queries.
- Expense and income statistics queries.
- Unsupported financial operations.
- Ambiguous requests.
- General conversation.
- Unrelated requests.
- Financial questions that do not request transaction registration.

Preserve recognizable entities when applicable.

Do not use `UNKNOWN` merely because a supported operation is incomplete.

## 6. Multiple operations

Include utterances containing:

- Two or more expenses.
- Two or more incomes.
- Two or more transfers.
- Expense and income combinations.
- Income and transfer combinations.
- Expense and transfer combinations.
- Three-operation combinations where natural.

Initial target: approximately 20% of transactional utterances should contain multiple operations.

This percentage is a coverage target, not a strict rule for every individual intent bucket.

Multi-operation examples must test:

- Correct operation boundaries.
- Correct intent assignment.
- Correct entity association.
- Shared context.
- Different context for different operations.
- Missing entities in one operation without corrupting another.

## 7. Entity coverage

Every supported entity type must appear in realistic contexts.

| Entity | Coverage |
|---|---|
| `amount` | Integers, decimals, currency expressions, omitted values |
| `description` | Purchases, services, establishments, reasons and complete transaction concepts |
| `date` | Relative dates, explicit dates and omitted dates |
| `account` | Account names and contextual references |
| `sourceAccount` | Transfer origin |
| `destinationAccount` | Transfer destination |
| `incomeGroup` | Salary, bonuses, freelance income and other tracked income groups |

Do not invent missing entities.

Descriptions must capture the complete transaction concept while excluding amount, account and date information.

## 8. Shared entity coverage

Include examples where the following entities are shared across multiple operations:

- `date`
- `account`
- `sourceAccount`
- `destinationAccount`
- `incomeGroup`

Only share an entity when the linguistic context clearly supports it.

The following entities must not be shared:

- `amount`
- `description`

Include examples where:

- One date applies to multiple expenses.
- One account applies to multiple expenses.
- Different accounts apply to different expenses.
- Context applies to some operations but not others.
- Similar expressions appear close together but do not share meaning.

## 9. Incomplete and ambiguous examples

Include operations with missing:

- Amount.
- Description.
- Account.
- Source account.
- Destination account.
- Date.
- Income group.

Keep recognizable supported intents.

Use `UNKNOWN` when the request cannot be classified reliably within the supported transaction operations.

Do not force an interpretation when the utterance is genuinely ambiguous.

## 10. Speech-to-text robustness

Include realistic transcription variations:

- Missing punctuation.
- Capitalization differences.
- Minor transcription errors.
- Spoken numbers.
- Filler words.
- Repetitions.
- Informal pronunciation represented in text.
- Disfluencies and self-corrections.

Do not generate arbitrary spelling corruption.

The examples must resemble plausible outputs from the Android speech recognition engine.

## 11. Negative examples

Include unrelated requests and conversations to prevent the model from classifying every utterance as a transaction.

Examples:

- Greetings.
- Weather questions.
- General knowledge questions.
- Casual conversation.
- Requests unrelated to personal finances.

Also include financial requests outside the supported transaction scope.

Distinguish unrelated utterances with no operations from relevant but unsupported requests represented with `UNKNOWN` operations.

## 12. Dataset organization

Source annotation files:

```text
data/
├── raw/
│   ├── es/
│   │   ├── expenses.jsonl
│   │   ├── incomes.jsonl
│   │   ├── transfers.jsonl
│   │   └── unknown.jsonl
│   └── en/
│       ├── expenses.jsonl
│       ├── incomes.jsonl
│       ├── transfers.jsonl
│       └── unknown.jsonl
├── processed/
└── splits/
```

The source files must use the existing schema version 3.

A consolidation process will combine the source files into the complete dataset used by validation and training.

## 13. Quality requirements

Every example must:

- Use a supported locale.
- Follow schema version 3.
- Have correct Unicode code-point offsets.
- Preserve the exact original text in entity spans.
- Use valid entity references.
- Respect entity sharing restrictions.
- Have semantically correct operation boundaries.
- Avoid duplicated or near-duplicated examples.
- Represent a plausible user utterance.

Passing structural validation does not guarantee semantic correctness.

Examples must also undergo manual annotation review.

## 14. Dataset splitting

Do not split the dataset randomly without considering linguistic similarity.

Group paraphrases and closely related examples before splitting.

Avoid placing near-identical utterances in both training and evaluation datasets.

Evaluate Spanish and English separately.

The final split proportions will be decided after corpus collection and quality review.

## 15. Development stages

1. Complete the corpus plan.
2. Build the Spanish expense pilot.
3. Review annotations and linguistic diversity.
4. Build the remaining Spanish intent groups.
5. Repeat the process for English.
6. Review multi-operation and shared-context coverage.
7. Consolidate and validate the complete dataset.
8. Detect duplicates and annotation inconsistencies.
9. Create leakage-resistant train, validation and test splits.
10. Evaluate model feasibility and architecture.

**Important:** reaching the target number of examples is not a substitute for dataset quality. Training must only begin after annotation quality, coverage and evaluation strategy have been reviewed.

### Description
- A description may represent a product, service, activity, or merchant.
- Merchant-only descriptions are valid when explicitly mentioned.
- Do not infer products or services from a merchant name.
- Descriptions may be absent in incomplete transactions.

### Account
- Cash is represented as an account.
- Explicit mentions such as "efectivo" must be annotated as account.
- Do not infer an account when none is mentioned.

### Incomplete transactions
- A recognizable transaction intent does not require all entities.
- "Me salió 30" is CREATE_EXPENSE with an amount entity.
- Missing descriptions, accounts, and dates must not be fabricated.