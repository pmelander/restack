#!/usr/bin/env python3
"""Tests for evals/ and scripts/run_evals.py (ADR-038), without running Claude.

An eval run costs money, so nothing here starts one. What can be checked for
free is checked: every case is in the shape `claude plugin eval` loads, its
starting journey is canonical by journey.py's own check and in the state the
case describes, and the scaffold the runner generates lays that journey down
in an empty folder, dated so it reads the same way there.

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shells import posix_env, posix_shell  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
EVALS = ROOT / "evals"
RUNNER = ROOT / "scripts" / "run_evals.py"
JOURNEY = ROOT / "skills" / "restack-journey" / "scripts" / "journey.py"
CASES = sorted(p.parent for p in EVALS.glob("*/case.yaml"))

# What `journey.py check` must say about each case's starting journey, so a
# case can't drift into testing something other than what it claims.
EXPECTED = {
    "where-waiting": ["nothing in the history since", "waiting on depot operations"],
    "where-open-brief": ["nothing in the history since", "open: D5: brief saved"],
    "where-stale": ["Stale: `/restack-journey where` rewrites it"],
}


def run(*args: str, cwd: Path | None = None) -> tuple[int, str]:
    done = subprocess.run([sys.executable, "-B", *args], capture_output=True, timeout=120, cwd=cwd)
    return done.returncode, (done.stdout + done.stderr).decode("utf-8", errors="replace")


class Cases(unittest.TestCase):

    def test_there_are_cases_and_each_is_expected(self):
        self.assertTrue(CASES)
        self.assertEqual(sorted(c.name for c in CASES), sorted(EXPECTED))

    def test_each_case_is_in_the_loader_shape(self):
        for case in CASES:
            with self.subTest(case=case.name):
                text = (case / "case.yaml").read_text(encoding="utf-8")
                self.assertRegex(text, r'(?m)^schema_version: "1\.1"$')
                self.assertRegex(text, rf"(?m)^name: {re.escape(case.name)}$")
                self.assertRegex(text, r"(?m)^graders:$")
                self.assertRegex(text, r"(?m)^\s+disallowed_tools: \[Task, TaskStop\]$")
                self.assertEqual("scaffold_script: scaffold.sh" in text, (case / "project").is_dir())
                self.assertFalse((case / "scaffold.sh").exists(), "the runner generates it")

    def test_each_case_names_skills_that_exist(self):
        for case in CASES:
            with self.subTest(case=case.name):
                listed = case / "skills.txt"
                self.assertTrue(listed.exists())
                for name in listed.read_text(encoding="utf-8").split():
                    self.assertTrue((ROOT / "skills" / name / "SKILL.md").exists(), name)

    def test_each_starting_journey_is_canonical_and_in_its_state(self):
        for case in CASES:
            with self.subTest(case=case.name):
                code, out = run(str(JOURNEY), "check", "--docs", str(case / "project" / "docs"),
                                "--date", "2026-04-22")
                self.assertEqual(code, 0, out)
                self.assertNotIn("not canonical", out)
                for phrase in EXPECTED[case.name]:
                    self.assertIn(phrase, out)


class Runner(unittest.TestCase):

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="restack-evals-test-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def dry_run(self, *names: str) -> tuple[str, Path]:
        code, out = run(str(RUNNER), "--dry-run", *names)
        self.assertEqual(code, 0, out)
        built = Path(re.search(r"plugins kept in (.+)", out).group(1).strip())
        self.addCleanup(shutil.rmtree, built, True)
        return out, built

    def test_dry_run_builds_one_plugin_per_case_and_spends_nothing(self):
        out, built = self.dry_run()
        self.assertNotIn("results:", out)
        for case in CASES:
            with self.subTest(case=case.name):
                plugin = built / case.name
                self.assertTrue((plugin / ".claude-plugin" / "plugin.json").exists())
                self.assertTrue((plugin / "evals" / case.name / "case.yaml").exists())
                skills = sorted(p.name for p in (plugin / "skills").iterdir())
                self.assertEqual(skills, sorted((case / "skills.txt").read_text(encoding="utf-8").split()))
                self.assertFalse(list(plugin.rglob("*.tmpl")))

    def test_the_command_keeps_reports_local_and_capped(self):
        out, _ = self.dry_run("where-waiting")
        line = next(l for l in out.splitlines() if "plugin eval" in l)
        for flag in ("--no-publish", "--max-cost-usd", "--ablation none", "--scaffold", "--trust-plugin"):
            self.assertIn(flag, line)
        self.assertEqual("Bash" in line.split("--allow-tools")[1].split("--")[0], os.name != "nt")

    def test_an_unknown_case_is_a_usage_error(self):
        code, out = run(str(RUNNER), "--dry-run", "no-such-case")
        self.assertEqual(code, 2)
        self.assertIn("no such case", out)

    def test_the_scaffold_lays_the_journey_down_dated(self):
        shell = posix_shell("bash")
        if not shell:
            self.skipTest("no POSIX bash")
        _, built = self.dry_run("where-stale")
        work = self.tmp / "work"
        work.mkdir()
        script = built / "where-stale" / "evals" / "where-stale" / "scaffold.sh"
        done = subprocess.run([shell, str(script)], cwd=work, capture_output=True, timeout=60,
                              env=posix_env(shell, dict(os.environ)))
        self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", errors="replace"))
        source = EVALS / "where-stale" / "project"
        copied = sorted(p.relative_to(work).as_posix() for p in work.rglob("*") if p.is_file())
        self.assertEqual(copied, sorted(p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()))
        import datetime as dt
        for rel in copied:
            day = dt.date.fromtimestamp((work / rel).stat().st_mtime).isoformat()
            self.assertEqual(day, "2026-04-21", rel)            # the newest history entry, past Last Updated
        code, out = run(str(JOURNEY), "check", "--docs", str(work / "docs"), "--date", "2026-04-22")
        self.assertIn("Stale", out)


if __name__ == "__main__":
    unittest.main()
