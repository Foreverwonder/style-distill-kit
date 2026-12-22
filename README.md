# style-distill-kit（开源通用框架版 / Open-Source Framework Edition）

> **把「草稿 → 成稿」改稿对照蒸馏为可验证、不编造私货的 AI 写作 Agent Skill 通用工程框架**
>
> *A domain-agnostic framework for distilling any writer's editing voice from paired (draft -> published) diffs into an AI Agent Skill—with L1/L2/L3 slot separation, a configurable style & fidelity linter, a bounded dual-subagent review loop, and zero-leakage A/B blind evaluation.*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-green.svg)](scripts/audit_style.py)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-orange.svg)](SKILL.md)

本仓库是完全脱敏泛化后的**开源通用框架版（Open-Source Framework Edition）**，**不包含任何具体博主语料、私人文章或评测原稿**，只开源经过实践验证的方法论、可配置体检脚本与防泄漏双盲评测工具。

---

## 核心工程设计

```mermaid
flowchart LR
  P["Paired Diffs\n(draft -> published)"] --> D["Distill L1 / L2 Rules\n+ L3 Slot Types"]
  D --> J["style-profile.json"]
  R["New Raw Draft"] --> G["Generator Agent\n(Reserves [AUTHOR_SLOT])"]
  J --> L["scripts/audit_style.py\n(--orig fidelity diff)"]
  G --> L
  L --> Loop["Bounded Dual-Subagent Loop\n(max 2-3 rounds)"]
  Loop --> A["Critic A: Style Blind Critic\n(no original draft)"]
  Loop --> B["Auditor B: Fidelity & Safety\n(checks numbers + zero fabrication)"]
  A & B --> Out["Ready-to-Edit Draft"]
```

- **L1 / L2 / L3 严格分层**：L1（语言节奏）和 L2（结构删冗）全力还原；L3（个人经历、人脉、自有项目、旧文卡片）严禁编造，一律留出 `[AUTHOR_SLOT: ...]` 槽位。
- **可配置自动化体检脚本**（[`scripts/audit_style.py`](scripts/audit_style.py)）：通过 JSON 配置文件校验标题、层级扁平度、AI 陈词滥调、绝对化用词、合规红线，并通过 `--orig` 自动对比硬数字增删与虚构细节。
- **零泄漏 A/B 盲测清洗工具**（[`scripts/prep_blind_ab.py`](scripts/prep_blind_ab.py)）：自动剥离 front matter、固定署名尾注、`[AUTHOR_SLOT]` 占位符，修复富文本跨行断词，随机洗牌生成 `Version_X.md` / `Version_Y.md` 与 `answer_key.json`。
- **双子代理有界 Loop 协议**（[`templates/subagent-loop-protocol.md`](templates/subagent-loop-protocol.md)）：严格正交隔离「风格盲测官」与「事实保真审计官」，最多 3 轮强制收敛。

## 快速开始

```bash
git clone https://github.com/Foreverwonder/style-distill-kit.git
cd style-distill-kit

# 1. 对样例运行风格与事实保真体检（含 --orig 原稿对比）
python scripts/audit_style.py examples/sample-rewritten.md \
  --orig examples/sample-draft.md \
  --profile templates/style-profile.example.json --strict

# 2. 准备留出集零泄漏 A/B 盲测样本
python scripts/prep_blind_ab.py \
  --real path/to/published.md \
  --gen path/to/ai_rewrite.md \
  --profile templates/style-profile.example.json \
  --out blind_out/pair01 --seed 42
```

## 隐私与版权说明

- 本仓库仅提供通用方法论与脚本，所有示例（`examples/`、`templates/`）均为虚构示范数据。
- 使用你自己的稿件蒸馏时，请遵守对应作者与平台的版权及授权边界，切勿公开未经授权的语料库。

## English TL;DR

**`style-distill-kit`** turns paired `(draft -> published)` editing diffs into verifiable AI ghostwriting skills without fabricating personal anecdotes. It ships a JSON-configurable style & fidelity linter (`scripts/audit_style.py`), a zero-leakage A/B blind-test anonymizer (`scripts/prep_blind_ab.py`), the L1/L2/L3 slot-reservation contract, and a bounded 2–3 round dual-subagent review protocol. Zero proprietary corpora included.

**License**: MIT © 2026 Foreverwonder
