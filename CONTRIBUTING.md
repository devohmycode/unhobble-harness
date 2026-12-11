# Contributing

## Layout

- `skills/unhobble-harness/` is the skill as it gets installed: `SKILL.md`, `references/catalogue.md`, `scripts/scan.py`. Nothing else goes there.
- `tests/test_scan.py` checks the scanner. `tests/evals/` holds the end-to-end cases (prompt, expected outcome, one grader per check, input files).
- `.claude-plugin/` makes the repository a Claude Code plugin marketplace.

## Rules

- Files of the skill that quote the patterns it looks for carry the marker `unhobble-scan: ignore` in their first 15 lines, so that the scanner skips them when someone audits a skills folder.
- The repository must expose exactly one skill to the skills CLI. One test fixture contains a `SKILL.md` on purpose; after any change to `tests/`, run `npx skills add . --list` and check that it still says "Found 1 skill".
- Keep `SKILL.md` free of anything specific to one machine or one person's setup.
- Write everything in English, except `README.fr.md` and the `claude-code-config-fr` test case, which stays in French to check that the skill answers in the user's language. The scanner keeps its French patterns: harnesses written in French must be detected too.
- Bump `version` in both `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` for a release, and tag it `vX.Y.Z`.

## Checks

```bash
python tests/test_scan.py
npx skills add . --list
```

To run the end-to-end cases with Claude Code (real, billed model runs), copy `tests/evals` into `skills/unhobble-harness/evals` on a scratch branch and run `claude plugin eval skills/unhobble-harness --scaffold`. Do not commit that copy: an installed skill must not ship its fixtures.
