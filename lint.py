#!/usr/bin/env python3
"""星（star）结构检查。

人格会漂移，文档也会：版本号写错、规则条数与标题不符、README 漏文件、
同一段话复制两遍、探针产物混进真实账本、复查日期过期没人看。
这些不是模型能力问题，是回归问题，所以用脚本守，不靠人眼。

用法：
  python3 lint.py

退出码：0 全部通过；1 有失败。
"""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any, Callable

try:
    import jsonschema
except ImportError:  # 换机器时给出可读提示，而不是一串 traceback
    print("缺少 jsonschema：pip install -r requirements.txt", file=sys.stderr)
    sys.exit(2)

BASE = Path(__file__).resolve().parent
CN_NUM = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}
# 运行时生成、不入库的目录：README 会提到它们，但新克隆里不存在。
GENERATED_DIRS = {"probes"}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    records = []
    for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path.name} 第 {no} 行不是合法 JSON：{exc}") from exc
    return records


def check_version() -> list[str]:
    problems = []
    version = (BASE / "VERSION").read_text(encoding="utf-8").strip()
    heads = re.findall(r"^## v(\d+\.\d+)", (BASE / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)
    latest = max(heads, key=lambda v: tuple(map(int, v.split(".")))) if heads else None
    self_head = re.search(
        r"^# SELF\.md — 单脑宪法 v(\d+\.\d+)", (BASE / "SELF.md").read_text(encoding="utf-8"), re.M
    )
    self_version = self_head.group(1) if self_head else None
    if latest != version:
        problems.append(f"CHANGELOG 最新版本 {latest} 与 VERSION {version} 不一致")
    if self_version != version:
        problems.append(f"SELF.md 标题版本 {self_version} 与 VERSION {version} 不一致")
    return problems


def check_rule_count() -> list[str]:
    core = (BASE / "SELF_CORE.md").read_text(encoding="utf-8")
    head = re.search(r"^## (\S+?)条硬规则$", core, re.M)
    if not head:
        return ["SELF_CORE.md 找不到“## N条硬规则”标题"]
    stated = CN_NUM.get(head.group(1))
    section = core.split(head.group(0), 1)[1].split("\n## ", 1)[0]
    actual = len(re.findall(r"^\d+\. \*\*", section, re.M))
    if stated != actual:
        return [f"SELF_CORE.md 标题写 {stated} 条，正文实际 {actual} 条"]
    return []


def check_readme_map() -> list[str]:
    readme = (BASE / "README.md").read_text(encoding="utf-8")
    if "## 文件地图" not in readme:
        return ["README.md 缺少“## 文件地图”章节"]
    section = readme.split("## 文件地图", 1)[1].split("\n## ", 1)[0]
    listed = {name.rstrip("/") for name in re.findall(r"\| `([^`]+)`", section)}
    files = {p.name for p in BASE.iterdir() if p.is_file() and p.name != ".DS_Store"}
    dirs = {p.name for p in BASE.iterdir() if p.is_dir()}
    problems = []
    for name in sorted(listed - files - dirs - GENERATED_DIRS):
        problems.append(f"README 文件地图列了不存在的文件：{name}")
    for name in sorted(files - listed):
        problems.append(f"README 文件地图漏了文件：{name}")
    return problems


def check_duplicate_lines() -> list[str]:
    problems = []
    for path in sorted(BASE.glob("*.md")):
        seen: dict[str, int] = {}
        for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            text = line.strip()
            if len(text) < 30 or text.startswith(("```", "|---")):
                continue
            if text in seen:
                problems.append(f"{path.name}:{no} 与第 {seen[text]} 行重复：{text[:36]}…")
            else:
                seen[text] = no
    return problems


def check_ledgers() -> list[str]:
    problems = []
    for ledger, schema_file in (
        ("decisions.jsonl", "decisions.schema.json"),
        ("lessons.jsonl", "lessons.schema.json"),
    ):
        schema = json.loads((BASE / schema_file).read_text(encoding="utf-8"))
        try:
            records = read_jsonl(BASE / ledger)
        except ValueError as exc:
            problems.append(str(exc))
            continue
        for no, record in enumerate(records, 1):
            try:
                jsonschema.validate(record, schema)
            except jsonschema.ValidationError as exc:
                problems.append(f"{ledger} 第 {no} 条不合 schema：{exc.message}")
    return problems


def check_separation() -> list[str]:
    """探针生成的决定不是真实决定，不能混进根目录账本。"""
    problems = []
    for no, record in enumerate(read_jsonl(BASE / "decisions.jsonl"), 1):
        if str(record.get("audit_ref", "")).startswith("probe:"):
            problems.append(
                f"decisions.jsonl 第 {no} 条是探针产物（audit_ref=probe:…），应放 probes/mock 或 probes/live"
            )
    return problems


def check_overdue() -> list[str]:
    problems = []
    today = date.today()
    for record in read_jsonl(BASE / "decisions.jsonl"):
        if record.get("status") == "open":
            review = date.fromisoformat(record["review_date"])
            if review < today:
                problems.append(f"决定 {record['decision_id']} 复查日 {review} 已过期，仍未复查")
    for record in read_jsonl(BASE / "lessons.jsonl"):
        if record.get("status") in {"open", "patched"}:
            review = date.fromisoformat(record["review_date"])
            if review < today:
                problems.append(f"教训 {record['lesson_id']} 复查日 {review} 已过期，仍未复查")
    return problems


CHECKS: list[tuple[str, Callable[[], list[str]]]] = [
    ("版本一致", check_version),
    ("硬规则条数", check_rule_count),
    ("README 文件地图", check_readme_map),
    ("文档无重复行", check_duplicate_lines),
    ("账本符合 schema", check_ledgers),
    ("探针产物不混入真实账本", check_separation),
    ("复查日期未过期", check_overdue),
]


def main() -> int:
    failed = 0
    for name, fn in CHECKS:
        problems = fn()
        if problems:
            failed += 1
            print(f"[FAIL] {name}")
            for problem in problems:
                print(f"  - {problem}")
        else:
            print(f"[PASS] {name}")
    print(f"\n{len(CHECKS) - failed}/{len(CHECKS)} checks passed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
