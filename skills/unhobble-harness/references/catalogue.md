<!-- unhobble-scan: ignore -->

# Anti-pattern catalogue

Source: "Unhobbling agent harnesses", Lance Martin, claude.dev, December 2026.
The figures quoted come from an internal, simplified benchmark (a fictional
customer-support desk): they give an order of magnitude, not a promise.

Contents

1. Verification ritual
2. Review after every step
3. Reasoning scaffold
4. Fixed process, rules without a reason
5. Tools too narrow
6. Miscalibrated subagents
7. Budget too small
8. No clock
9. Emphasis words
10. Effort not set
11. No reporting channel
12. What is never an anti-pattern

Each entry gives the **signs** to look for, **why** it is outdated, when to
**keep** it, and a typical **rewrite**. The scanner also matches French wording
(for example "vérifie deux fois", "TOUJOURS"), since harnesses are not always
written in English.

---

## 1. Verification ritual

**Signs.** "double-check your work", "verify your answer", "re-check", "check
your work before answering", "re-look-up the order after any refund".

**Why.** Since Opus 5, Claude checks its own work without being asked. The ritual
makes it check a second time. On the article's benchmark: +23 % cost per ticket,
accuracy unchanged.

**Keep when** the check is precise and external: run the test suite, compare with
a reference file, meet a regulatory control. That is no longer a ritual, it is a
completion criterion.

**Rewrite.**
- Before: "IMPORTANT: always double-check your work before answering."
- After: delete it. If a real criterion exists: "The work is done when `npm test`
  passes and the changelog mentions the change."

## 2. Review after every step

**Signs.** An evaluator or reviewer called after every tool call, every step or
every edit; a `PostToolUse` hook that runs an LLM review; "after each step, have
the QA agent review it".

**Why.** With current models a final check against clear criteria is enough
(`/goal` in Claude Code, workflows in Managed Agents). On the article's
benchmark, a reviewer on every tool call cost +89 %, accuracy unchanged.

**Keep when** an intermediate step is irreversible (deployment, payment, sending):
the check before that step is a boundary, not a review.

**Rewrite.** Replace with a single final check: explicit completion criteria,
precise failures sent back to the model, capped retries (for example 2).

## 3. Reasoning scaffold

**Signs.** `<thinking>`, `<brainstorm>`, `<scratchpad>` tags required in the
output; "think step by step"; "explain your reasoning before acting"; a tool named
`think`, `reflect` or `scratchpad`; extended thinking disabled.

**Why.** Interleaved thinking between tool calls is native since Claude 4: the
"think" tool no longer helps. With Opus 5.5, demanding that reasoning be written
into the answer can get the request refused.

**Keep when** the output format requires a justification a human reads ("give the
reason for the decision in one sentence"): that is a deliverable, not a scaffold.

**Rewrite.** Remove the tags and the `think` tool; enable thinking (or leave the
default); set `effort` if depth is lacking.

## 4. Fixed process, rules without a reason

**Signs.** "Step 1 … Step 9" imposed for any task; "always follow these steps";
short absolute rules with no reason ("never add comments", "never create a
file").

**Why.** Claude often finds a better path than the one written in advance. Claude
Code removed over 80 % of its system prompt for Opus 5 and Fable 5 with no
measurable loss on its evaluations. A rule without a reason does not bend to edge
cases: Claude applies it where it makes no sense.

**Keep when** order or completeness truly matters: a legal procedure, a database
migration in a set order, a security checklist. Keep the list then, with its
reason.

**Rewrite.**
- Process: the goal, why, and what "done" means.
- Rule: when it applies and why. Example from the article — before: "No comments
  by default." After: "Match the surrounding code's comment density, naming and
  idiom."

## 5. Tools too narrow

**Signs.** Several tools on the same object (`get_order`, `lookup_order`,
`fetch_order_details`); several channels for one need (`send_slack`,
`notify_team`, `post_update`); single-purpose tools where a shell, a SQL query or
a generic HTTP call would do.

**Why.** A narrow tool caps what Claude can do: its author fixed its scope in
advance. Overlaps create confusion and duplicate calls. In the formalisation of
Fermat's Last Theorem, git and a shared SQL database replaced a dedicated
platform: the work finished faster, with a third of the output tokens.

**Keep when** the tool sets a boundary (a payment with approval, writes limited
to one folder, read-only access to a production database) or tests show it helps.

**Rewrite.** Merge overlapping tools into one general tool with a simple
interface and a clear description of what it allows.

## 6. Miscalibrated subagents

**Signs.** "You must delegate every search to agent X"; mandatory delegation
before acting; fixed roles copied from an org chart (frontend agent, backend
agent, QA agent) handing work to each other.

**Why.** Claude manages its context and delegates on its own when it is worth it.
In several deployments a single agent with skills often beat a team of
specialists. On the article's benchmark, forcing delegation cost +55 %, with
lookups done twice.

**Keep when** the subagent isolates permissions (the only one allowed to write,
the only one that sees sensitive data): that is a boundary.

**Rewrite.** "A research subagent is available; delegate to it when a search
would mean reading many files unrelated to the current task." Split by the
context each part needs, not by role.

## 7. Budget too small

**Signs.** A low `max_tokens` for an agent task (under about 8,000 with thinking
on); a token budget shown as a countdown that is too tight for the workload; a
budget calibrated for an older model.

**Why.** Token use varies by model: Opus 5.5 always thinks, which raises tokens
per request. On the article's benchmark, with 6,000 tokens for 12 tickets, Claude
wrote hand-off notes and resolved only 41 % of the late-shift tickets, against
100 % with 40,000.

**Keep** a hard limit as a safety net (cost, infinite loop), but wide enough for
the task.

**Rewrite.** Size for the target model, show the real remaining budget, say
whether to finish quickly or use the resources available.

## 8. No clock

**Signs.** A timeout (`timeout`, `deadline`, maximum duration) enforced by the
harness without the elapsed time being shown to the model.

**Why.** Without a clock, Claude starts work it will not finish, or stops while
there was time left to verify. Opus 5.5 responds well to elapsed time when the
harness shows it, and can then run subagents in parallel.

**Rewrite.** Inject a line such as "Elapsed: 12 min of 30" on every turn. Keep the
hard timeout as a safety net.

## 9. Emphasis words

**Signs.** IMPORTANT, CRITICAL, MUST, NEVER, ALWAYS in capitals (and their
equivalents in other languages); "!!!"; "be extremely careful".

**Why.** Claude now follows the system prompt closely; emphasis is an
uncalibrated secondary signal that pushes it to overdo. On the article's
benchmark, "be extra careful on every ticket" added a useless check, +11 % cost.

**Keep** the rule itself when it carries a boundary or a convention; remove only
the emphasis and add the reason. A security ban stays a ban: "Never push to
`main` without approval: the branch deploys to production."

**Rewrite.** Normal tone + reason. If the work looks shallow, raise `effort`.

## 10. Effort not set

**Signs.** API calls without an `effort` parameter while the prompt piles up
emphasis and care instructions.

**Why.** `effort` is the calibrated control for how hard the model works. Stacking
instructions is not.

**Rewrite.** Set `effort` for the task, then remove the redundant care
instructions.

## 11. No reporting channel

**Signs.** An unattended run (cron, batch, CI) where the model has no way to say
that a file is missing, a credential is rejected or a tool fails silently.

**Why.** These reports reveal harness problems you would not see otherwise; with
no channel, the model works around the problem or gives up without a trace.

**Rewrite.** Add a `report_problem` tool (description, severity, item concerned)
whose reports are kept and read.

## 12. What is never an anti-pattern

- A **human approval** before an irreversible or costly action.
- A **security boundary**: secrets, personal data, write permissions,
  production.
- A **hard limit** used as a safety net, if it leaves enough room.
- An **environment fact** Claude cannot guess: a command-line length limit, a
  tool's quirk, an imposed path.
- A **convention or preference** of the project or the user: language, style,
  commit format, file locations.
- An **external constraint**: law, contract, third-party tool that imposes an
  order or a format.
- A precise **completion criterion** (tests passing, a file produced).

For these, the only useful edit is to remove the emphasis and add the reason when
it is missing.
