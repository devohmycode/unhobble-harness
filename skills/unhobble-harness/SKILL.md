---
name: unhobble-harness
description: Audits an agent harness to remove the structure that holds recent Claude models back, then rewrites the approved passages and measures the effect. Covers Claude Code configuration (CLAUDE.md, skills, subagents, hooks) and custom agents (Agent SDK, Claude API — system prompts, tools, agent loop, budgets, subagents). Finds verification rituals, review after every step, forced written reasoning, fixed step-by-step processes, narrow overlapping tools, forced delegation, undersized budgets, missing clock and emphasis words (IMPORTANT, MUST, ALWAYS), without touching guardrails. Answers and writes the report in the user's language. Use it whenever the user wants to slim down, simplify or "unhobble" a system prompt, a CLAUDE.md, a skill or an agent, wonders whether their instructions still help after a model change, migrates to a newer Claude model, or finds their agent expensive, slow or rigid — even without saying "unhobbling" or "audit".
---

<!-- unhobble-scan: ignore -->

# Unhobble an agent harness

Each Claude generation does better with less structure. Instructions, fixed steps,
specialised tools and budgets added to patch an older model's weaknesses now cost
tokens without improving accuracy, and sometimes force the model into a worse
method than its own. The goal of this skill: **remove the structure that no longer
helps, keep the structure that protects, and prove it with a measurement**.

The real risk of such an audit is overzealousness. A rule that carries a fact
Claude cannot guess, a project convention, a human approval or a security limit
is not "useless structure". Cutting it breaks something. Every finding therefore
goes through the sorting of step 5.

The deliverable: a Markdown report, then the approved changes, then the
before/after measurement.

## Language

Answer the user and write the report in **the user's language**: the language of
their request, or of the conversation if the request is mixed. Translate the
report template's headings and labels into that language. Quotes from audited
files stay exactly as written, in their own language. Rewrites you propose for an
audited file follow that file's language, not the user's.

## Step 1 — Frame the audit

- **Targets.** Claude Code configuration: the instruction chain
  (`~/.claude/CLAUDE.md`, the project's and subfolders' `CLAUDE.md`,
  `CLAUDE.local.md`, files imported with `@`), `.claude/skills/*/SKILL.md`,
  `.claude/agents/*.md`, hooks in `settings*.json`, output styles. Custom harness:
  system prompts, tool definitions, agent loop, call parameters (`max_tokens`,
  `thinking`, `effort`, timeouts), subagents and their orchestration.
- **Model in use.** Note the model identifiers in code or settings. The guidance
  applies to the Claude 5 generation and later. For an older model, a small model
  or another vendor's model, structure may still pay off: mark findings "to
  measure" rather than "to remove".
- **Existing evals.** Look for an `evals/` folder, prompt tests, a set of
  reference tasks, a CI job that scores the agent. Note what you find.
- **Mode.** Default: report, then changes once approved. If the user asked for a
  report only, modify no file. If they asked to apply directly, fix then summarise.

## Step 2 — Baseline measurement

If evals exist, run them before any change and note score, cost (tokens or
dollars) and duration. It is the only way to know whether a removal helps: the
guidance does not fit every harness.

If there are none, do not build a factory. Propose 3 to 5 representative tasks in
the report as a mini-eval, and mark the gains "not measured".

## Step 3 — Official audits, as a complement

- Claude Code configuration: recent versions have a `/doctor prompt-audit`
  command. Claude cannot type it; suggest the user runs it and merge its output if
  they share it.
- Custom harness: if the `claude-api` skill offers `prompt-audit` or
  `harness-audit`, invoke it and merge its findings with yours. Otherwise carry on:
  this skill's catalogue covers the same ground.

## Step 4 — Find the candidates

Run the scanner on the targets:

```bash
python "<skill folder>/scripts/scan.py" <file-or-folder> [...]
```

It returns a compact list of candidates by family, the tool names per file and the
API calls without an `effort` parameter. These are **leads, not verdicts**: a
`NEVER` in capitals may protect a secret.

Then read each candidate in context (a few lines around it), and read what the
scanner cannot see:

- the agent loop: a reviewer called after every tool call? elapsed time shown to
  the model against the timeout? `max_tokens` consistent with a model that always
  thinks?
- the tool list: several narrow tools that overlap?
- subagents: mandatory delegation? roles copied from an org chart?
- hooks: an LLM review on every edit?
- an unattended run (cron, batch, CI) with no way to report an environment
  problem?

On a large set (dozens of skills), scan everything but read only the flagged
passages.

**If the API refuses a request right after you read an audited file** (a
`reasoning_extraction` error on recent models), that is the very symptom of an
instruction that demands written reasoning. Record it as a high-severity finding,
do not read that file in full again, and work from the scanner's excerpts. In the
report, paraphrase such an instruction instead of quoting it.

## Step 5 — Sort every candidate

Read `references/catalogue.md` now: for each anti-pattern it gives the signs, the
reason, when to keep the structure, and a typical rewrite.

For each candidate, ask three questions in order:

1. **Does it set a boundary?** Human approval, money, data, security, a hard limit
   used as a safety net. → **Keep.** At most, add why.
2. **Does it carry information Claude cannot guess?** An environment fact (a tool's
   or an OS's limit), a project convention or preference, a legal or third-party
   constraint, an order imposed from outside. → **Keep**, and **rewrite** only to
   say when the rule applies and why, if that is not already said. Remove the
   emphasis on the way.
3. **Does it compensate for a model weakness?** Forgetting to check, invisible
   reasoning, losing track, not finding a tool, assumed laziness. → **Remove**, or
   replace with the calibrated lever (`effort` parameter, completion criteria, a
   single final check, visible resources).

When torn between 2 and 3, choose "to measure": a rule kept by mistake costs a few
tokens, a rule cut by mistake can cause an incident.

**For every boundary you keep, check that it actually holds.** A ban written only
in the prompt, or a cap checked call by call that several calls get around,
deserves a line in "Other leads": unhobbling removes instructions, it must not
make a weak boundary look solid.

## Step 6 — Report

Write the report in Markdown, in the user's language. Put it where the project
keeps its reports (often `docs/reports/`, out of Git if the project wants that);
for a global configuration, in a temporary folder. If the project or the user has
a skill or an instruction for publishing reports (page, artifact, wiki), follow
it; otherwise the Markdown file is enough. The first line of the template below is
an invisible comment used by some publishing tools; keep it or drop it.

**Write for a busy reader who neither followed the audit nor read this skill.**
They must know what to do after the header and the "In short" list, then find in
each finding what they need to act without reopening the audited file. An exact
but dense report is useless: it will not be read.

- **Plain words, short sentences, one idea per sentence.** No term specific to
  this skill or its catalogue ("family", "sheet 3"): describe what the
  instruction does and what it costs.
- **A finding = a few lines**: where, what problem, what fix. Secondary technical
  remarks fit in one sentence under "To check", or go.
- **The verdict is one sentence.** Everything else goes in the "In short" list.
- **Figures from the article**: one per finding at most, presented as a result
  "on the article's benchmark", never as "measured": nothing is measured on the
  audited harness before step 8. The caveat (internal, simplified benchmark) once,
  in the header.
- **Announced numbers match the lists.** If the header says "5 rules kept", the
  "Keep" section lists five.
- **Each rule appears in one section only.** A kept rule whose emphasis alone is
  removed goes in "Rewrite", not also in "Keep". "In short" mentions it once.
- **No claim without a source.** A default value, an SDK version or an API
  behaviour you have not checked goes under "To check", phrased as a question.
- **Group by decision** — remove, rewrite, keep — : that is what the reader has
  to settle.
- **Order**: costliest first within each group.
- Aim for under 100 lines. Beyond that, shorten the "Problem" fields.

The "Keep" section matters as much as the others: it shows the audit did not cut
blindly and stops the next pass from flagging the same rules again. One line of
reason per rule is enough.

Template (translate headings and labels into the user's language):

```markdown
<!-- report-artefact {"lang":"en"} -->
# Structure audit — <harness name>
> <One-sentence verdict: yes or no, it holds the model back, and where.> <N> passages to remove or rewrite, <K> rules kept.

Model: … · Files read: … · Evals: <none, gains not measured | baseline score and cost> · Percentages quoted come from an internal, simplified benchmark: an order of magnitude, not a promise.

## In short
- **UH-01** — <the action in one line> (`file:line`)
- **UH-02** — …
- **Kept** — <the rules kept, in one line>

## Remove
### UH-01 · <what is wrong, said simply>
severity: high · size: S · action: remove
**Where.** `CLAUDE.md:42`
**Problem.** <1 to 3 sentences: what the instruction makes the model do, what it costs, why it no longer helps.>
**Fix.** Delete the line.
**To check.** <optional, one sentence>

## Rewrite
### UH-02 · …
severity: medium · size: S · action: rewrite
**Where.** …
**Problem.** …
**Fix.** Before: "…" → After: "…"

## Keep
### OK-01 · <rule kept>
action: keep
**Why.** <one sentence: boundary, environment fact, convention…>

## Other leads
- <what falls outside unhobbling — bug, robustness, weakly enforced boundary — one line each, nothing applied>

## Measurement
<the proposed mini-eval, or the before/after comparison>
```

Severity: **high** when the structure makes work fail or costs clearly (a budget
that cuts work short, a review on every call, written reasoning demanded);
**medium** for cost without gain (re-checking, emphasis, forced delegation);
**low** for noise. Size: S, M, L by the effort of the fix. Omit an empty section.

## Step 7 — Apply the changes

Once the user has approved the findings (in the chat, or in the tool where the
report is tracked), or directly if they asked for it:

- **Change only the targeted passage.** The rest of the file stays word for word.
- **Stay in scope.** You remove or rewrite structure, show resources, add the
  problem-report tool. You do not change business behaviour: who gets which
  message, when a ticket is escalated, what is retried or notified. Such an
  improvement, however good, goes in "Other leads" without being applied: the user
  is reviewing an unhobbling diff, not a redesign.
- **Rewrite rather than delete** when the rule carries a real preference: the
  goal, the reason, when it applies.
- **Processes**: replace the list of steps with the goal, its reason and what
  "done" means. Keep the order only when it truly matters.
- **Verification**: a single final check against clear completion criteria,
  precise failures sent back to the model, a capped number of retries.
- **Tools**: merge narrow overlapping tools into one general tool with a simple
  interface; keep those that set a boundary.
- **Subagents**: offer delegation, do not force it; let the work be split by
  context rather than by role.
- **Resources**: show the real budget and the elapsed time against the timeout;
  size budgets for a model that thinks; keep hard limits as a safety net; set
  `effort` instead of piling up emphasis.
- **Unattended runs**: add a problem-report tool (missing file, rejected
  credential, tool failing silently).
- **Code**: it must still run. Compile, run the tests, or at least a syntax check
  after each modified file.

Do not touch files outside the target. The global `~/.claude/CLAUDE.md` is only
modified when it is explicitly targeted.

## Step 8 — Measure again

Run the same evals again, compare score and cost with the baseline, and revert the
changes that lower the score. Record the result in the report's "Measurement"
section.

## Summary in the chat

A few lines, in the user's language: how many passages removed or rewritten, the
biggest gains, what was kept and why, what remains to measure, and the report's
path or link.
