# 代码与注释风格规范

[English](code-style-guide.md) | 中文

本规范旨在帮助审查者快速理解代码改动，判断改动是否正确。规范涵盖代码可读性、命名、代码表达、格式和注释。架构、实现方案、测试方法和项目流程由项目自行决定。

## 1. 基本原则

本规范的强制程度与[技术文档写作规范第 2.1 节](document-style-guide.zh.md)一致。

- **MUST** 表示必须遵守，**MUST NOT** 表示禁止。
- **SHOULD** 表示默认执行，**SHOULD NOT** 表示默认避免。有合理理由时可以例外。
- **MAY** 表示可选。

规则编号是稳定标识。不得复用已删除的规则编号。

`CODE-001`：要求冲突时，MUST 先执行当前任务的明确要求，再执行项目已有规范，最后执行本规范。

`CODE-002`：MUST 只检查本次新增或修改的内容。SHOULD NOT 为了统一风格而重排整个文件。

`CODE-003`：MUST 保留代码、命令、路径、链接地址、标识符和工具标记的原有语法。

`CODE-004`：仅修改注释时，MUST NOT 改变可执行逻辑。

## 2. 代码可读性原则

`READ-001`：SHOULD 优先减轻读者理解代码时的认知负担。

`READ-002`：简单问题 SHOULD 用简单的方案解决。

`READ-003`：SHOULD NOT 以代码行数衡量简洁程度。

`READ-004`：SHOULD 让读者能从上到下连贯地读懂核心业务逻辑。

`READ-005`：同一函数中的各个步骤 SHOULD 处于相近的抽象层次。

`READ-006`：SHOULD 在主函数中表达业务流程，将复杂的实现细节提取为独立函数。

`READ-007`：SHOULD 减少不必要的跨文件跳转和函数调用。

`READ-008`：SHOULD 避免过度抽象、过度封装和过度设计。

`READ-009`：SHOULD NOT 为尚未出现的需求预留扩展点。

`READ-010`：如果消除少量重复需要引入复杂的抽象，MAY 保留这些重复。

`READ-011`：变量名和函数名 SHOULD 简短，准确表达业务含义。

`READ-012`：如果读者需要在脑中推演才能看懂代码的意图，SHOULD 优先改进变量命名、调整算法的表达方式或提取函数。

`READ-013`：注释 SHOULD 重点解释为什么这样做。

`READ-014`：MUST 保留必要的错误处理和安全检查。

`READ-015`：多种实现都正确时，SHOULD 优先选择最容易理解的一种。

**提取运费规则**（`READ-006`）

**不佳** 运费的多个分支打断了计算订单总额的流程。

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

**推荐** 读者可以直接看出订单总额等于商品小计加运费。运费函数也清楚地表明，加急配送优先于免运费优惠。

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

`NAME-003`：函数和方法 SHOULD 按“动词 + 对象”命名。例如，计算内容的哈希值时，`calculateContentHash()` 比 `digest()` 更直观。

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

`EXPR-001`：SHOULD 优先使用普通循环和清晰的条件分支，避免炫技式简写、嵌套表达式、复杂链式调用和不必要的类型别名。

`EXPR-002`：可空类型 SHOULD 使用语言惯用形式，例如 Python 的 `X | None`、TypeScript 的 `X | null`，避免层层包装。

`EXPR-003`：MUST 保留语言和框架要求的校验、序列化、异步调用及文档生成写法。

`EXPR-004`：同样的含义 SHOULD 优先使用肯定、直接的表达，避免不必要的双重否定和隐式转换。

**提前返回**（`EXPR-001`）

**不佳** 读者需要进入两层条件分支才能看到退款金额。

```python
def calculate_refund(order):
    if order.is_paid:
        if not order.has_shipped:
            return order.total
    return 0
```

**推荐** 先处理未付款或已发货的情况，最后一行给出退款金额。

```python
def calculate_refund(order):
    if not order.is_paid or order.has_shipped:
        return 0
    return order.total
```

## 5. 代码格式

`FMT-001`：MUST 沿用项目已有的格式化工具、静态检查、缩进、换行、导入顺序和行宽约定。未经要求，MUST NOT 新增或替换工具链。

`FMT-002`：局部修改 SHOULD 与周围代码保持一致，同一代码块或表达式中的风格应统一。

## 6. 注释与文档字符串

`CMT-001`：注释和文档字符串 MUST 使用用户为当前任务指定的语言。用户未指定语言时，MUST 遵循目标项目的语言约定。两者都未指定语言时，中文项目 MUST 使用中文。

`CMT-002`：注释和文档字符串中的中文说明 MUST 遵守[技术文档写作规范](document-style-guide.zh.md)中的表达和排版规则。参数名、类型、默认值和异常名等技术内容保持项目语法。

`CMT-003`：注释 SHOULD 简短、明确，补充审查者难以从代码中看出的约束、取舍或后果。

`CMT-004`：数据模型字段的说明 SHOULD 包含用途、默认值和限制。服务层文档 SHOULD 说明参数、返回值和异常。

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

- 审查者能否从代码中快速看出主要流程和关键条件？
- 删去某条内部注释后，审查者会遗漏哪些影响判断的信息？
- 本次改动是否符合代码和注释规范？是否误改了豁免内容？
- 仅修改注释时，可执行逻辑是否保持不变？
