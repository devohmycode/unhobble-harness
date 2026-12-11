# unhobble-harness

A skill that audits an agent harness and removes the structure that now holds recent Claude models back. It keeps the guardrails, writes a short report, applies only the changes you approve, and measures the effect when you have evals.

[Lire en français](README.fr.md)

Each Claude generation does better with less structure. Instructions, fixed steps, narrow tools and tight budgets added to patch an older model now cost tokens without improving accuracy. This skill turns the ideas of the article [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/) (Lance Martin, December 2026) into a repeatable audit.

## What it checks

| Target | Files read |
| --- | --- |
| Claude Code configuration | `CLAUDE.md` chain, `.claude/skills/*/SKILL.md`, `.claude/agents/*.md`, hooks in `settings*.json`, output styles |
| Custom agents (Agent SDK, Claude API) | System prompts, tool definitions, agent loop, call parameters (`max_tokens`, thinking, `effort`, timeouts), subagents |

It looks for eleven patterns, among them: "double-check your work" rituals, a reviewer after every step, written reasoning demanded in tags or a `think` tool, fixed step-by-step processes, narrow overlapping tools, mandatory delegation to subagents, token budgets too small for a model that always thinks, a timeout the model cannot see, and emphasis words such as IMPORTANT, MUST or ALWAYS.

It never removes a guardrail: human approvals, security boundaries, hard limits used as a safety net, facts about the environment, project conventions or external constraints. Each rule it keeps is listed in the report with its reason.

## Install

With the [skills CLI](https://www.npmjs.com/package/skills), for the current project:

```bash
npx skills add devohmycode/unhobble-harness
```

For all your projects, add `-g`:

```bash
npx skills add devohmycode/unhobble-harness -g
```

Or as a Claude Code plugin (the skill then shows as `unhobble-harness:unhobble-harness`; use one way or the other, not both):

```text
/plugin marketplace add devohmycode/unhobble-harness
/plugin install unhobble-harness@unhobble-harness
```

The scanner needs Python 3.8 or later, standard library only.

## Use

Ask in plain words, for example:

- "Does our CLAUDE.md hold the model back now that we moved to Opus 5.5?"
- "Audit the harness in `support_agent/` and apply the fixes, I'll review the diff."
- "Quick audit of `kyc_agent/`, report only."

Or type `/unhobble-harness`.

The skill then:

1. Frames the audit: targets, model in use, existing evals, report only or fixes.
2. Runs your evals once before any change, if you have some.
3. Points to the official audits (`/doctor prompt-audit` in Claude Code, `claude-api` skill audits) and merges their findings.
4. Runs `scripts/scan.py` to list candidate passages, then reads each one in context.
5. Sorts every candidate: guardrail (keep), information Claude cannot guess (keep, rewrite with its reason), patch for an old model weakness (remove).
6. Writes a short Markdown report: a one-sentence verdict, one action line per finding, then findings grouped as remove, rewrite and keep.
7. Applies the approved changes only, without changing business behaviour.
8. Runs the evals again and reverts what lowers the score.

The skill is written in English. It answers and writes its report in the user's language; quotes from audited files stay as written.

## Tests

- `python tests/test_scan.py` checks the scanner on the test fixtures.
- `tests/evals/` holds three end-to-end cases with their graders, in the layout `claude plugin eval` reads: a Claude Code config full of outdated structure, a Python support agent to fix in place, and a KYC agent that is almost clean, to catch over-cutting. The first case is in French on purpose: it checks that the report follows the user's language.

In our runs, on the two cases where both versions finished, the skill passed 97 % of the checks against 66.5 % without it, with reports three times shorter. Without the skill, the first case was refused twice by the model (see below).

One fixture asks the model to write out its reasoning before every tool call, on purpose. Recent models may refuse a request after reading it: that is the very problem the skill reports.

## License

[MIT](LICENSE). Based on the article "Unhobbling agent harnesses" by Lance Martin; the figures quoted in the skill come from that article's internal benchmark.
