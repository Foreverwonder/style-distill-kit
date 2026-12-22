# How to Distill a Custom Writing Skill from Paired Diffs

Most prompt engineers only show an LLM final published articles. That loses the most valuable signal: **what the human editor deleted, reordered, flattened, and rewrote.**

## Step-by-Step Distillation Recipe

1. **Collect 15–20 paired examples**: `(raw_draft.md, final_published.md)` covering multiple article archetypes (e.g., product review, workflow tutorial, opinion piece).
2. **Hold out 3–5 pairs immediately** for zero-leakage blind evaluation (`prep_blind_ab.py`).
3. **Run programmatic diffs** on the training pairs and tag every edit into:
   - **L1 (Voice / Rhythm)**: paragraph length distribution, punctuation, favorite transitions, banned AI clichés, title transformations.
   - **L2 (Structure / Pruning)**: sections deleted entirely, headings flattened from `1.1 / Case 1` to plain phrases, where the main result moved (e.g., into the opening 3 lines).
   - **L3 (Identity / Private Context)**: paragraphs the author added from personal memory, private contacts, hardware bills, or past-post promos → convert these into slot types (`[AUTHOR_SLOT: personal anecdote]`, `[AUTHOR_SLOT: past post link]`), **never** hardcode them as reusable facts.
4. **Encode deterministic checks** into a JSON profile (`templates/style-profile.example.json`) so `scripts/audit_style.py` catches regressions automatically before LLM review.
5. **Run blind A/B eval** before and after each rule change. Only keep rules that measurably improve hold-out scores without creating forced catchphrase overfitting.
