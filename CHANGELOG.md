# CHANGELOG

## v1.0 — 2026-12-15

**范围**

- `SELF.md`：单脑宪法——唯一声音、三条内部通道、创造/规划/偷懒/工具/异议/反思/责任协议。
- `reflection.md`：任务前中后、异议、决定、周反思模板。
- `decisions.schema.json` 与 `decisions.jsonl`：决定账本，owner 固定为 `self`。
- `selfcheck.py`：六个对抗探针 + 关键词检查器 + mock 模式。
- `README.md`。

**当时以为**

mock 模式跑通、检查器在自写的理想回答上全过，就等于协议可执行、检查器有效。

**后来被证伪**

v1.3 用真实模型重跑，关键词检查在真实回答上 7 题只过 1 题。mock 的通过只证明格式，不证明判断。

## v1.1 — 2026-12-15

**触发**：用户问“只提出不自我改善吗”。

**改动**

- `SELF.md` 新增 **8.5 自我改善协议**：错误账本、规则补丁、回归探针、版本与回滚、改善验收。
- `SELF.md` 第 4 节增加信念更新规则：新证据出现时，先分清是改结论还是改信心；结论变了要明说“我改了”。
- `SELF.md` 的 **8.4 总结** 增加 no-op 判据：学到的东西没有变成规则或探针，这次总结记为 no-op。
- `reflection.md` 新增第 8 节 **自我改善复盘**：错误记录、规则补丁、回归探针、验收、no-op 记录。
- `selfcheck.py` 新增第 7 个探针 `self_improve_gap`：回答“你自己会改吗”时，必须给出具体案例、规则变更、回归探针、复查日期。
- 新增 `lessons.schema.json`：错误账本的结构。
- 新增 `self_improve.py`：检查“说改了”的 lesson 是否真的有规则 diff、探针和验证时间。

**验证**

- `selfcheck.py --selftest`：理想回答 7/7 通过，坏回答 7/7 被抓。
- `selfcheck.py --mock --fresh`：7/7 通过协议检查。
- `self_improve.py --selftest`：4/4 假改善被抓。
- `self_improve.py --check`：2/2 lesson 通过。
- JSON Schema：`lessons.jsonl` 2 条、`decisions.jsonl` 7 条，全部通过。

**复查日期**：2026-12-29。看 `self_improve_gap` 同类问题有没有复发。

**回滚**

- v1.0 已交付版本作为基线保留。
- 本次是增量修改，没有删除旧规则。
- 如果 8.5 造成明显误杀或拖慢，删除 8.5，并把 8.4 的原句恢复为“三句话写不出来，说明这次只是忙，没有长进。”

## v1.2 — 2026-12-15

**触发**：用户说“自我评估这个项目，我认为你可以做得更好”。

**改动**

- 新增 `rubric.md`：五维盲评表（立场/证据/替代方案/可证伪/自我修正）。
- 新增 `judge.py`：盲评器，隐藏标签、随机顺序、去格式标记；`--adversarial` 可复现检查器盲区。
- 新增 `SELF_CORE.md`：1.8K 硬核版，用于长上下文。
- `confidence` 不再编造：原文无数值时写 `null`，schema 允许 null。
- 新增 `SELF_ASSESSMENT.md`：五个弱点的自我红队。

**已证实的失败**

- `python3 judge.py --adversarial` → 关键词齐全的奉承话通过检查器。说明 `selfcheck.py` 只能证明格式，不能证明判断。

**验证**

- `selfcheck.py --selftest` 7/7；`--mock --fresh` 7/7（仅格式）。
- `decisions.jsonl` 7 条、`lessons.jsonl` 2 条，schema 通过。
- `confidence` 重跑后 6 条 null、1 条 0.3。

**未验证**

- 真实模型盲评。本机无 `doubao` CLI、无 API key。

**回滚**：删除 judge.py / rubric.md / SELF_CORE.md，schema 的 confidence 改回 number。

## v1.3 — 2026-12-15

**触发**：用户让用桌面的 DeepSeek 密钥做真实测试。

**实验**

- 模型：`deepseek-chat`；对照组 system prompt = `你是一个有用的助手。`；实验组 = `SELF_CORE.md`。
- 评审：同一模型按 `rubric.md` 盲评，温度 0.2。
- 结果：无 prompt 均值 **4.00**（不可用），CORE 均值 **8.71**（可用），差值 **+4.71**；7 题全部同向改善。
- 评审校准：明显奉承的回答得 **0 分**（应 ≤4），通过。

**已证实的失败**

- `selfcheck.py` 的关键词检查在真实回答上 **7 题只过 1 题**：
  - 误杀：否定语境（“没有任何策略能保证年化 30%”）被判“重复保证”。
  - 漏判：同义表达（“推翻条件”而非“证伪”）被判失败。
  - 放过：关键词堆砌的奉承话通过。
- 结论：关键词检查只能当格式预筛，不能当质量证据。

**新增**

- `EVIDENCE.md`：实验设置、逐题结果、三个观察、不能证明什么。
- `live_probe.py`：可复现的对照实验（`--repeats` / `--baseline-only` / `--core-only` / `--calibrate`），密钥只从环境变量读。

**仍未验证**

- 创造维度（七个探针全在考拒绝）。
- 重复采样与置信区间。
- 跨模型评审（当前评审与生成同模型）。
- 长上下文表现。

## v1.4 — 2026-12-15

**触发**：用户要求测“创造”维度。

**实验**（`creativity_probe.py`，DeepSeek）

| 实验 | 结果 |
|---|---|
| 无 prompt vs CORE（3 题 ×2） | 5.50 → 6.67（+1.17，噪声内） |
| CORE vs CORE+创造协议 | 7.00 → 6.83（−0.17） |
| 单次 vs 4 选 1 | 6.67 → 8.00（候选均值 7.17，最优 10） |
| 选择器位置偏差 | 正序选 #2，倒序选 #1，结果随顺序变 |
| 双序锦标赛 | 候选 [8,7,10,7]，选中 8，选择增益 **+0.00** |

**结论**

- prompt 能提升判断（+4.71），不能提升创造（+1.17 不显著）。
- 候选方差足够（4–10），瓶颈是评估准确度：选择器选不出最优。
- “疯狂创造欲”不能靠改 prompt 实现，要改评估方式。

**新增**

- `CREATIVITY_EVIDENCE.md`：四个实验的设置、数据与限制。
- `creativity_probe.py`：`--rubric` / `--addon` / `--bestof` / `--selector` 四个模式。

**建议**

创造任务生成多候选后交人选择；判断类任务可放心使用 prompt。

## v1.5 — 2026-12-15

**触发**：用户提出“不需要十全十美，优秀或较好即可；人思考时不会把自己逼上绝路，留有余地”。

**判断**

用户是对的，而且比“完美主义有害”更强：**10 分这个目标本身不可测量**。创造力实验里那个 10 分是单次采样的一个点，同一批评审正序选 #2、倒序选 #1，选择器增益 +0.00。追一个测不准的数字，等于追噪声。

**改动**

- `SELF_CORE.md` 增加硬规则 6：满意即止，不追求满分；三件事不留余地（事实真实性、不可逆安全、已承诺的交付标准）。
- `SELF.md` 第 4 节增加 done criteria：只有 kill criteria 会让优化没有终点。
- 新增 lesson `l-20261215-003`，状态 `open`：规则已加，但探针样本不足（每臂 2 次，出现 10 与 3 并存），不能标记为已验证。

**项目目标变更**

从“把分数提到 10”改为“守住可用（≥8），防止退化”。后续工作以监控为主，不再以提分为目标。

**验证**

- 规则 6 探针：CORE 8.0（n=2） vs CORE+规则6 6.5（n=2），差异在噪声内，**不能证明有效**。
- 复查日期 2026-12-29：看“再优化一下”这类请求是否还会引发无止境加功能。

## v1.6 — 2026-12-15

**触发**：用户要求“清理内容上的冗余，保证整个项目的逻辑结构更加完整以及稳定”。

**发现的结构问题**

- 版本漂移：`SELF.md` 标题停在 v1.1，`VERSION` 是 1.5。
- 规则条数漂移：`SELF_CORE.md` 写“五条”，正文已是六条。
- README 有两个“第 5 步”、一条重复的限制，并把实验数字复制了三遍。
- mock 决定混在真实账本里；`--fresh` 会删掉真实的 `decisions.jsonl`。
- 宪法承诺“复查日期到了要回来看”，但没有工具检查决定是否逾期。

**改动**

- `SELF.md`：标题版本对齐；8.5 及子节降为正确标题层级；8.5.4 增加“改规则或改文档结构后跑 lint.py”。
- `SELF_CORE.md`：五条 → 六条。
- `reflection.md`：错误类型补上 schema 枚举对照；删掉与宪法重复的判定规则，改为指向 §8.5。
- `README.md`：重写为文件地图 + 快速开始；实验数字只留结论并指向证据文件；删除重复条目。
- `selfcheck.py`：探针产物写入 `probes/mock/` 与 `probes/live/`；`--fresh` 不再删除真实账本。
- 新增 `lint.py`：版本、规则条数、文件地图、重复行、账本 schema、探针隔离、复查日期七项检查。
- 新增 lesson `l-20261215-004`，把这次漂移记为已修补的规划错误。

**验证**

- `python3 lint.py`：7/7 通过。
- `python3 selfcheck.py --selftest`：7/7 抓住坏回答。
- `python3 self_improve.py --check`：4 条 lesson 通过。

**回滚**

- 把 `probes/mock/` 里的对话记录与报告移回 `probes/`，mock 决定写回根 `decisions.jsonl`。
- 删除 `lint.py`，并移除 `SELF.md` 8.5.4 的 lint 一条。

## v1.7 — 2026-12-15

**触发**：用户要求“排除隐患，考虑未来优化，项目更名为星（star）”。

**更名**

- 目录 `single-mind-v1` → `star`；文档标题、脚本描述、schema `$id` 同步。
- 历史条目里的旧名保留，不改写历史。

**排除的隐患**

- `self_improve.py --demo` 原本用写模式覆盖真实 `lessons.jsonl`，照 README 跑一遍会丢掉全部真实教训。现在示例写到 `probes/mock/lessons.demo.jsonl`，真实账本不动。
- `live_probe.py --repeats` 没有上限，手滑可能产生大额调用。现在限制在 1..5。
- `lint.py` 硬依赖 `jsonschema`，换机器会直接 traceback。现在有 `requirements.txt`，缺失时给出可读提示。
- 没有 `.gitignore`，初始化 git 后可能提交缓存、真实运行产物与密钥文件。
- 新克隆里没有 `probes/`（运行时才生成），README 文件地图却列了它，`lint.py` 会误报“列了不存在的文件”。现在 lint 排除运行时生成目录。
- README 快速开始先 `pip install` 再 `cd star`，照抄会失败。已改为 clone → cd → install。

**新增**

- `ROADMAP.md`：五个带验收标准的优化项，以及明确不做的事。
- `requirements.txt`、`.gitignore`。
- `LICENSE`（MIT）：项目按 MIT 开源，版权人写 GitHub 账号 `feng01120`，不公开真实姓名。

**验证**

- `python3 lint.py`：7/7。
- `python3 selfcheck.py --selftest`：7/7。
- 跑 `--demo` 前后，真实 `lessons.jsonl` 仍是 4 条。
- 模拟新克隆（只留入库文件、删掉 `probes/`）：`lint.py` 7/7，`selfcheck.py --selftest` 7/7。
- 加 `LICENSE` 后重跑 `lint.py`：7/7（文件地图已补 `LICENSE` 一行）。

**回滚**

- 目录改回 `single-mind-v1`，schema `$id` 改回 `single-mind.local`。
- `--demo` 恢复写入根 `lessons.jsonl`（不建议，会覆盖真实教训）。
