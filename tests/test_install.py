#!/usr/bin/env python3
"""Runs install.py in throwaway home folders. Nothing outside them is touched. Run: python3 tests/test_install.py"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COUNT = len(list(ROOT.glob("*/SKILL.md")))
NAME = "repo-commit-style"


class Install(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp(prefix="moostack-test."))
        self.addCleanup(shutil.rmtree, self.home, True)
        keep = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GH_", "GITHUB_")) and k not in ("CI", "CODESPACES", "CLAUDE_CODE_REMOTE")}
        self.env = {**keep, "HOME": str(self.home), "USERPROFILE": str(self.home), "GH_CONFIG_DIR": str(self.home / "gh"), "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_CONFIG_GLOBAL": str(self.home / ".gitconfig")}

    def run_(self, *cmd, code=0, cwd=None, **env):
        p = subprocess.run([str(c) for c in cmd], cwd=cwd or self.home, env={**self.env, **env}, capture_output=True, encoding="utf-8", errors="replace", check=False)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def install(self, *args, source=ROOT, **kw):
        return self.run_(sys.executable, source / "install.py", *args, **kw)

    def test_skills_go_to_every_agent_found(self):
        for a in (".claude", ".codex"):
            (self.home / a).mkdir()
        self.assertIn(f"{COUNT} new", self.install())
        for a in (".claude", ".codex"):
            self.assertEqual(len(list((self.home / a / "skills").glob("*/SKILL.md"))), COUNT)
        self.assertFalse((self.home / ".cursor").exists())
        self.assertIn(f"{COUNT} same", self.install())

    def test_an_empty_machine_works(self):
        self.install()
        self.assertTrue((self.home / ".claude" / "skills" / NAME / "SKILL.md").is_file())

    def test_update_replaces_ours_and_never_yours(self):
        source = self.home / "copy"
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns(".git"))
        there = self.home / ".claude" / "skills"
        (there / "spec-limit-check").mkdir(parents=True)
        (there / "spec-limit-check" / "SKILL.md").write_text("mine", encoding="utf-8")
        self.install(source=source)
        (there / "deck-copy-writing" / "SKILL.md").write_text("edited", encoding="utf-8")
        for n in (NAME, "deck-copy-writing", "spec-limit-check"):
            (source / n / "SKILL.md").write_text("version two", encoding="utf-8")
        out = self.install(source=source)
        self.assertEqual([(there / n / "SKILL.md").read_text(encoding="utf-8") for n in (NAME, "deck-copy-writing", "spec-limit-check")],
                         ["version two", "edited", "mine"])
        self.assertIn("1 updated", out)

    def test_a_skill_copied_by_hand_is_updated_when_unchanged(self):
        source = self.home / "copy"
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns(".git"))
        there = self.home / ".claude" / "skills" / NAME
        shutil.copytree(source / NAME, there)
        self.assertIn("1 same", self.install(source=source))
        (source / NAME / "SKILL.md").write_text("version two", encoding="utf-8")
        self.assertIn("1 updated", self.install(source=source))
        self.assertEqual((there / "SKILL.md").read_text(encoding="utf-8"), "version two")

    def test_a_stranger_gets_no_push_check(self):
        self.assertIn("not turned on", self.install())
        self.assertFalse((self.home / ".gitconfig").exists())

    def pushes(self):
        self.run_("git", "init", "-q", "--bare", "far.git")
        self.run_("git", "init", "-q", "-b", "main", "work")
        work = self.home / "work"
        self.run_("git", "remote", "add", "origin", "../far.git", cwd=work)
        (work / "a.txt").write_text("hello\n", encoding="utf-8")
        self.run_("git", "add", ".", cwd=work)
        self.run_("git", "commit", "-qm", "hello there", cwd=work)
        self.run_("git", "push", "-q", "origin", "main", cwd=work)
        self.run_("git", "-c", "user.email=bot@example.com", "commit", "-q", "--allow-empty", "-m", "hello again", cwd=work)
        self.assertIn("BAD EMAIL", self.run_("git", "push", "-q", "origin", "main", cwd=work, code=1))

    def test_the_owner_on_a_cloud_machine(self):
        source = self.home / "download"
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns(".git"))
        self.assertIn("every git push is checked", self.install("--mine", source=source, CLAUDE_CODE_REMOTE="true"))
        shutil.rmtree(source)
        self.pushes()

    def test_the_owner_is_recognised_by_the_git_email(self):
        self.run_("git", "config", "--global", "user.name", "moollc")
        self.run_("git", "config", "--global", "user.email", "135183296+moollc@users.noreply.github.com")
        self.assertIn("every git push is checked", self.install())
        self.pushes()

    def test_a_fuller_checkout_is_updated_and_used(self):
        self.run_("git", "init", "-q", "-b", "main", "origin-tools")
        first = self.home / "origin-tools"
        shutil.copytree(ROOT / "push-guard", first, dirs_exist_ok=True)
        who = ("-c", "user.name=moollc", "-c", "user.email=moollc@users.noreply.github.com")
        self.run_("git", "add", ".", cwd=first)
        self.run_("git", *who, "commit", "-qm", "one", cwd=first)
        self.run_("git", "clone", "-q", "origin-tools", "git-hygiene")
        (first / "extra.txt").write_text("two\n", encoding="utf-8")
        self.run_("git", "add", ".", cwd=first)
        self.run_("git", *who, "commit", "-qm", "two", cwd=first)
        self.assertIn("is up to date", self.install("--mine"))
        self.assertTrue((self.home / "git-hygiene" / "extra.txt").is_file())
        self.assertIn("git-hygiene", (self.home / ".config" / "git-hygiene" / "tools.path").read_text(encoding="utf-8").splitlines()[0])

    def test_a_check_that_knows_the_betas_stays_in_use(self):
        first = self.home / "origin-tools"
        shutil.copytree(ROOT / "push-guard", first / "push-guard")
        (first / "push-guard" / "betas.conf").write_text("has-beta: example\n", encoding="utf-8")
        self.run_("git", "init", "-q", "-b", "main", first)
        self.run_("git", "add", ".", cwd=first)
        self.run_("git", "-c", "user.name=moollc", "-c", "user.email=moollc@users.noreply.github.com", "commit", "-qm", "one", cwd=first)
        self.run_("git", "clone", "-q", "origin-tools", ".push-guard")
        tools = self.home / ".push-guard" / "push-guard"
        self.run_(sys.executable, tools / "install_system_hooks.py")
        self.assertIn("is up to date", self.install("--mine"))
        used = (self.home / ".config" / "git-hygiene" / "tools.path").read_text(encoding="utf-8").splitlines()[0]
        self.assertTrue(Path(used).samefile(tools), used)

    def test_someone_elses_hooks_are_not_replaced(self):
        self.run_("git", "config", "--global", "core.hooksPath", "/some/other/hooks")
        self.assertIn("NOT ON", self.install("--mine", code=1))
        self.assertEqual(self.run_("git", "config", "--global", "core.hooksPath").strip(), "/some/other/hooks")


if __name__ == "__main__":
    unittest.main()
