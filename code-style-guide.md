# Code and comment style guide

English | [中文](code-style-guide.zh.md)

This guide helps reviewers quickly understand code changes and assess their correctness. It covers code readability, naming, code expressions, formatting, and comments. Each project decides its architecture, implementation strategy, testing, and workflows.

## 1. Principles

This guide uses the same requirement levels as [section 2.1 of the technical writing guide](document-style-guide.md).

- **MUST** means required. **MUST NOT** means prohibited.
- **SHOULD** means follow by default. **SHOULD NOT** means avoid by default. Both allow exceptions for good reasons.
- **MAY** means optional.

Rule IDs are stable. Never reuse the ID of a deleted rule.

`CODE-001` When requirements conflict, you MUST follow the user's explicit instructions for the current task first, then established project conventions, then this guide.

`CODE-002` You MUST limit your review to new or changed content. You SHOULD NOT reformat entire files for consistency.

`CODE-003` You MUST preserve the syntax of code, commands, paths, URLs, identifiers, and tool directives.

`CODE-004` When editing only comments, you MUST NOT change executable behavior.

## 2. Code readability principles

`READ-001` You SHOULD prioritize reducing the mental effort it takes to understand the code.

`READ-002` You SHOULD use simple solutions for simple problems.

`READ-003` You SHOULD NOT judge simplicity by line count.

`READ-004` You SHOULD keep the core business logic together so readers can follow it from top to bottom.

`READ-005` The steps within a function SHOULD stay at roughly the same level of abstraction.

`READ-006` You SHOULD use the main function to express the business flow and extract complex implementation details into separate functions.

`READ-007` You SHOULD avoid unnecessary function calls and jumps between files.

`READ-008` You SHOULD avoid excessive abstraction, encapsulation, and design complexity.

`READ-009` You SHOULD NOT add extension points for requirements that do not yet exist.

`READ-010` You MAY keep a little duplication if removing it would require a complex abstraction.

`READ-011` Variable and function names SHOULD be concise and convey their business meaning accurately.

`READ-012` If readers have to mentally trace the code to understand its purpose, you SHOULD first try renaming variables, expressing the algorithm more clearly, or extracting a function.

`READ-013` Comments SHOULD explain why you chose an approach.

`READ-014` You MUST keep necessary error handling and safety checks.

`READ-015` When several implementations are correct, you SHOULD prefer the easiest one to understand.

**Extracting a shipping rule** (`READ-006`)

**Less clear** The shipping conditions interrupt the calculation of the order total.

```python
def calculate_total(order):
    subtotal = sum(item.price * item.quantity for item in order.items)
    if order.is_express:
        shipping = 12
    elif order.is_member or subtotal >= 100:
        shipping = 0
    else:
        shipping = 6
    return subtotal + shipping
```

**Clearer** Readers can see that the order total is the subtotal plus shipping. The shipping function shows that the express rate takes priority over free shipping.

```python
def calculate_total(order):
    subtotal = sum(item.price * item.quantity for item in order.items)
    return subtotal + calculate_shipping(order, subtotal)


def calculate_shipping(order, subtotal):
    if order.is_express:
        return 12
    if order.is_member or subtotal >= 100:
        return 0
    return 6
```

**Keeping a little duplication** (`READ-008`, `READ-010`)

In both examples, `items` is a list of order lines.

**Less clear** To share the summation logic, the helper has to look up attributes by name.

```python
def sum_by_field(items, field):
    return sum(getattr(item, field) * item.quantity for item in items)


subtotal = sum_by_field(items, "price")
total_weight = sum_by_field(items, "weight")
```

**Clearer** The formulas show how the quantity multiplies the unit price and the unit weight in each calculation.

```python
subtotal = sum(item.price * item.quantity for item in items)
total_weight = sum(item.weight * item.quantity for item in items)
```

## 3. Naming

### 3.1 Choosing words

`NAME-001` Readers SHOULD understand a name's purpose from its use without inspecting the implementation. When brevity and readability conflict, favor readability.

`NAME-002` You SHOULD use familiar English words in full. Avoid obscure terms, invented abbreviations, and unnecessary jargon.

`NAME-003` Function and method names SHOULD use a verb followed by its object. For a method that hashes content, `calculateContentHash()` is clearer than `digest()`.

`NAME-004` Variable names SHOULD describe the data they hold. A boolean name SHOULD state the condition that makes it true. For example, `hasOutdatedRecords` indicates that at least one record is out of date.

**Naming a boolean** (`NAME-004`)

**Less clear** The name leaves readers guessing whether the stock check passed.

```python
stock_check = available_quantity >= requested_quantity
```

**Clearer** The name states when the value is true.

```python
has_enough_stock = available_quantity >= requested_quantity
```

### 3.2 Naming conventions

`NAME-005` You MUST follow the project's existing naming conventions. Where the project has none, you SHOULD choose a style such as `snake_case`, `camelCase`, or `PascalCase` according to the language, identifier type, and visibility.

| Language | Local variable example | Function or method example |
| --- | --- | --- |
| Python and Rust | `content_hash` | `calculate_content_hash()` |
| Java, Kotlin, JavaScript, and TypeScript | `contentHash` | `calculateContentHash()` |
| C# | `contentHash` | `CalculateContentHash()` |
| Go | `contentHash` | `calculateContentHash()` when unexported, `CalculateContentHash()` when exported |

`NAME-006` You SHOULD follow language conventions for classes, structs, interfaces, enums, and constants. For example, Python uses `PascalCase` for classes and `SCREAMING_SNAKE_CASE` for constants.

`NAME-007` You MUST preserve fixed field names in third-party interfaces. Map them to local names with serialization aliases, annotations, or adapters.

## 4. Code expressions

`EXPR-001` You SHOULD prefer ordinary loops and clear branches. Avoid clever shorthand, nested expressions, complex call chains, and unnecessary type aliases.

`EXPR-002` You SHOULD use idiomatic nullable types such as Python's `X | None` and TypeScript's `X | null`. Avoid layers of wrappers.

`EXPR-003` You MUST preserve language and framework requirements for validation, serialization, asynchronous calls, and documentation generation.

`EXPR-004` You SHOULD prefer direct, affirmative expressions. Avoid unnecessary double negatives and implicit conversions.

**Returning early** (`EXPR-001`)

**Less clear** The refund amount is buried inside two conditions.

```python
def calculate_refund(order):
    if order.is_paid:
        if not order.has_shipped:
            return order.total
    return 0
```

**Clearer** The first branch handles both cases where no refund is due. The last line gives the refund amount.

```python
def calculate_refund(order):
    if not order.is_paid or order.has_shipped:
        return 0
    return order.total
```

## 5. Formatting

`FMT-001` You MUST follow existing formatters, static checks, indentation, line endings, import order, and line length conventions. You MUST NOT add or replace tools unless asked to do so.

`FMT-002` Local edits SHOULD match nearby code. Keep the style consistent within each block or expression.

## 6. Comments and docstrings

`CMT-001` You MUST use the language the user specifies for this task. Otherwise, you MUST follow the project's language convention. If neither specifies a language, you MUST use Chinese in Chinese-language projects.

`CMT-002` Chinese prose in comments and docstrings MUST follow the wording and typography rules in the [technical writing guide](document-style-guide.md). Preserve project syntax for parameter names, types, defaults, and exception names.

`CMT-003` Comments SHOULD be brief and precise. Explain constraints, trade-offs, or consequences that reviewers cannot easily infer from the code.

`CMT-004` Field descriptions in data models SHOULD cover purpose, defaults, and constraints. Service documentation SHOULD describe parameters, return values, and exceptions.

`CMT-005` When refactoring, you MUST preserve accurate parameter descriptions. When behavior changes, you MUST update all affected comments and docstrings in the same change.

`CMT-006` Comments MUST use valid syntax for the language and documentation tools. Typography changes MUST NOT break syntax required by generators, formatters, or type checkers.

`CMT-007` You SHOULD NOT add comments that merely describe obvious code. You MUST NOT leave obsolete explanations in place.

`CMT-008` When the flow is hard to scan, you SHOULD first improve names, simplify branches, or split functions by responsibility. Add a comment next to the relevant code only if reviewers still need context to judge correctness.

**Explaining a batch limit** (`CMT-003`, `CMT-007`)

**Less clear** The comment repeats the assignment.

```python
# 每批提交 50 笔订单。
BATCH_SIZE = 50
```

**Clearer** The comment explains who sets the limit and what happens if the batch exceeds it.

```python
# 超过物流接口的单次上限时，整批订单都会提交失败。
BATCH_SIZE = 50
```

## 7. Final review

- Can reviewers quickly identify the main flow and key conditions from the code?
- What information relevant to the review would be lost if an internal comment were removed?
- Does the change follow the code and comment conventions? Is exempt content intact?
- For comment-only edits, is executable behavior unchanged?
