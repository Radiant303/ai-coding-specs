"""校验双语规范的结构，按章节记录已核对的内容摘要。"""

import argparse
import hashlib
import re
import sys
from dataclasses import dataclass, field
from itertools import zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ("code-style-guide.md", "document-style-guide.md")
AUTO_MARKER = "[AUTO]"
LINK = re.compile(r"\]\(([^)]+)\)")
HEADING = re.compile(r"^(#+) (?:(\d+(?:\.\d+)*)\.? )?(.+)$")
RULE = re.compile(r"^`([A-Z]+-\d{3})`(?:：|:?\s)")
KEYWORD = re.compile(r"\b(?:MUST(?: NOT)?|SHOULD(?: NOT)?|MAY)\b")


@dataclass
class Section:
    heading: str
    lines: list[str] = field(default_factory=list)
    structure: list[tuple] = field(default_factory=list)
    rules: list[str] = field(default_factory=list)
    auto_checks: dict[str, tuple[int, str]] = field(default_factory=dict)

    def calculate_content_hash(self) -> str:
        """计算章节内容的哈希值，用于检测上次核对后的改动。"""
        content = "\n".join(self.lines).strip()
        return hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]


def get_chinese_filename(name: str) -> str:
    return name.removesuffix(".md") + ".zh.md"


def extract_link_targets(line: str, is_chinese: bool) -> list[str]:
    """两版规范的文件名不同，统一为英文版路径后比对链接和锚点。"""
    targets = []
    for target in LINK.findall(line):
        name, marker, fragment = target.partition("#")
        if name and "://" not in name and not (ROOT / name).is_file():
            raise ValueError(f"missing link target {target}")
        source = name
        if name.endswith(".zh.md"):
            source = name.removesuffix(".zh.md") + ".md"
        if source in GUIDES:
            expected = get_chinese_filename(source) if is_chinese else source
            if name != expected:
                raise ValueError(f"expected link to {expected}, found {name}")
        targets.append(source + marker + fragment)
    return targets


def read_document_header(
    lines: list[str], name: str, language: str, language_switch: str
) -> Section:
    """校验文档头部，将元数据和语言切换行计入首章的内容摘要。"""
    metadata = []
    title_index = 0
    if lines[:1] == ["---"]:
        if "---" not in lines[1:]:
            raise ValueError(f"{name} has unclosed front matter")
        title_index = lines.index("---", 1) + 1
        front_matter = lines[:title_index]
        if f"language: {language}" not in front_matter:
            raise ValueError(f"{name} needs language: {language}")
        metadata = [line for line in front_matter if not line.startswith("language:")]

    while title_index < len(lines) and not lines[title_index]:
        title_index += 1
    title = lines[title_index] if title_index < len(lines) else ""
    heading = HEADING.match(title)
    if not heading or not re.match(r"^# \S", title):
        raise ValueError(f"{name} needs a level-one title")

    title_block = [title, "", language_switch]
    body_start = title_index + len(title_block)
    if lines[title_index:body_start] != title_block:
        raise ValueError(f"{name} needs a language switch after the title: {language_switch}")

    section = Section(title, lines=lines[:body_start])
    section.structure.append(("metadata", metadata))
    section.structure.append(("heading", heading[1], heading[2]))
    return section


def record_text_structure(
    section: Section, line: str, is_chinese: bool, referenced_rule_ids: set[str]
) -> None:
    if line.startswith("|"):
        section.structure.append(("table", line.count("|")))
    elif item := re.match(r"^(\s*(?:-|\d+\.)) ", line):
        section.structure.append(("list", item[1]))

    inline_code = re.findall(r"`([^`]*)`", line)
    for item in inline_code:
        if re.fullmatch(r"[A-Z]+-\d{3}", item):
            referenced_rule_ids.add(item)
    section.structure.append(("inline code", inline_code))
    section.structure.append(("requirements", KEYWORD.findall(line)))
    section.structure.append(("links", extract_link_targets(line, is_chinese)))


def record_auto_check(
    section: Section, rule: re.Match[str] | None, line: str, name: str, line_number: int
) -> None:
    """正文可引用标记，只有规则编号后的行内代码才声明自动检查。"""
    count = line.upper().count(AUTO_MARKER)
    if not count:
        return
    marker = f"`{AUTO_MARKER}`"
    if not rule and not line.lstrip().startswith((marker, AUTO_MARKER)):
        return
    prefix = marker + " "
    location = f"{name}:{line_number}"
    if count != 1 or not rule or not line.startswith(prefix, rule.end()):
        raise ValueError(f"{location} expected one {marker} immediately after the rule ID")
    requirement = line[rule.end() + len(prefix):].strip()
    if not requirement:
        raise ValueError(f"{location} missing requirement after {AUTO_MARKER}")
    section.auto_checks[rule[1]] = (line_number, requirement)


def read_sections(source: str, is_chinese: bool) -> list[Section]:
    """按标题划分章节，提取文档结构、规则编号和示例。"""
    if is_chinese:
        name = get_chinese_filename(source)
        language = "zh-CN"
        language_switch = f"[English]({source}) | 中文"
    else:
        name = source
        language = "en"
        language_switch = f"English | [中文]({get_chinese_filename(source)})"

    lines = (ROOT / name).read_text(encoding="utf-8").splitlines()
    defined_rule_ids = set()
    referenced_rule_ids = set()
    section = read_document_header(lines, name, language, language_switch)
    record_text_structure(section, section.heading, is_chinese, referenced_rule_ids)
    sections = [section]

    body_start = len(section.lines)
    in_code_block = False
    for line_number, line in enumerate(lines[body_start:], start=body_start + 1):
        heading = None if in_code_block else HEADING.match(line)
        if heading:
            section = Section(line)
            section.structure.append(("heading", heading[1], heading[2]))
            sections.append(section)
        section.lines.append(line)

        if line.startswith("```"):
            in_code_block = not in_code_block
            section.structure.append(("fence", line))
            continue
        if in_code_block:
            section.structure.append(("example", line))
            continue
        if not line:
            continue

        rule = RULE.match(line)
        if rule:
            rule_id = rule[1]
            if rule_id in defined_rule_ids:
                raise ValueError(f"{name}:{line_number} duplicate rule {rule_id}")
            defined_rule_ids.add(rule_id)
            section.rules.append(rule_id)
        record_auto_check(section, rule, line, name, line_number)
        record_text_structure(section, line, is_chinese, referenced_rule_ids)

    if in_code_block:
        raise ValueError(f"{name} has an unclosed code fence")

    # 规则可以先引用后定义，因此要读完全文才能判断引用是否有效。
    undefined_rule_ids = referenced_rule_ids - defined_rule_ids
    if undefined_rule_ids:
        raise ValueError(f"{name} has undefined rule IDs: {sorted(undefined_rule_ids)}")
    return sections


def build_record(source: str) -> str:
    """同一位置的中英文章节共用英文标题路径，分别记录内容摘要。"""
    english = read_sections(source, is_chinese=False)
    chinese = read_sections(source, is_chinese=True)
    if len(english) != len(chinese):
        raise ValueError(f"{source} heading count differs from {get_chinese_filename(source)}")

    rows = [f"# 核对中英文版后，运行 `python scripts/check_i18n.py --write {source}` 更新记录。"]
    heading_path = []
    section_keys = set()
    for en, zh in zip(english, chinese):
        depth = len(en.heading.split(" ", 1)[0])
        heading_name = re.sub(r"[^a-z0-9]+", "-", en.heading.lower()).strip("-")
        heading_path = heading_path[:depth - 1] + [heading_name]
        key = "/" + "/".join(heading_path)
        if key in section_keys or len(heading_path) != depth:
            raise ValueError(f"{source} duplicate or skipped heading at {en.heading}")
        section_keys.add(key)

        if en.rules != zh.rules:
            raise ValueError(f"{source} {key} rule IDs differ: {en.rules} vs {zh.rules}")
        mismatched = en.auto_checks.keys() ^ zh.auto_checks.keys()
        if mismatched:
            raise ValueError(f"{source} {key} {AUTO_MARKER} differs for {sorted(mismatched)}")
        for english_element, chinese_element in zip_longest(en.structure, zh.structure):
            if english_element != chinese_element:
                raise ValueError(
                    f"{source} {key} differs: {english_element} vs {chinese_element}"
                )
        rows.extend([
            f"{key}:",
            f'  en: "{en.calculate_content_hash()}"',
            f'  zh: "{zh.calculate_content_hash()}"',
        ])
        if en.rules:
            rows.append(f"  rules: [{', '.join(en.rules)}]")
    return "\n".join(rows) + "\n"


def find_first_changed_section(actual: str, expected: str) -> str:
    section_key = "/"
    for recorded_line, expected_line in zip_longest(actual.splitlines(), expected.splitlines()):
        if expected_line and expected_line.startswith("/"):
            section_key = expected_line.rstrip(":")
        if recorded_line != expected_line:
            break
    return section_key


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument(
        "--write", nargs="+", choices=GUIDES, metavar="FILE",
        help="指定已核对的英文版文件名，更新对应的 YAML 记录。",
    )
    options.add_argument(
        "--list-auto", action="store_true",
        help="校验通过后，列出英文版代码规范中标记为 [AUTO] 的要求。",
    )
    args = parser.parse_args()
    instructions = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    links = LINK.findall(instructions)
    if not set(GUIDES).issubset(links) or any(".zh.md" in link for link in links):
        raise ValueError("AGENTS.md must link to the two English guides")

    records = {}
    for source in args.write or GUIDES:
        record = ROOT / source.replace(".md", ".i18n.yaml")
        records[record] = build_record(source)

    has_outdated_records = False
    for record, expected in records.items():
        if args.write:
            record.write_text(expected, encoding="utf-8", newline="\n")
            print(f"Wrote {record.name}")
            continue
        actual = record.read_text(encoding="utf-8") if record.exists() else ""
        if actual == expected:
            if not args.list_auto:
                print(f"OK {record.name}")
            continue

        has_outdated_records = True
        key = find_first_changed_section(actual, expected)
        print(
            f"{record.name} missing or stale at {key}. Review both editions, "
            "then run --write with the English filename.",
            file=sys.stderr,
        )
    if has_outdated_records:
        return 1
    if args.list_auto:
        source = "code-style-guide.md"
        for section in read_sections(source, is_chinese=False):
            for rule_id, (number, requirement) in section.auto_checks.items():
                print(f"{rule_id}\t{source}:{number}\t{requirement}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(f"check_i18n: {error}")
