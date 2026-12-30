# 代码与文档风格规范

| 接入文件 | 说明 |
| --- | --- |
| [`AGENTS.md`](AGENTS.md) | 指定编程助手在各类任务中应读取的规范 |
| [`code-style-guide.md`](code-style-guide.md) | [代码与注释风格规范](code-style-guide.zh.md) |
| [`document-style-guide.md`](document-style-guide.md) | [技术文档写作规范](document-style-guide.zh.md) |

## 接入项目

- **项目根目录中没有 `AGENTS.md` 时**，将表中的 3 个文件复制到该目录。
- **已有 `AGENTS.md` 时**，将两份规范复制到项目根目录。将本仓库的指令合并到项目的 `AGENTS.md` 中，保留两个相对链接。

如果工具无法自动读取 `AGENTS.md`，将这 3 个文件加入工具的项目上下文。

接入或更新代码规范时，在本仓库运行 `python scripts/check_i18n.py --list-auto`，列出脚本可独立判定的要求。按 [`CODE-007`](code-style-guide.zh.md#1-基本原则) 在项目中启用适用的检查。

## 维护双语规范

[GitHub Actions](.github/workflows/check-i18n.yml) 会在推送提交、创建或更新拉取请求时自动校验两份规范。

修改规范时，同步更新中英文版，核对规则编号和含义。按 `CODE-006` 给脚本能独立判定的要求标记 `[AUTO]`，需要人工判断的要求另起一段。校验脚本会检查标记的位置和双语一致性。

确认一致后，在仓库根目录用 Python 3.10 或更高版本更新 `*.i18n.yaml`，再[校验两份规范](scripts/check_i18n.py)。

在 `--write` 后列出已核对的英文文件名。以下命令以代码规范为例。

```sh
python scripts/check_i18n.py --write code-style-guide.md
python scripts/check_i18n.py
```

## 致谢

- 《代码与注释风格规范》中的部分设计和审查规则参考了 DeepSeek Harness《G：通用》的 G.1～G.9。
- 《技术文档写作规范》改写自阮一峰的[《中文技术文档的写作规范》](https://github.com/ruanyf/document-style-guide)。

## 许可证

公共领域（public domain）
