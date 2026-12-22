# Bounded Dual-Subagent Review Loop & Hold-Out A/B Eval Protocol

To avoid endless nitpicking, cliché overfitting, or factual drift during AI style transfer, run **orthogonal dual-subagent review (capped at 2–3 rounds)** for daily drafts and **hold-out blind A/B tests** when upgrading your skill rules.

## 1. Online Draft Loop (Max 3 Rounds)

### Strict Role Separation
1. **Generator (Main Agent)**: produces draft v1, runs `scripts/audit_style.py --orig <draft> --profile <profile> --strict`, and makes **surgical line-level edits** only.
2. **Critic A — Style Blind Critic**:
   - **Isolation**: receives ONLY the rewritten draft + 1–2 short voice anchors. **Never show the original draft.**
   - **Task**: score 5 dimensions (1–10): Title Hook, Scannability/Flatness, Signal-to-Noise Pruning, Natural Voice Restraint (penalize forced catchphrases!), and Ready-to-Publish Feel + L3 slot restraint.
   - **Output**: at most 6 concrete out-of-character excerpts with exact one-line fixes, plus `PASS` (`<= 2` flaws and avg `>= 8.0`) or `REVISE`.
3. **Auditor B — Fidelity & Safety Auditor**:
   - **Input**: original draft + rewritten draft + `audit_style.py` output.
   - **Task**: check 4 red lines only (no subjective style critiques):
     1. Every hard number, benchmark, version, and claim matches the original draft.
     2. Core prompts, quotes, and media placeholders remain intact and aligned.
     3. Zero fabricated L3 personal stories, affiliations, or fake links (must use `[AUTHOR_SLOT: ...]`).
     4. Compliance & privacy hygiene (no financial guarantees, secrets, or internal notes).
   - **Output**: `PASS` (0 red-line issues) or `FAIL` with exact line citations.

### Stop Condition
- **Deliver immediately** when Auditor B = `PASS` AND Critic A = `PASS`.
- **Hard cap at 3 rounds** (`v1 -> v2 -> v3`): if minor subjective disagreement remains at round 3 with 0 fidelity errors, stop and list the 1–2 optional suggestions under an Editor Notes block.

## 2. Offline Skill Upgrade (Hold-Out Blind A/B Eval)

1. Split your paired corpus into **Training (~80%)** and **Hold-out (~20%, at least 3–5 pairs across topics)**.
2. Never paste hold-out phrasing into your skill rules or few-shot cards.
3. Generate blind rewrites from hold-out raw drafts using the full online loop.
4. Run `scripts/prep_blind_ab.py` to strip headers, fixed signatures, and `[AUTHOR_SLOT: ...]` tags, and randomly assign `Version_X.md` / `Version_Y.md`.
5. Score both versions with an isolated judge LLM, reveal `answer_key.json`, and fix only recurring systematic flaws.
