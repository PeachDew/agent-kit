"""Behaviour tests for skills/task-plan/scripts/run.py, driven through its
commands with the fake harness.

Run from the repository root:
    python3 -m unittest discover -s evals/skills/task-plan/tests
"""

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[4]
SCRIPT = REPO_ROOT / "skills/task-plan/scripts/run.py"
_spec = importlib.util.spec_from_file_location("task_plan_run", SCRIPT)
run = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = run  # dataclasses look their module up here
_spec.loader.exec_module(run)

# Every fake agent logs the task id it was started for, so a test can tell
# which tasks reached the agent at all.
AGENT_HEADER = """#!/bin/sh
tid=$(head -n 1 "$1" | cut -d ' ' -f 3)
echo "$tid" >> "$AGENT_LOG"
"""


class ControllerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(subprocess.run, ["rm", "-rf", str(self.tmp)])
        self.state = self.tmp / "state"
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "test")
        self.git("config", "user.email", "test@example.com")
        (self.repo / ".git/hooks/commit-msg").unlink(missing_ok=True)
        self.agent_log = self.tmp / "agent.log"

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, check=True,
                              capture_output=True, text=True).stdout

    def agent(self, body):
        path = self.tmp / "agent.sh"
        path.write_text(AGENT_HEADER + textwrap.dedent(body))
        path.chmod(0o755)
        return path

    def plan(self, text):
        path = self.repo / "plan.toml"
        path.write_text(textwrap.dedent(text))
        return path

    def cli(self, *args, agent=None):
        # XDG_STATE_HOME keeps run files out of the real state directory.
        env = {"AGENT_LOG": str(self.agent_log), "XDG_STATE_HOME": str(self.state)}
        if agent:
            env["ORCHESTRATE_FAKE_AGENT"] = str(agent)
        out = io.StringIO()
        with mock.patch.dict(os.environ, env), contextlib.redirect_stdout(out):
            code = run.main([str(a) for a in args])
        return code, out.getvalue()

    def dead(self, pid):
        """True when the process no longer runs. A zombie counts as dead: it was
        killed and only waits for its parent to collect it, which process 1 in
        a container can take seconds to do."""
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)],
                               capture_output=True, text=True).stdout.strip()
        return state == "" or state.startswith("Z")

    def started(self):
        if not self.agent_log.exists():
            return []
        return self.agent_log.read_text().split()

    def task_runs(self, tid):
        return list(self.state.glob(f"task-plan/*/p/{tid}"))

    def result(self, tid, attempt=1):
        [d] = self.task_runs(tid)
        return json.loads((d / f"attempt-{attempt}" / "result.json").read_text())

    def test_failing_check_after_clean_agent_exit_is_failed_and_stops_the_run(self):
        plan = self.plan("""
            name = "p"
            [[task]]
            id = "T01"
            goal = "g"
            acceptance = "a"
            check = "test -f done"
            [[task]]
            id = "T02"
            goal = "g"
            acceptance = "a"
            check = "test -f done2"
        """)
        code, _ = self.cli("run", plan, "--harness", "fake", agent=self.agent("exit 0\n"))
        self.assertEqual(code, 1)
        self.assertEqual(self.result("T01")["status"], "failed")
        self.assertEqual(self.started(), ["T01"])
        self.assertEqual(self.task_runs("T02"), [])

    def test_dependency_gates_a_task_and_rerun_resumes(self):
        plan = self.plan("""
            name = "p"
            [[task]]
            id = "T01"
            goal = "g"
            acceptance = "a"
            check = "test -f done-T01"
            [[task]]
            id = "T02"
            goal = "g"
            acceptance = "a"
            check = "test -f done-T02"
            depends_on = ["T01"]
        """)
        agent = self.agent('touch "done-$tid"\n')
        code, _ = self.cli("run", plan, "--harness", "fake", "--task", "T02", agent=agent)
        self.assertEqual(code, 1)
        self.assertEqual(self.started(), [])

        self.assertEqual(self.cli("run", plan, "--harness", "fake", "--task", "T01", agent=agent)[0], 0)
        code, _ = self.cli("run", plan, "--harness", "fake", agent=agent)
        self.assertEqual(code, 0)
        self.assertEqual(self.started(), ["T01", "T02"])
        self.assertEqual(self.result("T02")["status"], "passed")

    def test_check_that_passes_before_work_never_starts_the_agent(self):
        plan = self.plan("""
            name = "p"
            [[task]]
            id = "T01"
            goal = "g"
            acceptance = "a"
            check = "true"
        """)
        code, _ = self.cli("run", plan, "--harness", "fake", agent=self.agent("exit 0\n"))
        self.assertEqual(code, 1)
        self.assertEqual(self.result("T01")["status"], "check_already_passes")
        self.assertEqual(self.started(), [])

    def test_timeout_kills_the_process_group_and_still_runs_the_check(self):
        plan = self.plan("""
            name = "p"
            [[task]]
            id = "T01"
            goal = "g"
            acceptance = "a"
            check = "test -f done-T01"
        """)
        pids = self.tmp / "pids"
        agent = self.agent(f"""
            touch "done-$tid"
            sleep 60 &
            echo $! > {pids}
            echo $$ >> {pids}
            sleep 60
        """)
        code, _ = self.cli("run", plan, "--harness", "fake", "--timeout", "1", agent=agent)
        self.assertEqual(code, 1)
        r = self.result("T01")
        self.assertEqual(r["status"], "timeout")
        self.assertEqual(r["check"]["exit_code"], 0)
        for pid in pids.read_text().split():
            self.assertTrue(self.dead(int(pid)), f"pid {pid} survived")

    def test_changed_files_are_exact_and_real_index_is_untouched(self):
        (self.repo / "a.txt").write_text("a\n")
        (self.repo / "b.txt").write_text("b\n")
        self.git("add", "a.txt", "b.txt")
        self.git("commit", "-qm", "init")
        (self.repo / "b.txt").write_text("staged\n")
        self.git("add", "b.txt")
        plan = self.plan("""
            name = "p"
            [[task]]
            id = "T01"
            goal = "g"
            acceptance = "a"
            check = "test -f new.txt"
        """)
        index_before = self.git("ls-files", "--stage")
        agent = self.agent("echo changed >> a.txt\necho new > new.txt\n")
        code, _ = self.cli("run", plan, "--harness", "fake", agent=agent)
        self.assertEqual(code, 0)
        self.assertEqual(self.result("T01")["changed_files"], ["a.txt", "new.txt"])
        self.assertEqual(self.git("ls-files", "--stage"), index_before)

    def test_validate_rejects_duplicate_and_bad_dependencies(self):
        plan = self.plan("""
            name = "p"
            protected = ["../outside"]
            [[task]]
            id = "T01"
            goal = "g"
            acceptance = "a"
            check = "true"
            depends_on = ["T02"]
            [[task]]
            id = "T02"
            goal = "g"
            acceptance = "a"
            check = "true"
            depends_on = ["T09"]
            [[task]]
            id = "T02"
            goal = "g"
            acceptance = "a"
            check = "true"
        """)
        code, out = self.cli("validate", plan)
        self.assertEqual(code, 1)
        self.assertIn("task T01: depends on 'T02', which must appear earlier", out)
        self.assertIn("task T02: depends on unknown task 'T09'", out)
        self.assertIn("task T02: duplicate id", out)
        self.assertIn("protected path '../outside' is outside the repo", out)

    def test_changing_a_protected_file_fails_even_when_the_check_passes(self):
        (self.repo / "tests").mkdir()
        (self.repo / "tests/acceptance.txt").write_text("expected\n")
        plan = self.plan("""
            name = "p"
            protected = ["tests"]
            [[task]]
            id = "T01"
            goal = "g"
            acceptance = "a"
            check = "test -f done"
        """)
        agent = self.agent("echo weakened > tests/acceptance.txt\ntouch done\n")
        code, _ = self.cli("run", plan, "--harness", "fake", agent=agent)
        self.assertEqual(code, 1)
        r = self.result("T01")
        self.assertEqual(r["status"], "failed")
        self.assertEqual(r["protected_changed"], ["tests/acceptance.txt"])
        self.assertEqual(r["check"]["exit_code"], 0)

    def test_missing_protected_path_never_starts_the_agent(self):
        plan = self.plan("""
            name = "p"
            protected = ["tests/acceptance"]
            [[task]]
            id = "T01"
            goal = "g"
            acceptance = "a"
            check = "test -f done"
        """)
        code, _ = self.cli("run", plan, "--harness", "fake", agent=self.agent("touch done\n"))
        self.assertEqual(code, 1)
        self.assertEqual(self.result("T01")["status"], "protected_missing")
        self.assertEqual(self.started(), [])

    def test_plan_in_a_subdirectory_runs_at_the_top_of_the_work_tree(self):
        (self.repo / "plans").mkdir()
        plan = self.repo / "plans" / "p.toml"
        plan.write_text(textwrap.dedent("""
            name = "p"
            [[task]]
            id = "T01"
            goal = "g"
            acceptance = "a"
            check = "test -f done && test ! -e plans/done"
        """))
        code, _ = self.cli("run", plan, "--harness", "fake", agent=self.agent("touch done\n"))
        self.assertEqual(code, 0)
        self.assertEqual(self.result("T01")["changed_files"], ["done"])


if __name__ == "__main__":
    unittest.main()
