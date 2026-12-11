#!/usr/bin/env python3
"""Find passages of an agent harness that may be holding the model back.

Usage:
    python scan.py PATH [PATH ...] [--max-per-file N] [--json]

Walks files and folders (md, txt, py, ts, js, json, yaml, toml...), skips .git,
node_modules, virtual environments and build folders, and any file that carries
"unhobble-scan: ignore" in its first 15 lines.

Prints candidates grouped by family. They are leads to judge in context, not
verdicts: a NEVER in capitals may protect a secret. Patterns cover English and
French wording.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

EXTS = {
    ".md", ".mdx", ".txt", ".py", ".ts", ".tsx", ".js", ".mjs", ".cjs",
    ".json", ".jsonc", ".yaml", ".yml", ".toml", ".prompt", ".j2", ".jinja",
}
SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist",
    "build", ".next", ".cache", "target", ".mypy_cache", ".pytest_cache",
}
IGNORE_MARK = "unhobble-scan: ignore"
MAX_FILE_BYTES = 1_000_000

# (family, code, compiled pattern, note)
RULES: list[tuple[str, str, re.Pattern[str], str]] = [
    ("emphasis", "caps", re.compile(
        r"\b(IMPORTANT|CRITICAL|CRUCIAL|MANDATORY|MUST|NEVER|ALWAYS|"
        r"OBLIGATOIRE|IMP[ÉE]RATIF|JAMAIS|TOUJOURS|ABSOLUMENT|INTERDIT)\b"),
     "emphasis word in capitals"),
    ("emphasis", "exclamations", re.compile(r"!{2,}"), "repeated exclamation marks"),
    ("emphasis", "caution", re.compile(
        r"(?i)(be (extra|very|extremely|especially) careful|"
        r"sois (tr[èe]s|extr[êe]mement|particuli[èe]rement) (prudent|attentif|vigilant)|"
        r"redouble de (prudence|vigilance))"),
     "general caution instruction"),
    ("verification", "ritual", re.compile(
        r"(?i)(double[- ]check|re-?check|verify your (work|answer|output)|"
        r"check your work|rev[ée]rifie|v[ée]rifie (deux fois|[àa] nouveau|ton travail|tes r[ée]ponses)|"
        r"relis(-toi| ton travail| ta r[ée]ponse)|re-?look[- ]?up)"),
     "verification ritual"),
    ("verification", "per-step-review", re.compile(
        r"(?i)((after|before) (each|every) (step|tool call|tool use|action|edit|change)|"
        r"(apr[èe]s|avant) chaque ([ée]tape|appel|action|modification|[ée]dition|outil))"
        r".{0,100}(review|check|verif|v[ée]rif|relir|relecture|valid|evaluat|[ée]valu)"),
     "review after every step"),
    ("verification", "per-step-review", re.compile(
        r"(?i)(review|check|verif|v[ée]rif|relir|relecture|valid|evaluat|[ée]valu).{0,60}"
        r"((after|for) (each|every) (step|tool call|tool use|action|edit)|"
        r"(apr[èe]s|pour) chaque ([ée]tape|appel|action|modification|[ée]dition))"),
     "review after every step"),
    ("reasoning", "tags", re.compile(
        r"(?i)<\s*/?\s*(thinking|think|brainstorm|scratchpad|reasoning|r[ée]flexion|"
        r"reflection|analysis|analyse)\s*>"),
     "reasoning tags required"),
    ("reasoning", "step-by-step", re.compile(
        r"(?i)(think step[- ]by[- ]step|let'?s think|r[ée]fl[ée]chis ([ée]tape par [ée]tape|pas [àa] pas)|"
        r"(explain|write out|show) your reasoning|"
        r"explique ton raisonnement|[ée]cris ton raisonnement|d[ée]taille ton raisonnement)"),
     "scripted reasoning"),
    ("reasoning", "think-tool", re.compile(
        r"""(?i)["']?name["']?\s*[:=]\s*["'](think|reflect|scratchpad|brainstorm|reason)["']"""),
     "dedicated thinking tool"),
    ("reasoning", "think-tool", re.compile(
        r"(?i)\b(use|call|utilise|appelle|passe par)\b[^.\n]{0,25}`?\b(think|reflect|scratchpad|brainstorm)\b`?"),
     "instruction to use a thinking tool"),
    ("reasoning", "thinking-off", re.compile(
        r"""(?i)(thinking["']?\s*[:=]\s*(\{[^}]*["']type["']\s*:\s*["']disabled["']|false|none|null)|"""
        r"""["']type["']\s*:\s*["']disabled["'])"""),
     "thinking disabled"),
    ("process", "numbered-steps", re.compile(
        r"(?i)^\s*(#+\s*)?(\*\*)?(step|[ée]tape)\s*\d+\b"),
     "imposed numbered step"),
    ("process", "follow-steps", re.compile(
        r"(?i)(always follow (these|the following|this)|follow (this|these) (exact )?(steps|process|procedure)|"
        r"suis (toujours |scrupuleusement |exactement )?(ces|les|cette) ([ée]tapes|proc[ée]dure|processus))"),
     "fixed process"),
    ("delegation", "forced", re.compile(
        r"(?i)((must|always|systematically) (delegate|hand off|use the [\w-]+ (agent|subagent))|"
        r"d[ée]l[èe]gue (toujours|syst[ée]matiquement|obligatoirement)|"
        r"tu dois (d[ée]l[ée]guer|passer par l'agent|utiliser l'agent|confier)|"
        r"(toute|chaque) (recherche|t[âa]che|question|lecture)[^.\n]{0,60}(agent|sous-agent)|"
        r"(every|all|any) (search|research|lookup|task)[^.\n]{0,60}(must|should) (go|be sent|be delegated) to)"),
     "forced delegation"),
    ("resources", "timeout", re.compile(
        r"""(?i)\b(?:\w+_)?(timeout|deadline|time_limit|max_duration|max_seconds|max_time|d[ée]lai_max)(?:_\w+)?["']?\s*[:=]"""),
     "timeout: is the elapsed time shown to the model?"),
]

BUDGET_RE = re.compile(
    r"""(?i)\b(\w*(?:max_?tokens|max_output_tokens|budget_?tokens|tokens?_?budget|token_?limit)\w*)"""
    r"""["']?\s*[:=]\s*(\d[\d_]*)""")
BUDGET_THRESHOLD = 8000

TOOL_NAME_RE = re.compile(r"""["']?name["']?\s*[:=]\s*["']([a-z][a-z0-9_]{2,})["']""")
TOOL_FILE_HINT = re.compile(r"input_schema|inputSchema|\"parameters\"|@tool|tool\(|\btools\s*=")
API_CALL_RE = re.compile(r"messages\.create|messages\.stream|beta\.messages|query\(|ClaudeSDKClient|Anthropic\(")
EFFORT_RE = re.compile(r"\beffort\b")
CLOCK_RE = re.compile(r"(?i)elapsed|temps [ée]coul[ée]|time_?left|remaining_?time|temps restant")
LOOKUP_PREFIX = re.compile(r"^(get|fetch|lookup|look_up|find|search|read|load|retrieve|query|list)_(.+)$")
MESSAGE_PREFIX = re.compile(r"^(send|post|notify|message|alert|ping|email|slack)(_|$)")


def iter_files(paths: list[str]):
    for raw in paths:
        p = Path(raw).expanduser()
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in p.rglob("*"):
                if f.is_file() and f.suffix.lower() in EXTS and not any(part in SKIP_DIRS for part in f.parts):
                    yield f
        else:
            print(f"(not found: {raw})", file=sys.stderr)


def read_text(f: Path) -> str | None:
    try:
        if f.stat().st_size > MAX_FILE_BYTES:
            return None
        text = f.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    head = "\n".join(text.splitlines()[:15])
    if IGNORE_MARK in head:
        return None
    return text


def excerpt(line: str, width: int = 110) -> str:
    s = " ".join(line.strip().split())
    return s if len(s) <= width else s[: width - 1] + "…"


def tool_overlaps(names: list[str]) -> list[str]:
    groups: dict[str, list[str]] = defaultdict(list)
    for n in names:
        m = LOOKUP_PREFIX.match(n)
        if m:
            noun = m.group(2).split("_")[0]
            groups[noun].append(n)
        elif MESSAGE_PREFIX.match(n):
            groups["messaging"].append(n)
    return [f"{noun}: {', '.join(sorted(set(v)))}" for noun, v in groups.items() if len(set(v)) >= 2]


def scan(paths: list[str], max_per_file: int):
    hits: dict[str, list[dict]] = defaultdict(list)
    omitted: dict[str, int] = defaultdict(int)
    tools: list[dict] = []
    notes: list[dict] = []
    scanned = 0
    for f in iter_files(paths):
        text = read_text(f)
        if text is None:
            continue
        scanned += 1
        name = str(f)
        per_rule: dict[str, int] = defaultdict(int)
        clock_shown = bool(CLOCK_RE.search(text))
        for i, line in enumerate(text.splitlines(), 1):
            seen_codes = set()
            for family, code, rx, note in RULES:
                if code in seen_codes or not rx.search(line):
                    continue
                if code == "timeout" and clock_shown:
                    continue  # the file already shows elapsed or remaining time
                seen_codes.add(code)
                key = f"{family}/{code}"
                per_rule[key] += 1
                if per_rule[key] > max_per_file:
                    omitted[key] += 1
                    continue
                hits[family].append({"file": name, "line": i, "code": code, "note": note, "excerpt": excerpt(line)})
            for m in BUDGET_RE.finditer(line):
                value = int(m.group(2).replace("_", ""))
                if value < BUDGET_THRESHOLD:
                    hits["resources"].append({
                        "file": name, "line": i, "code": "low-budget",
                        "note": f"{m.group(1)} = {value} (< {BUDGET_THRESHOLD}): enough for a model that thinks?",
                        "excerpt": excerpt(line)})
        if TOOL_FILE_HINT.search(text):
            names = sorted(set(TOOL_NAME_RE.findall(text)))
            if len(names) >= 2:
                tools.append({"file": name, "names": names, "overlaps": tool_overlaps(names)})
        if API_CALL_RE.search(text) and not EFFORT_RE.search(text):
            notes.append({"file": name, "note": "API call without an effort parameter"})
    return scanned, hits, omitted, tools, notes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--max-per-file", type=int, default=6,
                    help="candidates shown per rule and per file (default 6)")
    ap.add_argument("--json", action="store_true", help="JSON output")
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

    scanned, hits, omitted, tools, notes = scan(args.paths, args.max_per_file)

    if args.json:
        print(json.dumps({"files": scanned, "candidates": hits, "omitted": omitted,
                          "tools": tools, "notes": notes}, ensure_ascii=False, indent=1))
        return 0

    total = sum(len(v) for v in hits.values())
    print(f"# Candidates to judge in context — {scanned} files read, {total} candidates\n")
    order = ["verification", "reasoning", "process", "delegation", "resources", "emphasis"]
    for family in order + [f for f in hits if f not in order]:
        items = hits.get(family)
        if not items:
            continue
        print(f"## {family} ({len(items)})")
        for h in items:
            print(f"- {h['file']}:{h['line']} [{h['code']}] {h['excerpt']}")
        print()
    if tools:
        print("## declared tools (judge the overlaps)")
        for t in tools:
            print(f"- {t['file']}: {', '.join(t['names'])}")
            for o in t["overlaps"]:
                print(f"    possible overlap — {o}")
        print()
    if notes:
        print("## file-level notes")
        for n in notes:
            print(f"- {n['file']}: {n['note']}")
        print()
    if omitted:
        print("## omitted (per-file cap reached)")
        for k, v in sorted(omitted.items()):
            print(f"- {k}: {v} more")
    if total == 0 and not tools and not notes:
        print("No candidates. Still read the agent loop and the tool definitions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
