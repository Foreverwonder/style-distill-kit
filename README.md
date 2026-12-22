<p align="center">
  <img src="docs/banner.svg" width="100%" alt="style-distill-kit banner"/>
</p>

# style-distill-kit（开源通用框架版 / Open-Source Framework Edition）

> **把「草稿 → 成稿」改稿对照蒸馏成可验证、不编造私货的 AI 写作 Agent Skill 通用工程框架**
>
> *A domain-agnostic engineering framework for distilling any editor's real voice from paired `(draft -> published)` diffs into a verifiable AI Agent Skill—with L1/L2/L3 slot separation, a JSON-configurable style & fidelity linter, a bounded dual-subagent review loop, and zero-leakage A/B blind evaluation.*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-green.svg?style=flat-square)](scripts/audit_style.py)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-orange.svg?style=flat-square)](SKILL.md)
[![Edition](https://img.shields.io/badge/Edition-Open--Source%20Framework-teal.svg?style=flat-square)](#)

<p align="center">
  <img src="docs/preview.svg" width="100%" alt="style-distill-kit audit_style.py preview"/>
</p>

本仓库是完全脱敏泛化后的**开源通用框架版（Open-Source Framework Edition）**：**不包含任何具体博主语料、私人文章或评测原稿**，只开源经过实践验证的方法论、可配置体检脚本与防泄漏双盲评测工具。

---

## 写给写稿人、自媒体作者与内容编辑：为什么普通 AI 改稿总让你更累？

很多人让 AI 模仿自己写文章，结果只有两种：要么满篇「综上所述、值得注意的是」的机器人腔，要么为了显得像真人，**擅自替你编造没发生过的亲身经历、朋友故事和假数据**——最后你校对删假话的时间，比自己从头写还久。

这套框架换了个思路：**从你过去「自己改过的草稿 → 最终发出来的成稿」里学手艺**，把你最值钱的个人经历（L3）死死锁起来——AI 负责帮你完成 **80% 的标题打磨、结构扁平化、删啰嗦和口语节奏**，却**绝不替你瞎编半句假经历**，遇到需要真故事的地方老老实实留个 `[AUTHOR_SLOT]` 括号等你补两句真话。省掉大把改稿力气，又不丢你自己的灵魂。

> **不懂代码怎么用？直接把这句话复制发给你的 AI 助手：**
>
> `请学习 https://github.com/Foreverwonder/style-distill-kit 里的 L1/L2/L3 方法论。我等会发给你 5 篇我自己的「初稿 vs 终稿」对照，请先帮我整理成专属写作规则表，以后改稿严格遵守：不编造我的个人经历，只在我应该补充真实故事的地方留槽位。`

---

## 为什么和普通「仿写 Prompt」完全不一样？

| 维度 | 常见做法（把 3 篇文章丢进 Prompt 说"模仿这个语气"） | `style-distill-kit`（本仓库的工程做法） |
| :--- | :--- | :--- |
| **学习信号** | 只看成稿，模型不知道编辑**删掉了什么、重排了什么** | 从 `(draft -> published)` **改稿对照**蒸馏，显式捕捉删冗与结构扁平化规则 |
| **防止编造私货** | 模型为了"像本人"，**擅自捏造作者的经历、人脉、项目数据** | **L1 / L2 / L3 严格分层**：L3 私人素材一律留 `[AUTHOR_SLOT: ...]`，严禁编造 |
| **防止数字漂移** | 改写时悄悄多出原稿没有的性能数字或改错百分比 | `audit_style.py --orig` **自动比对原稿与改写稿的数值集合与虚构词表** |
| **防止油腻过拟合** | 狂堆"绝了/yyds/老铁们"等假口癖 | 风格盲测官（Critic A）**隔离原稿**独立打分 + 事实审计官（Auditor B）正交核查，最多 **3 轮强制收敛** |
| **怎么验证真有效** | 肉眼扫一眼觉得"挺像" | `prep_blind_ab.py` 自动去署名/去槽位/修断行/随机 X-Y 洗牌，做**留出集零泄漏 A/B 双盲评测** |

---

## 核心架构（Mermaid）

```mermaid
flowchart LR
  P["Paired Diffs\n(draft -> published)"] --> D["Distill L1 / L2 Rules\n+ L3 Slot Types"]
  D --> J["style-profile.json"]
  R["New Raw Draft"] --> G["Generator Agent\n(Reserves [AUTHOR_SLOT])"]
  J --> L["scripts/audit_style.py\n(--orig fidelity diff --strict)"]
  G --> L
  L --> Loop["Bounded Dual-Subagent Loop\n(max 2-3 rounds)"]
  Loop --> A["Critic A: Style Blind Critic\n(NO original draft)"]
  Loop --> B["Auditor B: Fidelity & Safety\n(numbers + zero fabrication)"]
  A & B --> Out["Ready-to-Edit Draft"]
```

---

## 给 AI Agent 的能力说明书（For AI Agents）

- **什么时候调用本 Skill**：用户希望「把自己的历史改稿沉淀成写作风格 Skill」「按目标文风改写草稿但不准瞎编个人经历」「用客观指标和双盲测试验证写作 Skill 是否真像本人」。
- **输入 → 输出契约**：
  1. `scripts/audit_style.py <rewritten.md> --orig <draft.md> --profile <profile.json> [--strict]`
     - 输入：改写稿、可选原稿、JSON 规则配置（见 [`templates/style-profile.example.json`](templates/style-profile.example.json)）
     - 输出：结构化体检报告（`hard_issues` / `soft_warnings`）；开启 `--strict` 且存在硬伤时返回退出码 `2`
  2. `scripts/prep_blind_ab.py --real <published.md> --gen <ai.md> --out <dir> [--profile <profile.json>] [--seed 42]`
     - 输入：真实成稿 + AI 改写稿
     - 输出：去署名/去槽位后的 `Version_X.md`、`Version_Y.md` 与随机映射 `answer_key.json`
- **铁律边界**：永远不要把 L3 私人素材硬编码进规则文件；永远保留至少 3–5 篇未参与蒸馏的 Hold-out 留出集做盲测。
- **接入方式**：将本仓库克隆或复制到 `~/.claude/skills/`、`~/.gemini/config/skills/` 或任意支持 `SKILL.md` 的 Agent 目录即可触发。

---

## 实测证据：`audit_style.py` 真能抓出 AI 幻觉数字

直接运行仓库自带的样例即可看到真实拦截效果：

```bash
python scripts/audit_style.py examples/sample-draft.md --profile templates/style-profile.example.json
```

真实输出（在原稿中精准揪出日期前缀标题、嵌套 `1.1` 小标题、AI 总结腔与调试口吻）：

```text
=== STYLE AUDIT (example-tech-reviewer): sample-draft.md ===
TITLE: 20261222 Tool X 初体验
STATS: 82 CJK chars / 2 Latin words | headings=1 | imgs=0 | L3_slots=0
  [HARD] Title (Date prefix): 20261222 Tool X 初体验
  [SOFT] Heading L5 (Nested x.x heading): 1.1 测试结果
  [SOFT] Phrase L9 (AI boilerplate transition): '总的来说'
  [SOFT] Phrase L3 (Debug/work-log leak): '先说个背景'
--- RESULT: hard_issues=1, soft_warnings=3 ---
```

如果在改写稿里**不小心多编了一个原稿没有的 `7B` 参数**，加上 `--orig` 会直接红灯拦截：

```text
  [HARD] Numbers introduced not in original draft: ['7B']
--- RESULT: hard_issues=1, soft_warnings=0 ---
```

修正后复跑 `--strict`：

```text
=== STYLE AUDIT (example-tech-reviewer): sample-rewritten.md ===
TITLE: 冷启动快 35%、显存省 20%：这个轻量推理引擎有点东西
STATS: 97 CJK chars / 5 Latin words | headings=1 | imgs=0 | L3_slots=1
--- RESULT: hard_issues=0, soft_warnings=0 ---
```

---

## 目录导航

| 路径 | 用途 |
| :--- | :--- |
| [`SKILL.md`](SKILL.md) | Agent Skill 主入口（L1/L2/L3 契约与 4 步工作流） |
| [`scripts/audit_style.py`](scripts/audit_style.py) | JSON 可配置风格与事实保真体检脚本（支持 `--orig` / `--strict`） |
| [`scripts/prep_blind_ab.py`](scripts/prep_blind_ab.py) | 零泄漏 A/B 盲测匿名化清洗与随机洗牌脚本 |
| [`templates/style-profile.example.json`](templates/style-profile.example.json) | 可直接复制修改的规则配置模板 |
| [`templates/subagent-loop-protocol.md`](templates/subagent-loop-protocol.md) | 正交双子代理有界评审 Loop 协议（上限 2–3 轮） |
| [`templates/distillation-guide.md`](templates/distillation-guide.md) | 从 15–20 组改稿对照蒸馏自定义 Skill 的实操指南 |

---

## 相关开源矩阵（Foreverwonder AI Agent Open-Source Suite）

| 仓库 | 解决的核心痛点 |
| :--- | :--- |
| [`liuyao-dualring-skills`](https://github.com/Foreverwonder/liuyao-dualring-skills) | 多流派六爻与四派合参 Agent 技能套件 ＋ 零依赖交互双环 SVG 看板（6 张实渲染图） |
| [`bili-dl-oss`](https://github.com/Foreverwonder/bili-dl-oss) | Python 净室复刻 B 站视频与 AI/CC 字幕下载 CLI ＋ Agent Skill（194 例离线测试） |
| [`ai-finance-digest-skill`](https://github.com/Foreverwonder/ai-finance-digest-skill) | 零 API Key 全球财经与 AI 要闻抓取、双语客观标注与卡片式 HTML 摘要 Skill |
| [`livestream-to-markdown-skill`](https://github.com/Foreverwonder/livestream-to-markdown-skill) | 2–6 小时多人直播/播客转逐人结构化 Markdown Skill ＋ Whisper 漏窗补转工具 |
| **`style-distill-kit`**（本仓库） | 改稿对照风格蒸馏、L3 零编造槽位、可配置 Linter 与零泄漏 A/B 双盲评测框架 |
| [`akshare-quant-oss`](https://github.com/Foreverwonder/akshare-quant-oss) | AKShare A 股量化选股、回测、风控与模拟盘框架 ＋ Agent Skill |

---

## English TL;DR

**`style-distill-kit`** is an open-source, corpus-free engineering framework for AI Agents that distill real editorial voice from paired `(raw_draft -> final_published)` articles rather than guessing from final posts alone. Key differentiators:
- **L1 / L2 / L3 layer contract**: reproduces voice (L1) and pruning/structure (L2) while forcing explicit `[AUTHOR_SLOT: ...]` placeholders for personal stories (L3)—eliminating fabricated anecdotes.
- **Deterministic guardrails (`scripts/audit_style.py`)**: JSON-configurable linter with `--orig` diffing to catch invented metrics, cliché drift, nested headings, and compliance red flags (`exit 2` under `--strict`).
- **Zero-leakage evaluation (`scripts/prep_blind_ab.py`)**: strips headers, signatures, and slot markers, stitches broken rich-text spans, and randomizes `Version_X.md` / `Version_Y.md` with `answer_key.json`.
- **Bounded dual-subagent loop**: orthogonal blind style critic + fidelity-only auditor, hard-capped at 3 rounds.

**License**: MIT © 2026 Foreverwonder
