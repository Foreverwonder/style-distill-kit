#!/usr/bin/env python3
"""
Zero-leakage A/B blind-test anonymizer for evaluating AI writing style skills.

Strips identifying metadata and scraper artifacts from both a real published
article and an AI rewrite so an isolated judge LLM compares L1/L2 prose fairly:
  - YAML front matter & header metadata (Author / Date / Source / 公众号 / 发布时间)
  - Configurable trailing boilerplate / fixed signatures (--profile cut_markers)
  - AI explicit human-slot lines (e.g. `[AUTHOR_SLOT: ...]`)
  - Image/video URLs normalized to uniform `[IMAGE]` / `[VIDEO]`
  - Optional rich-text single-line highlight span-break stitching

Usage:
  python scripts/prep_blind_ab.py --real <published.md> --gen <ai_rewrite.md> --out <out_dir> [--seed 42]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import random
import re

DEFAULT_CUT_MARKERS = [
    "Thanks for reading!",
    "Subscribe for more",
    "If you enjoyed this",
]
END_PUNCT = tuple("。！？!?~～：:」”\"）)]】.…")


def strip_frontmatter(text: str) -> str:
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return "\n".join(lines[i + 1 :]).lstrip()
    return text


def stitch_span_breaks(text: str) -> str:
    blocks = re.split(r"\n{2,}", text)
    fixed_blocks = []
    for blk in blocks:
        sub = blk.splitlines()
        if len(sub) <= 1:
            fixed_blocks.append(blk)
            continue
        merged = [sub[0]]
        for ln in sub[1:]:
            prev = merged[-1]
            s_prev, s_cur = prev.strip(), ln.strip()
            is_special = (
                s_cur.startswith(("#", "-", "*", ">", "["))
                or bool(re.match(r"^\d+[.、]", s_cur))
                or s_prev.startswith(("#", "[IMAGE]", "[VIDEO]"))
            )
            if not is_special and (
                (len(s_prev) <= 6 and not s_prev.endswith(END_PUNCT))
                or (len(s_cur) <= 6 and not s_prev.endswith(END_PUNCT))
                or (bool(re.search(r"[A-Za-z0-9]$", s_prev)) and bool(re.match(r"^[A-Za-z0-9]", s_cur)))
            ):
                merged[-1] = prev.rstrip() + s_cur
            else:
                merged.append(ln)
        fixed_blocks.append("\n".join(merged))
    return "\n\n".join(fixed_blocks)


def clean_published(text: str, cut_markers: list[str]) -> str:
    text = strip_frontmatter(text)
    cleaned_lines = []
    for i, ln in enumerate(text.splitlines()):
        if i < 15 and re.match(
            r"^\s*(?:>\s*)?(?:\*\*)?(?:Author|Date|Source|URL|公众号|发布时间|原文链接|来源|作者|发布日期)(?:\*\*)?\s*[：:]",
            ln,
            re.IGNORECASE,
        ):
            continue
        if i < 15 and ln.strip() == "---":
            continue
        cleaned_lines.append(ln)

    cut_idx = len(cleaned_lines)
    for i, ln in enumerate(cleaned_lines):
        if any(m in ln for m in cut_markers) and i > len(cleaned_lines) * 0.65:
            cut_idx = i
            break
    out = "\n".join(cleaned_lines[:cut_idx]).strip()
    out = re.sub(r"!\[[^\]]*\]\([^)]+\)", "[IMAGE]", out)
    return stitch_span_breaks(out)


def clean_ai_draft(text: str, slot_prefix: str) -> str:
    text = strip_frontmatter(text)
    out = []
    for ln in text.splitlines():
        if re.match(r"^\s*(?:##\s*)?(?:Editor Notes|交稿附注|【交稿附注)", ln, re.IGNORECASE):
            break
        if slot_prefix and ln.strip().startswith(slot_prefix):
            continue
        out.append(ln)
    cleaned = "\n".join(out).strip()
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return re.sub(r"!\[[^\]]*\]\([^)]+\)", "[IMAGE]", cleaned)


def main() -> None:
    ap = argparse.ArgumentParser(description="Prepare zero-leakage A/B blind test pair")
    ap.add_argument("--real", required=True, help="Path to real published article")
    ap.add_argument("--gen", required=True, help="Path to AI rewritten draft")
    ap.add_argument("--out", required=True, help="Output directory")
    ap.add_argument("--profile", default="", help="Optional JSON style profile for cut_markers / slot_prefix")
    ap.add_argument("--seed", type=int, default=42, help="Random seed for X/Y swap")
    args = ap.parse_args()

    cut_markers = list(DEFAULT_CUT_MARKERS)
    slot_prefix = "[AUTHOR_SLOT:"
    if args.profile:
        prof = json.loads(pathlib.Path(args.profile).read_text(encoding="utf-8-sig"))
        cut_markers = prof.get("cut_markers", cut_markers)
        slot_prefix = prof.get("slot_prefix", slot_prefix)

    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    real_clean = clean_published(pathlib.Path(args.real).read_text(encoding="utf-8-sig"), cut_markers)
    gen_clean = clean_ai_draft(pathlib.Path(args.gen).read_text(encoding="utf-8-sig"), slot_prefix)

    rng = random.Random(args.seed)
    if rng.random() < 0.5:
        mapping = {"Version_X": "PUBLISHED_HUMAN", "Version_Y": "AI_REWRITE"}
        (out_dir / "Version_X.md").write_text(real_clean, encoding="utf-8")
        (out_dir / "Version_Y.md").write_text(gen_clean, encoding="utf-8")
    else:
        mapping = {"Version_X": "AI_REWRITE", "Version_Y": "PUBLISHED_HUMAN"}
        (out_dir / "Version_X.md").write_text(gen_clean, encoding="utf-8")
        (out_dir / "Version_Y.md").write_text(real_clean, encoding="utf-8")

    (out_dir / "answer_key.json").write_text(json.dumps(mapping, indent=2), encoding="utf-8")
    print(f"Prepared {out_dir} | X={mapping['Version_X']} | Y={mapping['Version_Y']}")


if __name__ == "__main__":
    main()
