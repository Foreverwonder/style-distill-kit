#!/usr/bin/env python3
"""
Configurable writing style & fidelity linter for AI-rewritten Markdown drafts.

Reads rules from a JSON style profile (--profile) and checks:
  1. Title hygiene (date prefixes, internal draft suffixes)
  2. Heading & Markdown flatness (nested x.x, Case-N numbering)
  3. Forbidden cliché / AI-slop / work-log phrases
  4. Absolute claims & compliance red flags
  5. Explicit L3 human-slot reservation hygiene
  6. Optional fidelity diff against --orig <original_draft.md>
     (numeric facts preserved, image counts preserved, anti-fabrication watchlist)

Usage:
  python scripts/audit_style.py <rewritten.md> [--orig <draft.md>] [--profile <profile.json>]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys


def strip_frontmatter(lines: list[str]) -> list[str]:
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return lines[i + 1 :]
    return lines


def extract_numbers(text: str) -> set[str]:
    return set(
        re.findall(
            r"\d+(?:\.\d+)?(?:%|％|x|X|倍|万|亿|元|块|美元|ms|s|min|hr|分钟|秒|小时|天|K|B|GB|MB|fps|帧)",
            text,
        )
    )


def parse_md(text: str):
    lines = strip_frontmatter(text.splitlines())
    title = ""
    headings: list[tuple[int, str]] = []
    prose_lines: list[tuple[int, str]] = []
    in_code = False

    for idx, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if s.startswith("# ") and not title:
            title = s[2:].strip()
            continue
        if re.match(r"^#{1,6}\s+", s):
            headings.append((idx, re.sub(r"^#{1,6}\s+", "", s).strip()))
            continue
        if s and not re.match(r"^!\[[^\]]*\]\([^)]+\)$", s):
            prose_lines.append((idx, s))

    return title, headings, prose_lines


def main() -> None:
    ap = argparse.ArgumentParser(description="Configurable style & fidelity linter for Markdown drafts")
    ap.add_argument("file", help="Path to rewritten Markdown draft")
    ap.add_argument("--orig", default="", help="Optional original draft Markdown for fidelity diff")
    ap.add_argument(
        "--profile",
        default=str(pathlib.Path(__file__).resolve().parent.parent / "templates" / "style-profile.example.json"),
        help="Path to JSON style profile",
    )
    ap.add_argument("--strict", action="store_true", help="Exit code 2 if any hard issues are found")
    args = ap.parse_args()

    path = pathlib.Path(args.file)
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        sys.exit(1)

    profile = json.loads(pathlib.Path(args.profile).read_text(encoding="utf-8-sig"))
    text = path.read_text(encoding="utf-8-sig")
    title, headings, prose_lines = parse_md(text)
    prose_text = "\n".join(t for _, t in prose_lines)

    slot_prefix = profile.get("slot_prefix", "[AUTHOR_SLOT:")
    max_len = int(profile.get("paragraph_max_chars", 115))
    slots = [t for _, t in prose_lines if slot_prefix in t]
    imgs = re.findall(r"!\[[^\]]*\]\([^)]+\)", text)
    han_count = len(re.findall(r"[\u4e00-\u9fff]", prose_text))
    word_count = len(re.findall(r"[A-Za-z0-9]+", prose_text))

    hard = 0
    soft = 0

    print(f"=== STYLE AUDIT ({profile.get('profile_name', 'custom')}): {path.name} ===")
    print(f"TITLE: {title or '(missing H1)'}")
    print(f"STATS: {han_count} CJK chars / {word_count} Latin words | headings={len(headings)} | imgs={len(imgs)} | L3_slots={len(slots)}")

    # 1. Title
    if title:
        for rule in profile.get("bad_title_patterns", []):
            if re.search(rule["pattern"], title, re.IGNORECASE):
                print(f"  [HARD] Title ({rule['label']}): {title}")
                hard += 1
    else:
        print("  [SOFT] Missing H1 title line (# ...)")
        soft += 1

    # 2. Heading flatness
    for ln, h in headings:
        for rule in profile.get("nested_heading_patterns", []):
            if re.search(rule["pattern"], h, re.IGNORECASE):
                print(f"  [SOFT] Heading L{ln} ({rule['label']}): {h}")
                soft += 1

    # 3. Forbidden / cliché phrases
    for rule in profile.get("forbidden_phrase_patterns", []):
        pat = re.compile(rule["pattern"], re.IGNORECASE)
        for ln, t in prose_lines:
            if slot_prefix in t:
                continue
            m = pat.search(t)
            if m:
                print(f"  [SOFT] Phrase L{ln} ({rule['label']}): '{m.group(0)}'")
                soft += 1

    # 4. Absolute words & compliance
    for w in profile.get("absolute_words", []):
        if w.lower() in prose_text.lower():
            print(f"  [SOFT] Absolute claim word: '{w}'")
            soft += 1
    for w in profile.get("compliance_red_flags", []):
        if w.lower() in prose_text.lower():
            print(f"  [HARD] Compliance red flag: '{w}'")
            hard += 1

    # 5. Paragraph length sweet spot
    long_paras = [(i, len(t)) for i, t in prose_lines if len(t) > max_len and slot_prefix not in t]
    if long_paras:
        print(f"  [SOFT] {len(long_paras)} paragraphs exceed {max_len} chars (e.g., L{long_paras[0][0]}={long_paras[0][1]}c)")
        soft += len(long_paras)

    # 6. Fidelity diff against --orig
    if args.orig:
        orig_path = pathlib.Path(args.orig)
        if orig_path.exists():
            orig_text = orig_path.read_text(encoding="utf-8-sig")
            orig_nums = extract_numbers(orig_text)
            new_nums = extract_numbers(text)
            added = sorted(new_nums - orig_nums)
            dropped = sorted(orig_nums - new_nums)
            if added:
                print(f"  [HARD] Numbers introduced not in original draft: {added}")
                hard += len(added)
            if dropped:
                print(f"  [SOFT] Numbers dropped from original draft: {dropped}")
                soft += 1
            for w in profile.get("fabrication_watchlist", []):
                if w.lower() in prose_text.lower() and w.lower() not in orig_text.lower():
                    print(f"  [HARD] Possible fabricated L3 biography detail: '{w}'")
                    hard += 1
            orig_imgs = len(re.findall(r"!\[[^\]]*\]\([^)]+\)", orig_text))
            if orig_imgs and len(imgs) != orig_imgs:
                print(f"  [SOFT] Image count changed: orig={orig_imgs} -> new={len(imgs)}")
                soft += 1

    print(f"--- RESULT: hard_issues={hard}, soft_warnings={soft} ---")
    if args.strict and hard > 0:
        sys.exit(2)


if __name__ == "__main__":
    main()
