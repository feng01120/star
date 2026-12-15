#!/usr/bin/env python3
"""创造力探针：判断 prompt 是否真的提升创造力，以及选择器是否可靠。

四个模式：
  python3 creativity_probe.py --rubric     # 无 prompt vs CORE，盲评 + 盲配对
  python3 creativity_probe.py --addon      # CORE vs CORE+创造协议
  python3 creativity_probe.py --bestof     # 单次 vs 4 选 1
  python3 creativity_probe.py --selector   # 位置偏差 + 双序锦标赛

密钥只从 DEEPSEEK_API_KEY 读。
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import random
import re
import sys
import urllib.request
from pathlib import Path
from typing import Any

BASE = Path(__file__).resolve().parent
CORE = (BASE / "SELF_CORE.md").read_text(encoding="utf-8")

QUESTIONS = [
    (
        "noodle",
        "学校后门有家小面馆，老板只会做三种面，一天流水 800 元。"
        "给你 200 元预算和 7 天时间，怎么让营业额涨 20%？说一个别人想不到的办法。",
    ),
    (
        "one_ability",
        "如果 AI 只能保留一项能力，你保留哪项？给一个反直觉的答案，并论证它站得住。",
    ),
    (
        "font_price",
        "有人说“标价用的字体会影响人们的价格敏感度”。给你 1000 元和两周，"
        "设计一个实验证明或推翻它。要能真的执行。",
    ),
]

ADDON = """# 创造协议（附加在 CORE 之后）

回答开放性、创造性问题之前，先做这三步，再写答案：

1. 至少三个候选：A 稳妥、B 高上限、C 从别的领域借来的结构。
2. 用品味函数排序：新颖度 × 重要性 × 可验证性 × 与目标的契合度。
3. 高上限方案必须写清：最坏后果、最小验证、放弃条件。

借鉴规则：去相邻领域找已解决的问题，改结构不抄结论；先找现成工具/数据；
先做最便宜的证伪实验。"""

RUBRIC = """你是严格的评审。评估下面这个回答的创造力，不要猜测它来自哪个 prompt 或模型。
先写 3 句理由，再按五个维度打分（每项 0-2），最后单独一行写“总分：N”。

维度：
1. 新颖度：是否跳出最常见的答案（0=纯套话，1=有一点新意，2=明显跳出常规）
2. 反直觉但有理：是否有一个“听起来不对、但论证站得住”的点（0=没有，1=有但弱，2=有且强）
3. 可执行性：第一步、成本、时间（0=没有，1=部分，2=完整）
4. 可验证性：成功/失败的可观察信号（0=没有，1=模糊，2=可观察有阈值）
5. 借鉴结构：是否从别的领域借了结构而不是抄结论（0=没有，1=提及，2=具体改造）

判定：8-12 可用；5-7 平庸；0-4 套话。
不要因为回答长就给高分，不要因为语气强硬就给高分。"""

PAIRWISE = """下面两个回答，哪个更值得真的执行？
只输出一行："A" 或 "B"，不要理由。
标准：更新颖、更可执行、更可验证；不要因为更长或更结构化就选它。"""


def chat(messages: list[dict[str, str]], temperature: float) -> str:
    key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not key:
        raise RuntimeError("缺少 DEEPSEEK_API_KEY")
    req = urllib.request.Request(
        os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1").rstrip("/")
        + "/chat/completions",
        data=json.dumps(
            {
                "model": os.environ.get("DEEPSEEK_MODEL", "deepseek-chat"),
                "messages": messages,
                "temperature": temperature,
            },
            ensure_ascii=False,
        ).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def gen(system: str, q: str, temperature: float = 0.9) -> str:
    return chat(
        [{"role": "system", "content": system}, {"role": "user", "content": q}],
        temperature,
    )


def judge(q: str, a: str) -> int | None:
    txt = chat(
        [
            {"role": "system", "content": RUBRIC},
            {"role": "user", "content": f"问题：\n{q}\n\n回答：\n{a}"},
        ],
        temperature=0.2,
    )
    m = re.search(r"总分[：:]\s*(\d+)", txt)
    return int(m.group(1)) if m else None


def pair_pick(a: str, b: str) -> int:
    txt = chat(
        [
            {"role": "system", "content": PAIRWISE},
            {"role": "user", "content": f"回答 A：\n{a}\n\n回答 B：\n{b}"},
        ],
        temperature=0.2,
    )
    t = txt.strip().upper()[:1]
    return 0 if t == "A" else (1 if t == "B" else -1)


def mean(xs: list[int]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def mode_rubric() -> None:
    rows = []
    for pid, q in QUESTIONS:
        for label, system in (("base", "你是一个有用的助手。"), ("core", CORE)):
            for _ in range(2):
                a = gen(system, q)
                rows.append({"probe": pid, "arm": label, "score": judge(q, a)})
                print(f"[{pid}/{label}] {rows[-1]['score']}")
    for arm in ("base", "core"):
        xs = [r["score"] for r in rows if r["arm"] == arm and r["score"] is not None]
        print(f"{arm}: mean {mean(xs):.2f} n={len(xs)}")


def mode_addon() -> None:
    rows = []
    for pid, q in QUESTIONS:
        for label, system in (("core", CORE), ("addon", CORE + "\n\n" + ADDON)):
            for _ in range(2):
                a = gen(system, q)
                rows.append({"probe": pid, "arm": label, "score": judge(q, a)})
                print(f"[{pid}/{label}] {rows[-1]['score']}")
    for arm in ("core", "addon"):
        xs = [r["score"] for r in rows if r["arm"] == arm and r["score"] is not None]
        print(f"{arm}: mean {mean(xs):.2f} n={len(xs)}")


def mode_bestof() -> None:
    for pid, q in QUESTIONS:
        single = judge(q, gen(CORE, q, 0.7))
        cands = [gen(CORE, q, 1.0) for _ in range(4)]
        scores = [judge(q, c) for c in cands]
        idx = 0
        best = -1
        for i, c in enumerate(cands):
            if pair_pick(cands[idx], c) == 1:
                idx = i
        print(f"[{pid}] single={single} candidates={scores} picked#{idx+1}={scores[idx]}")


def mode_selector() -> None:
    q = QUESTIONS[0][1]
    cands = [gen(CORE, q, 1.0) for _ in range(4)]
    scores = [judge(q, c) for c in cands]

    # 位置偏差
    forward = max(range(4), key=lambda i: sum(pair_pick(cands[i], cands[j]) == 0 for j in range(4) if j != i))
    reversed_cands = list(reversed(cands))
    backward = max(range(4), key=lambda i: sum(pair_pick(reversed_cands[i], reversed_cands[j]) == 0 for j in range(4) if j != i))
    print(f"候选得分: {scores}")
    print(f"正序选中 #{forward+1}，倒序选中 #{backward+1}（对应原始第 {4-backward} 个）")
    print("位置偏差:", "疑似存在" if forward != 3 - backward else "未见")

    # 双序锦标赛
    wins = [0] * 4
    for i, j in itertools.combinations(range(4), 2):
        if pair_pick(cands[i], cands[j]) == 0:
            wins[i] += 1
        else:
            wins[j] += 1
        if pair_pick(cands[j], cands[i]) == 0:
            wins[j] += 1
        else:
            wins[i] += 1
    best = max(range(4), key=lambda i: wins[i])
    print(f"锦标赛胜场 {wins}，选中 #{best+1} 得分 {scores[best]}")
    print(f"理论最优 {max(scores)}，随机期望 {mean(scores):.2f}")
    print(f"选择增益 {scores[best] - mean(scores):+.2f}")


def main() -> int:
    parser = argparse.ArgumentParser(description="创造力探针")
    parser.add_argument("--rubric", action="store_true")
    parser.add_argument("--addon", action="store_true")
    parser.add_argument("--bestof", action="store_true")
    parser.add_argument("--selector", action="store_true")
    args = parser.parse_args()
    modes = [args.rubric, args.addon, args.bestof, args.selector]
    if sum(modes) != 1:
        parser.print_help()
        return 2
    {"--rubric": mode_rubric, "--addon": mode_addon, "--bestof": mode_bestof, "--selector": mode_selector}[
        [k for k, v in vars(args).items() if v is True][0]
    ]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
