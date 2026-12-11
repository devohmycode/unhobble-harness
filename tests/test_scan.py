"""Checks scripts/scan.py against the test fixtures.

Run: python tests/test_scan.py
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCAN = ROOT / "skills" / "unhobble-harness" / "scripts" / "scan.py"
EVALS = ROOT / "tests" / "evals"


def scan(*paths):
    out = subprocess.run(
        [sys.executable, "-X", "utf8", str(SCAN), "--json", *map(str, paths)],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout
    return json.loads(out)


def codes(result, family):
    return {h["code"] for h in result["candidates"].get(family, [])}


class SdkHarness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = scan(EVALS / "sdk-harness-python" / "files")

    def test_verification_ritual(self):
        self.assertIn("ritual", codes(self.r, "verification"))

    def test_reasoning_scaffolds(self):
        self.assertTrue({"tags", "think-tool"} <= codes(self.r, "reasoning"))

    def test_forced_delegation(self):
        self.assertIn("forced", codes(self.r, "delegation"))

    def test_small_budgets_and_hidden_timeout(self):
        notes = [h["note"] for h in self.r["candidates"]["resources"]]
        self.assertTrue(any("SHIFT_TOKEN_BUDGET" in n for n in notes))
        self.assertTrue(any("MAX_TOKENS" in n for n in notes))
        self.assertIn("timeout", codes(self.r, "resources"))

    def test_overlapping_tools(self):
        overlaps = " ".join(o for t in self.r["tools"] for o in t["overlaps"])
        self.assertIn("order", overlaps)
        self.assertIn("messaging", overlaps)

    def test_missing_effort(self):
        self.assertTrue(any("effort" in n["note"] for n in self.r["notes"]))


class KycAgent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = scan(EVALS / "kyc-agent-mostly-clean" / "files")

    def test_think_tool_in_prose_and_definition(self):
        hits = [h for h in self.r["candidates"]["reasoning"] if h["code"] == "think-tool"]
        files = {Path(h["file"]).name for h in hits}
        self.assertEqual(files, {"system_prompt.md", "tools.json"})

    def test_no_timeout_alarm_when_clock_is_shown(self):
        self.assertNotIn("timeout", codes(self.r, "resources"))

    def test_emphasis(self):
        self.assertIn("caps", codes(self.r, "emphasis"))


class FrenchClaudeCodeConfig(unittest.TestCase):
    """The French fixture checks that French wording is detected too."""

    @classmethod
    def setUpClass(cls):
        cls.r = scan(EVALS / "claude-code-config-fr" / "files")

    def test_main_patterns(self):
        self.assertIn("ritual", codes(self.r, "verification"))
        self.assertIn("tags", codes(self.r, "reasoning"))
        self.assertIn("forced", codes(self.r, "delegation"))
        self.assertIn("numbered-steps", codes(self.r, "process"))


class SkillIgnoresItself(unittest.TestCase):
    def test_skill_files_are_skipped(self):
        r = scan(ROOT / "skills" / "unhobble-harness")
        self.assertEqual(r["files"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
