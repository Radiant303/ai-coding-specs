# Code and comment style guide

English | [中文](code-style-guide.zh.md)

Help the code owner (Owner) verify changes. The project sets architecture, implementation strategy, testing, and workflow.

## 1. Principles

**MUST** means required, **MUST NOT** prohibited. **SHOULD** and **SHOULD NOT** mean follow or avoid by default unless justified. **MAY** means optional. Keep IDs stable. Never reuse retired IDs.

`CODE-001` In conflicts, you MUST follow explicit user instructions for this task first, then project conventions, then this guide.

`READ-001` Among correct, safe solutions that fit the project, you MUST prioritize ease of reading and review for the Owner. When advice conflicts, favor directly verifiable business conditions and outcomes.

`CODE-002` `[AUTO]` Style checks MUST report violations only in new or changed content.

Correctness checks SHOULD cover affected callers, implementations, and docs as needed.

`CODE-003` You MUST preserve syntax in code, commands, paths, URLs, identifiers, and tool directives.

`CODE-004` Comment-only edits MUST NOT change behavior. Check the diff for changes to statements or tool directives.

`CODE-005` Local tasks SHOULD change only relevant code and docs. You SHOULD NOT include unrelated refactors, renames, moves, or whole-file formatting.

`CODE-006` New or revised rules in this guide SHOULD state scope, risk, and how to detect violations by review or automation. For ambiguous cases, compare a violation and a valid solution for the same task. State any exceptions.

For every requirement a script can independently pass or fail, you MUST put `[AUTO]` in inline code immediately after the rule ID. The marker covers only that line. Leave requirements that need judgment in a separate, unmarked paragraph.

`CODE-007` Once the project language or stack is known, you SHOULD provide check scripts in `scripts/` at the project root and document the commands. When adopting or updating this guide, you MUST enforce all applicable marked requirements. Reuse existing checks and fill gaps with the project toolchain.

Check code on change and commit messages before committing. On failure, report the rule ID and location and exit with a nonzero status to block the change. Focus review on unmarked requirements. If the toolchain cannot run a check, explain why and verify it manually.

## 2. Readability

`READ-002` Simple tasks SHOULD use direct solutions. Question wrappers that only forward arguments without serving an interface or business need.

`READ-003` You SHOULD NOT measure simplicity by line count. Reconsider splits that scatter one decision across files.

`READ-004` Core logic SHOULD let readers trace an input through key decisions to the result from top to bottom.

`READ-005` Steps in a function SHOULD share an abstraction level. Move postal code parsing into address validation if it obscures checkout. Keep simple flows intact.

`READ-006` Business functions SHOULD show the main steps. Extract distracting details. Keep simple shipping logic inline for checkout alone. Consider sharing `calculate_shipping()` if previews need it too.

`READ-007` You SHOULD avoid needless calls and file jumps. Within the project layout, files often read or changed together SHOULD sit in the same or nearby directories.

`READ-008` Abstractions SHOULD clarify behavior or unify shared rules. If a helper’s purpose requires reading its body, consider renaming or inlining it.

`READ-009` You SHOULD NOT add speculative extension points. Identify the caller or confirmed need for each option or hook.

`READ-010` You MAY keep minor duplication to avoid complex abstractions. Two sums using `item.price` and `item.weight` are clearer than a helper using `getattr(item, field)`.

`READ-011` Variable and function names SHOULD retain business meaning. Where both totals appear, shortening `discounted_total` to `total` hides which amount includes the discount.

`READ-012` If intent requires mental tracing, you SHOULD first improve names, clarify the algorithm, or extract a function.

`READ-013` Comments SHOULD explain design intent that the code leaves unclear. See `CMT-003`.

`READ-014` You MUST retain necessary error handling and safety checks. For example, failed authorization must still block restricted operations.

`READ-015` You SHOULD trace one business case through each correct solution. Prefer fewer deductions, less state to remember, and fewer jumps between definitions.

`READ-016` Locals SHOULD stay near first use and keep one meaning. Name unit price and line total separately.

`READ-017` Call sites SHOULD reveal writes, state changes, and external calls. `carrier.submit_orders` signals a submission that `get_batch` would hide.

`READ-018` Failure paths SHOULD show what took effect, whether processing continues, and the resulting state.

The carrier returns `False` on rejection. Marking the batch before acceptance would record a failed submission as successful.

```python
accepted = carrier.submit_orders(batch.orders)
if accepted:
    batch.mark_submitted()
```

## 3. Naming

`NAME-001` Names SHOULD reveal purpose where used. Clarity comes first. Paths SHOULD reveal file responsibilities. For shipping fees, `checkout/shipping-fee.ts` is clearer than `checkout/utils.ts`.

`NAME-002` You SHOULD use familiar English words in full. Avoid obscure terms, invented abbreviations, and needless jargon.

`NAME-003` Calls SHOULD show action and object. For cancellation, prefer `cancel_order(order)` or `order.cancel()` to `process(order)`.

`NAME-004` Variable names SHOULD describe their data. Boolean names SHOULD say when the value is true. Prefer `has_enough_stock` to `stock_check`.

`NAME-005` `[AUTO]` Identifiers MUST pass the project's configured naming checks.

Names MUST follow other project conventions. Where unspecified, they SHOULD reflect language, identifier type, and visibility.

`NAME-006` Classes, structs, interfaces, enums, and constants SHOULD follow language conventions.

`NAME-007` You MUST preserve external field names fixed by third parties. Map them via aliases, annotations, or adapters. Check serialized names after local renames.

## 4. Expressions

### 4.1 Values and control flow

`EXPR-001` `[AUTO]` A ternary expression MUST NOT contain another ternary in its condition or either branch. Check the syntax tree, ignoring comments and string text.

You SHOULD express intent directly. Use idioms for sums, loops for per-item checks or early exits. Avoid deep nesting, complex chains, and needless type aliases.

Use ternaries for simple choices. For three shipping rates, use branches or a table. Preserve when each calculation runs.

`EXPR-002` Nullable types SHOULD follow language idioms. Avoid redundant wrappers. If omission keeps a value and `null` clears it, preserve the distinction.

`EXPR-003` You MUST preserve syntax required for validation, serialization, async calls, and doc generation. Check framework use before removing annotations.

`EXPR-004` Conditions SHOULD mirror business rules. Avoid needless implicit conversions. If `is_available` is equivalent, you MUST NOT use a double negative like `not is_not_available`.

`EXPR-005` You MAY return early for invalid input or exceptional cases. You SHOULD NOT invert the main rule just to exit early. For paid, unshipped orders, state eligibility for a full refund directly.

```python
def calculate_refund(order):
    if order.is_paid and not order.has_shipped:
        return order.total
    return 0
```

`EXPR-006` Business logic MUST NOT hardcode business data, environment settings, account IDs, secrets, or deployment paths. Prefer existing data sources and configuration. `SPECIAL_CUSTOMER_ID = 10086` still hardcodes a customer ID.

`EXPR-007` Business decisions MUST follow explicit requirements. You MUST NOT hardcode inputs, outputs, or branches just to pass a test, match a sample, or handle one case. Check another input under the same rule.

`EXPR-008` Nonobvious fixed values SHOULD use descriptive constants or enums. Reuse definitions first. You MAY use clear literals (zero in `quantity <= 0`), mathematical constants, and protocol values directly. Tests may use synthetic data. Naming business data never exempts it from `EXPR-006`.

`EXPR-009` Identify missing rules, configuration, or data. You MUST NOT invent defaults, results, or fallbacks. A missing shipping rate does not imply free shipping.

### 4.2 Regular expressions and validation

`EXPR-010` If another approach meets requirements and project constraints, you MUST NOT use a regular expression. Check comparisons, string methods, sets, separate conditions, and existing parsers first.

Use `url.startsWith('https://')` for a prefix and `allowedRegions.has(region)` for membership. A prefix alone cannot validate a URL.

`EXPR-011` For a regular expression, you MUST explain why alternatives fall short and encapsulate it in a constant or function named for its business purpose. Brevity or convenience alone is insufficient.

`EXPR-012` A pattern is complex if readers must trace it piece by piece. For complex patterns, you MUST explain the business criteria, give matches and nonmatches, and write unit tests for boundaries and likely false positives.

Assume the validator requires a regular expression. Order IDs have two uppercase English letters followed by six digits.

```javascript
import assert from 'node:assert/strict';

const ORDER_ID_PATTERN = /^[A-Z]{2}\d{6}$/;

assert.match('AB123456', ORDER_ID_PATTERN);
assert.doesNotMatch('ab123456', ORDER_ID_PATTERN);
assert.doesNotMatch('AB12345', ORDER_ID_PATTERN);
assert.doesNotMatch('AB1234567', ORDER_ID_PATTERN);
```

`EXPR-013` You MUST NOT encode complex business logic in one regular expression. Check independent rules separately. If the first two letters identify a region, validate the format, then check the region.

`EXPR-014` For email addresses, mobile numbers, national IDs, dates, URLs, IP addresses, and similar formats, you MUST prefer validators from the standard library, framework, or established project libraries. If one suffices, you MUST NOT duplicate it or write a custom regex. You SHOULD check business restrictions separately.

### 4.3 State and derived values

`STATE-001` Types and interfaces SHOULD exclude invalid states and argument combinations. Before creating objects or changing state, you MUST check constraints the type system cannot enforce, including allowed transitions.

If shipped orders require tracking numbers, making the field optional for all orders misses that constraint. Require it on the shipped order type.

`STATE-002` Each business fact SHOULD have one authoritative source. Prefer on-demand calculation. Stored derived values MUST have one owner to update or invalidate them when inputs change. Recalculate cart totals as items change. Keep the amount paid as a snapshot.

### 4.4 Module boundaries and interfaces

`API-001` Shared infrastructure, components, and utilities MUST NOT add workflow-specific branches, dependencies, or switches. Let the purchasing page select the supplier price column. The shared table needs no purchasing flag.

`API-002` At integration boundaries, you MUST validate inputs the business relies on. You SHOULD convert external fields, codes, units, and defaults to internal representations there and convert back on output. If a supplier uses `Y` for disabled and `N` for enabled, map them to a boolean `disabled`. Follow the contract for unknown codes.

`API-003` Public signatures or docs MUST explain side effects, errors, and what persists after failure or cancellation. For callbacks, specify timing, frequency, possible calls after completion, and how exceptions propagate.

`API-004` When changing published inputs, you MUST compare old and new behavior for accepted requests, settings, or stored data. Distinguish explicit `false` or `0` from missing fields. Prefer equivalent conversions.

- If ignoring a value changes nothing, you SHOULD accept it silently. For example, removing notifications has no effect on an empty recipient list.
- If an effect is lost but the operation remains correct, you MUST explain the change and migration options to affected callers. In this example, notify callers with nonempty recipient lists.
- If ignoring a value would trigger a prohibited action or give a wrong result, you MUST stop the affected operation and explain why. After removing dry runs, reject requests with `dryRun: true` before writing.

## 5. Formatting

`FMT-001` `[AUTO]` Code MUST pass configured formatting and static checks, including checks for indentation, line endings, import order, and line length.

You MUST follow other project formatting conventions. You MUST NOT add or replace tools unless asked.

`FMT-002` Where project rules leave a choice, edits SHOULD match nearby code. Keep each block and expression consistent.

## 6. Comments and docstrings

`CMT-001` You MUST use the requested language. Otherwise you MUST follow project conventions. With neither, Chinese projects MUST use Chinese.

`CMT-002` Chinese prose MUST follow the applicable [writing rules](document-style-guide.md). Preserve syntax for parameter names, types, defaults, and exceptions.

`CMT-003` In comments and docstrings, you SHOULD explain what the code does and why in the plain language you would use with a colleague. For complex logic, walk through the key decisions and explain the reasons behind them.

Would removing an extra detail affect how callers use the code, interpret results, or protect data? If not, omit it.

- To explain where the years come from, write “根据普查目录和 WorldPop 文件名登记数据年份”. Omit “不加载栅格像元”.
- For CSV exports, keep “写入中断时，文件可能不完整” so callers can decide whether to use the file.

`CMT-004` Field docs SHOULD explain purpose, defaults, and limits that the declaration leaves unclear. Service docs SHOULD fill gaps in the signature by explaining what parameters and results mean and when exceptions occur.

Describe the boolean field as “是否为新分析的默认版本”. Document “只能选择一个已发布的版本” on the interface that sets the default version.

`CMT-005` Refactors MUST preserve accurate parameter descriptions. When behavior changes, you MUST update affected comments and docstrings in the same change. Check defaults, units, and boundary conditions.

`CMT-006` `[AUTO]` Comments and docstrings MUST pass configured syntax, documentation generation, formatting, and type checks.

Comments MUST follow language and documentation syntax. Typography MUST NOT break syntax required by tools.

`CMT-007` Comments SHOULD NOT restate obvious operations or explain basic concepts familiar to the intended readers. If the project gives a familiar term a special meaning, explain that meaning. Comments MUST NOT retain stale explanations.

For example, a list of years needs only “按升序返回有观测值的年份。”

`CMT-008` For unclear logic, you SHOULD first improve names, simplify branches, or separate responsibilities. Add a nearby comment only for context still needed to verify correctness.

## 7. Git commit messages

`GIT-001` `[AUTO]` A commit message MUST start with a header. Body and footer are optional, in that order. Leave one blank line between sections. Limit lines to 100 characters.

`GIT-002` `[AUTO]` Headers MUST follow `<type>(<scope>): <subject>` with one space after the ASCII colon. Only `scope` and its parentheses may be omitted. Multiple scopes MAY use `*`.

`GIT-003` `[AUTO]` The `type` MUST appear in the following list.

- `feat` new features, `fix` bug fixes, `refactor` refactoring, `perf` performance or user experience improvements, `style` formatting only, `docs` documentation, and `test` tests.
- `build` builds or dependencies, `ci` continuous integration, and `chore` build processes or supporting tools.
- `revert` reverts, `merge` merges, and `sync` fixes synchronized across branches.

The selected type MUST describe the actual change.

`GIT-004` `[AUTO]` The `subject` MUST NOT end in punctuation. If it starts with an English letter, use lowercase.

The subject and body MUST use the present tense and imperative mood. Keep the subject short. Revise `fix: Rejected empty orders.` to `fix: reject empty orders`. Explain why in the body and compare old and new behavior.

`GIT-005` `[AUTO]` A breaking change footer entry MUST start with `Breaking CHANGE:`, followed by one space or two newlines and a description.

You MUST disclose any breaking changes in the footer. If the commit closes GitHub issues, you MUST list them there (e.g. `Closes #123`).

## 8. Final review

- Can the Owner verify the flow, conditions, boundaries, and exceptions directly?
- Can callers construct invalid states? Can changes to source data leave derived values stale?
- Are side effects and failure states clear?
- Would an existing request or configuration trigger a different action after an upgrade?
- Are any jumps, abstractions, comments, or edits unnecessary?

Verify project conventions, exempt content, and unchanged behavior for comment-only edits.
