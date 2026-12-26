# Code and comment style guide

English | [中文](code-style-guide.zh.md)

This guide helps the code owner (Owner) understand a change and check it against the business requirements. It covers code readability, naming, code expressions, formatting, and comments. Each project decides its architecture, implementation strategy, testing, and workflows.

## 1. Principles

This guide uses the same requirement levels as [section 2.1 of the technical writing guide](document-style-guide.md).

- **MUST** means required. **MUST NOT** means prohibited.
- **SHOULD** means follow by default. **SHOULD NOT** means avoid by default. Both allow exceptions for good reasons.
- **MAY** means optional.

Rule IDs are stable. Never reuse the ID of a deleted rule.

`CODE-001` When requirements conflict, you MUST follow the user's explicit instructions for the current task first, then established project conventions, then this guide.

`READ-001` Once correctness, safety, and project requirements are met, you MUST prioritize reducing the mental effort the Owner spends reading and reviewing the code. When readability recommendations conflict, prefer the form that lets the Owner check business conditions and outcomes directly.

`CODE-002` You MUST limit style checks to new or changed content. To verify correctness, you SHOULD inspect relevant callers, implementations, and documentation as needed.

`CODE-003` You MUST preserve the syntax of code, commands, paths, URLs, identifiers, and tool directives.

`CODE-004` When editing only comments, you MUST NOT change executable behavior.

`CODE-005` For a localized requirement, you SHOULD limit edits to the affected code and documentation. You SHOULD NOT include unrelated refactoring, renames, file moves, or wholesale reformatting in the same change.

## 2. Code readability principles

`READ-002` You SHOULD use simple solutions for simple problems.

`READ-003` You SHOULD NOT judge simplicity by line count.

`READ-004` You SHOULD keep the core business logic together so readers can follow it from top to bottom.

`READ-005` Steps within a function SHOULD stay at roughly the same level of abstraction. When uniformity would break up a simple business flow, keep the flow together.

`READ-006` The function responsible for a business operation SHOULD show its main steps. Consider extracting a function when complex details obscure those steps or several callers must apply the same business rule.

`READ-007` You SHOULD avoid unnecessary function calls and jumps between files.

`READ-008` You SHOULD introduce an abstraction only when it makes the behavior easier to understand or keeps a shared rule consistent. If readers still need to open a helper to understand the purpose of a call, reconsider its name or whether to keep it.

`READ-009` You SHOULD NOT add extension points for requirements that do not yet exist.

`READ-010` You MAY keep a little duplication if removing it would require a complex abstraction.

`READ-011` Variable and function names SHOULD convey their business meaning accurately. Shorten a name only if the meaning stays clear.

`READ-012` If readers have to mentally trace the code to understand its purpose, you SHOULD first try renaming variables, expressing the algorithm more clearly, or extracting a function.

`READ-013` Comments SHOULD explain why you chose an approach.

`READ-014` You MUST keep necessary error handling and safety checks.

`READ-015` When comparing correct implementations, you SHOULD trace the same business case through each. Prefer the one that requires fewer deductions, less state to remember, and fewer jumps between definitions.

`READ-016` You SHOULD define local variables close to their first use and keep each variable's meaning consistent throughout its lifetime.

`READ-017` Calls that write data, change state, or contact an external service SHOULD make those effects apparent at the call site.

`READ-018` Failure paths SHOULD show which operations have already taken effect, whether processing continues, and what state remains after failure.

**Where to calculate shipping** (`READ-005`, `READ-006`)

Express shipping always costs 12 yuan. Standard shipping is free for members or for orders with a subtotal of at least 100 yuan. Otherwise, it costs 6 yuan.

**Checkout only** Keeping the short calculation inline lets the Owner check the shipping priority and the order total together.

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

**Order preview and checkout** The preview shows just the shipping fee. Checkout needs the order total. Both use `calculate_shipping()`, so the Owner can verify the threshold and the express exception in one place.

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

`NAME-003` A call SHOULD make the action and its object clear. A verb followed by its object works well for a function such as `cancel_order(order)`. When the receiver identifies the object, `order.cancel()` is enough.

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

`EXPR-001` You SHOULD choose the form that expresses the operation directly. Use an idiom such as `sum(item.price * item.quantity for item in items)` for a simple total. A loop with clear branches can make per-item checks and early exits easier to follow. Avoid deeply nested expressions, complex call chains, and unnecessary type aliases.

`EXPR-002` You SHOULD use idiomatic nullable types such as Python's `X | None` and TypeScript's `X | null`. Avoid layers of wrappers.

`EXPR-003` You MUST preserve language and framework requirements for validation, serialization, asynchronous calls, and documentation generation.

`EXPR-004` Conditions SHOULD express the business rule directly. Avoid unnecessary implicit conversions. When an affirmative expression has the same meaning, you MUST NOT combine a negative name with another negation. For example, use `is_available` in place of `not is_not_available`.

`EXPR-005` You MAY return early to handle invalid input or an exceptional case. You SHOULD NOT invert the main business condition just to return early.

**Checking refund eligibility** (`EXPR-004`, `EXPR-005`)

In this example, a paid order that has yet to ship qualifies for a full refund. All other orders receive zero.

**Less clear** The condition describes the cases that receive zero. The Owner has to invert it to verify who qualifies.

```python
def calculate_refund(order):
    if not order.is_paid or order.has_shipped:
        return 0
    return order.total
```

**Clearer** The condition states both eligibility requirements next to the full refund amount.

```python
def calculate_refund(order):
    if order.is_paid and not order.has_shipped:
        return order.total
    return 0
```

**Tracking the effect of a submission** (`READ-017`, `READ-018`)

Assume the carrier always responds and local updates succeed. The carrier returns `True` when it accepts the batch and `False` when it rejects it. Only acceptance changes the local batch status.

**Less clear** The Owner has to inspect both methods to find out which sends the orders and which changes the local status.

```python
def process_batch(batch, carrier):
    result = carrier.process(batch.orders)
    if result:
        batch.update()
    return result
```

**Clearer** The calls show the order of operations. If the carrier rejects the batch, the function returns `False` and the local status stays unchanged.

```python
def submit_batch(batch, carrier):
    accepted = carrier.submit_orders(batch.orders)
    if accepted:
        batch.mark_submitted()
    return accepted
```

## 5. Formatting

`FMT-001` You MUST follow existing formatters, static checks, indentation, line endings, import order, and line length conventions. You MUST NOT add or replace tools unless asked to do so.

`FMT-002` Local edits SHOULD match nearby code. Keep the style consistent within each block or expression.

## 6. Comments and docstrings

`CMT-001` You MUST use the language the user specifies for this task. Otherwise, you MUST follow the project's language convention. If neither specifies a language, you MUST use Chinese in Chinese-language projects.

`CMT-002` Chinese prose in comments and docstrings MUST follow the wording and typography rules in the [technical writing guide](document-style-guide.md). Preserve project syntax for parameter names, types, defaults, and exception names.

`CMT-003` Comments SHOULD be brief and precise. Explain constraints, trade-offs, or consequences that reviewers cannot easily infer from the code.

`CMT-004` Field descriptions SHOULD explain the business purpose, defaults, and constraints that readers cannot infer from the declaration. Service documentation SHOULD explain what parameters and return values mean and when exceptions occur. Include details that callers need when reading the documentation on its own.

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

Review the change from the Owner's perspective. Check that the change follows project conventions and preserves exempt content. For comment-only edits, verify that executable behavior is unchanged.

| Topic | Review question |
| --- | --- |
| Intent | What business requirement does this change implement? |
| Main flow | Can the Owner follow the main steps from top to bottom? |
| Conditions | Can the Owner check business conditions, boundaries, and exceptions directly? |
| Naming | Do names reveal their purpose at the point of use? |
| Context | Where does the Owner have to jump between definitions or remember intermediate state? |
| Abstraction | Which details can the Owner skip because of this helper? Which shared rule does it keep consistent? |
| Side effects | Which calls write data, change state, or contact external services? |
| Failure | If a step fails, what has already taken effect, what runs next, and what state remains? |
| Comments | What would the Owner miss if an internal comment were removed? |
| Scope | Does the change include unrelated edits that the Owner would have to review? |
