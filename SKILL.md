---
name: style-distill-kit
description: Reusable engineering framework for distilling any target author's editing voice from paired (draft -> published) articles into an AI Agent Skill, complete with L1/L2/L3 separation, configurable style linting, bounded dual-subagent review loop, and zero-leakage A/B blind evaluation.
---

# style-distill-kit

A domain-agnostic **Writing Style Distillation Framework** for turning 15–20 pairs of `(raw draft -> final published article)` into a verifiable, non-hallucinating ghostwriting Agent Skill.

## The L1 / L2 / L3 Layer Contract (Core Insight)

Instead of vaguely asking an LLM to "write like X", split every edit into three explicit layers:

| Layer | What belongs here | AI Agent rule |
|---|---|---|
| **L1 · Voice & Rhythm** | Title hooks, paragraph length sweet spot, transitions, banned clichés, punctuation habits | **Reproduce faithfully** |
| **L2 · Pruning & Structure** | Heading flatness, reordering examples, trimming work-log tangents, opening hook | **Reproduce faithfully** |
| **L3 · Personal Anecdotes & Identity** | Real bio details, friend stories, private benchmarks, promo cards, past article links | **NEVER fabricate — leave `[AUTHOR_SLOT: ...]`** |

This single separation prevents the #1 failure mode of AI ghostwriting: confidently inventing fake personal stories that damage the author's credibility.

## 4-Step Workflow

1. **Distill rules from paired diffs** → follow [`templates/distillation-guide.md`](templates/distillation-guide.md) and encode measurable checks into a JSON profile (see [`templates/style-profile.example.json`](templates/style-profile.example.json)).
2. **Rewrite draft + reserve L3 slots** → apply L1 + L2 rules while preserving every factual number, quote, and image placeholder from the source draft.
3. **Run automated style & fidelity linter**:
   ```bash
   python scripts/audit_style.py rewritten.md --orig original_draft.md --profile your-profile.json --strict
   ```
4. **Run bounded dual-subagent review loop (max 2–3 rounds)** → follow [`templates/subagent-loop-protocol.md`](templates/subagent-loop-protocol.md):
   - **Critic A (Style Blind Critic)**: sees ONLY the rewritten draft + 1–2 style anchors (never the original draft).
   - **Auditor B (Fidelity & Safety Auditor)**: sees original draft + rewritten draft + linter output; enforces numeric accuracy, L3 zero-fabrication, and compliance.

## Evaluating Skill Upgrades (Zero-Leakage A/B Blind Test)

Always hold out 3–5 paired articles that are **never** placed into rules or few-shot examples. Strip metadata and slot tags before judging:

```bash
python scripts/prep_blind_ab.py \
  --real holdout_published.md \
  --gen holdout_ai_rewrite.md \
  --profile your-profile.json \
  --out blind_out/pair01 \
  --seed 42
```

Send `Version_X.md` and `Version_Y.md` to an isolated judge LLM, then compare against `answer_key.json`.
