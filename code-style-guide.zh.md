# 代码与注释风格规范

[English](code-style-guide.md) | 中文

本规范帮助代码负责人（Owner）理解代码改动，判断实现是否符合业务需求。规范涵盖代码可读性、命名、代码表达、格式和注释。架构、实现方案、测试方法和项目流程由项目自行决定。

## 1. 基本原则

本规范的强制程度与[技术文档写作规范第 2.1 节](document-style-guide.zh.md)一致。

- **MUST** 表示必须遵守，**MUST NOT** 表示禁止。
- **SHOULD** 表示默认执行，**SHOULD NOT** 表示默认避免。有合理理由时可以例外。
- **MAY** 表示可选。

规则编号是稳定标识。不得复用已删除的规则编号。

`CODE-001`：要求冲突时，MUST 先执行当前任务的明确要求，再执行项目已有规范，最后执行本规范。

`READ-001`：在保证业务正确性、满足安全要求和项目约束的前提下，MUST 优先降低 Owner 阅读和审查代码的心智负担。可读性建议发生冲突时，优先选择让 Owner 能直接核对业务条件和结果的写法。

`CODE-002`：风格检查 MUST 限于本次新增或修改的内容。为判断改动是否正确，SHOULD 按需查看相关调用方、实现和说明。

`CODE-003`：MUST 保留代码、命令、路径、链接地址、标识符和工具标记的原有语法。

`CODE-004`：仅修改注释时，MUST NOT 改变可执行逻辑。

`CODE-005`：需求只影响局部时，SHOULD 只修改相关代码和文档。SHOULD NOT 在同一次改动中夹带无关的重构、重命名、文件移动或整份文件的格式调整。

## 2. 代码可读性原则

`READ-002`：简单问题 SHOULD 用简单的方案解决。

`READ-003`：SHOULD NOT 以代码行数衡量简洁程度。

`READ-004`：SHOULD 让读者能从上到下连贯地读懂核心业务逻辑。

`READ-005`：同一函数中的各个步骤 SHOULD 处于相近的抽象层次。统一抽象层次会打断简单的业务流程时，优先保持流程连贯。

`READ-006`：负责某项业务的函数 SHOULD 展示主要步骤。复杂细节掩盖主流程，或多处需要遵守同一业务规则时，可以考虑提取函数。

`READ-007`：SHOULD 减少不必要的跨文件跳转和函数调用。

`READ-008`：引入抽象 SHOULD 有助于理解行为或保持共用规则一致。若读者仍需查看函数实现才能理解调用目的，应考虑改名或取消这层封装。

`READ-009`：SHOULD NOT 为尚未出现的需求预留扩展点。

`READ-010`：如果消除少量重复需要引入复杂的抽象，MAY 保留这些重复。

`READ-011`：变量名和函数名 SHOULD 准确表达业务含义。在含义清楚的前提下，再考虑缩短名称。

`READ-012`：如果读者需要在脑中推演才能看懂代码的意图，SHOULD 优先改进变量命名、调整算法的表达方式或提取函数。

`READ-013`：注释 SHOULD 重点解释为什么这样做。

`READ-014`：MUST 保留必要的错误处理和安全检查。

`READ-015`：多种实现都正确时，SHOULD 用同一个业务场景逐一核对。优先选择推导步骤少、需要记住的中间状态少、查看其他定义次数少的写法。

`READ-016`：局部变量 SHOULD 在靠近首次使用的位置定义。每个变量在使用期间应保持同一含义。

`READ-017`：写入数据、改变状态或调用外部服务时，SHOULD 让读者从调用处看出这些操作及其影响。

`READ-018`：失败路径 SHOULD 清楚表明哪些操作已经生效、后续步骤是否继续执行，以及失败后保留什么状态。

**在哪里计算运费**（`READ-005`、`READ-006`）

加急配送一律收取 12 元。普通配送时，会员免运费，非会员的商品小计满 100 元也免运费，其余订单收取 6 元。

**仅在结算时计算运费** 将简单的运费计算保留在结算流程中，Owner 可以就地核对配送规则的优先级和订单总额。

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

**订单预览和结算共用运费规则** 预览时只显示运费，结算时需要计算订单总额。两处共用 `calculate_shipping()`，Owner 只需在一处核对免运费门槛和加急配送的例外。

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

**保留少量重复**（`READ-008`、`READ-010`）

以下两种写法中的 `items` 都是订单明细列表。

**不佳** 为了复用求和逻辑，通用函数需要按名称查找属性。

```python
def sum_by_field(items, field):
    return sum(getattr(item, field) * item.quantity for item in items)


subtotal = sum_by_field(items, "price")
total_weight = sum_by_field(items, "weight")
```

**推荐** 两行公式分别用单价和单件重量乘以数量，计算过程一目了然。

```python
subtotal = sum(item.price * item.quantity for item in items)
total_weight = sum(item.weight * item.quantity for item in items)
```

## 3. 命名

### 3.1 名称的含义

`NAME-001`：读者 SHOULD 能从名称和使用场景看出用途，无需查看具体实现。简洁与可读性冲突时，优先保证可读性。

`NAME-002`：SHOULD 使用常见、完整的英文单词，避免生僻词、自造缩写和不必要的专业术语。

`NAME-003`：读者 SHOULD 能从调用处看出动作和对象。函数名通常采用“动词 + 对象”，例如 `cancel_order(order)`。调用方法时，若对象已经明确，写成 `order.cancel()` 即可。

`NAME-004`：变量名 SHOULD 说明所存数据的含义。布尔变量名 SHOULD 表明取值为真时的条件，例如 `hasOutdatedRecords` 表示存在过期记录。

**为布尔变量命名**（`NAME-004`）

**不佳** 读者仅凭变量名难以判断库存是否充足。

```python
stock_check = available_quantity >= requested_quantity
```

**推荐** 变量名直接说明库存充足时取值为真。

```python
has_enough_stock = available_quantity >= requested_quantity
```

### 3.2 命名格式

`NAME-005`：MUST 沿用项目已有的命名约定。项目未作规定时，SHOULD 根据语言、标识符类型和可见性选择 `snake_case`、`camelCase` 或 `PascalCase` 等写法。

| 语言 | 局部变量示例 | 函数或方法示例 |
| --- | --- | --- |
| Python 和 Rust | `content_hash` | `calculate_content_hash()` |
| Java、Kotlin、JavaScript 和 TypeScript | `contentHash` | `calculateContentHash()` |
| C# | `contentHash` | `CalculateContentHash()` |
| Go | `contentHash` | 未导出时用 `calculateContentHash()`，导出时用 `CalculateContentHash()` |

`NAME-006`：类、结构体、接口、枚举和常量 SHOULD 遵循语言惯例。例如，Python 的类名使用 `PascalCase`，常量名使用 `SCREAMING_SNAKE_CASE`。

`NAME-007`：MUST 保留第三方接口的固定字段名，通过序列化别名、注解或适配器完成命名映射。

## 4. 代码表达

`EXPR-001`：SHOULD 选择能直接表达操作意图的写法。简单求和可用 `sum(item.price * item.quantity for item in items)`。需要逐项校验或提前退出时，可用普通循环和清晰的条件分支。避免多层嵌套表达式、复杂链式调用和不必要的类型别名。

`EXPR-002`：可空类型 SHOULD 使用语言惯用形式，例如 Python 的 `X | None`、TypeScript 的 `X | null`，避免层层包装。

`EXPR-003`：MUST 保留语言和框架要求的校验、序列化、异步调用及文档生成写法。

`EXPR-004`：条件表达式 SHOULD 直接对应业务规则。避免不必要的隐式转换。能用肯定形式准确表达原意时，MUST NOT 将否定命名与逻辑取反叠加。例如，用 `is_available` 代替 `not is_not_available`。

`EXPR-005`：处理无效输入或异常情况时，MAY 提前返回。SHOULD NOT 仅为提前返回而反转核心业务条件。

**核对退款条件**（`EXPR-004`、`EXPR-005`）

本例中，已付款且未发货的订单可以全额退款。其他订单的退款金额为 0。

**不佳** 条件列出退款金额为 0 的情况，Owner 需要反推哪些订单可以全额退款。

```python
def calculate_refund(order):
    if not order.is_paid or order.has_shipped:
        return 0
    return order.total
```

**推荐** 全额退款的两个条件和对应金额写在一起，Owner 可以直接核对。

```python
def calculate_refund(order):
    if order.is_paid and not order.has_shipped:
        return order.total
    return 0
```

**核对提交结果与状态变化**（`READ-017`、`READ-018`）

本例假设物流接口总能返回结果，本地状态更新也能成功。物流接口接收整批订单时返回 `True`，拒绝时返回 `False`。只有物流接口确认接收后，才更新本地批次状态。

**不佳** Owner 需要查看两个方法的实现，才能确定哪个方法提交订单，哪个方法更新本地状态。

```python
def process_batch(batch, carrier):
    result = carrier.process(batch.orders)
    if result:
        batch.update()
    return result
```

**推荐** 从调用处就能看出操作顺序。物流接口拒绝接收时，函数返回 `False`，本地状态保持不变。

```python
def submit_batch(batch, carrier):
    accepted = carrier.submit_orders(batch.orders)
    if accepted:
        batch.mark_submitted()
    return accepted
```

## 5. 代码格式

`FMT-001`：MUST 沿用项目已有的格式化工具、静态检查、缩进、换行、导入顺序和行宽约定。未经要求，MUST NOT 新增或替换工具链。

`FMT-002`：局部修改 SHOULD 与周围代码保持一致，同一代码块或表达式中的风格应统一。

## 6. 注释与文档字符串

`CMT-001`：注释和文档字符串 MUST 使用用户为当前任务指定的语言。用户未指定语言时，MUST 遵循目标项目的语言约定。两者都未指定语言时，中文项目 MUST 使用中文。

`CMT-002`：注释和文档字符串中的中文说明 MUST 遵守[技术文档写作规范](document-style-guide.zh.md)中的表达和排版规则。参数名、类型、默认值和异常名等技术内容保持项目语法。

`CMT-003`：注释 SHOULD 简短、明确，补充审查者难以从代码中看出的约束、取舍或后果。

`CMT-004`：字段说明 SHOULD 补充读者难以从声明中看出的业务用途、默认值和限制。服务层文档 SHOULD 说明参数和返回值的含义，以及触发异常的条件。文档需要独立阅读时，应保留调用方所需的信息。

`CMT-005`：重构时 MUST 保留仍然准确的参数说明。代码行为变化时，MUST 同步更新受影响的注释和文档字符串。

`CMT-006`：注释 MUST 使用目标语言和文档工具的合法语法。调整排版时，MUST NOT 破坏生成工具、格式化工具或类型检查工具要求的语法。

`CMT-007`：SHOULD NOT 为显而易见的代码添加无信息量的注释。MUST NOT 保留已经失效的说明。

`CMT-008`：流程难以扫读时，SHOULD 先改进命名、简化分支或按职责拆分函数。若审查者仍缺少判断改动所需的背景，再就近补充注释。

**解释批量提交的限制**（`CMT-003`、`CMT-007`）

**不佳** 注释重复了赋值语句。

```python
# 每批提交 50 笔订单。
BATCH_SIZE = 50
```

**推荐** 注释说明了限制来自哪里，以及超出上限的后果。

```python
# 超过物流接口的单次上限时，整批订单都会提交失败。
BATCH_SIZE = 50
```

## 7. 交付前检查

从 Owner 的角度检查本次改动。确认改动符合项目约定，豁免内容保持原样。仅修改注释时，确认可执行逻辑保持不变。

| 检查项 | 审查问题 |
| --- | --- |
| 业务意图 | 本次改动实现了什么业务需求？ |
| 主流程 | Owner 能否从上到下连贯地读懂主要步骤？ |
| 条件判断 | Owner 能否直接核对业务条件、边界值和例外情况？ |
| 命名 | 读者能否从名称和使用位置看出用途？ |
| 上下文 | 哪些地方需要来回查看其他定义或记住中间状态？ |
| 抽象 | 辅助函数让 Owner 可以跳过哪些细节？它让哪条共用规则保持一致？ |
| 副作用 | 哪些调用会写入数据、改变状态或访问外部服务？ |
| 失败路径 | 某一步失败时，哪些操作已经生效？后续步骤是否继续？最终保留什么状态？ |
| 注释 | 删去某条内部注释后，Owner 会遗漏哪些影响判断的信息？ |
| 改动范围 | 是否有与本次需求无关的改动增加了 Owner 的审查负担？ |
