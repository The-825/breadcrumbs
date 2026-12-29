"""Guard self-tests: every guard bites a bad fixture.

For each file-scan CI lint guard, run it (as a subprocess, the same way CI
does) against a deliberately-bad fixture and assert a non-zero exit, then
against a clean fixture and assert exit 0. This is the proof the guards
actually block. A guard that never fails is worse than no guard, so "every
guard bites its bad fixture" belongs on your Phase 0 exit criteria.
"""
import os
import subprocess
import sys
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_GUARDS_DIR = os.path.dirname(_HERE)                      # ci-kit/guards
_REPO = os.path.dirname(os.path.dirname(_GUARDS_DIR))     # repo root
_BAD = os.path.join(_HERE, "bad_fixtures")
_GOOD = os.path.join(_HERE, "good_fixtures")

# guard filename -> (bad fixture, good fixture)
CASES = {
    "guard_no_inline_style_script.py": ("bad_inline.html", "good_inline.html"),
    "guard_env_var_in_config.py": ("bad_env.py", "good_env.py"),
    "guard_no_raw_fetch.py": ("bad_fetch.js", "good_fetch.js"),
    "guard_no_magic_limit.py": ("bad_limit.sql", "good_limit.sql"),
    "guard_no_raw_create_view.py": ("bad_create_view.sql", "good_select.sql"),
    "guard_no_pii_in_fixtures.py": ("bad_pii_fixture.json", "good_pii_fixture.json"),
    "guard_no_silent_catch.py": ("bad_silent_catch.py", "good_silent_catch.py"),
    "guard_no_new_em_dash.py": ("bad_em_dash.md", "good_em_dash.md"),
    "guard_valid_utf8.py": ("bad_encoding.md", "good_encoding.md"),
}


def _run(guard, target):
    return subprocess.run(
        [sys.executable, os.path.join(_GUARDS_DIR, guard), target],
        cwd=_REPO, capture_output=True, text=True,
    )


class TestGuardsBite(unittest.TestCase):
    def test_each_guard_fails_bad_fixture(self):
        for guard, (bad, _good) in CASES.items():
            with self.subTest(guard=guard):
                res = _run(guard, os.path.join(_BAD, bad))
                self.assertNotEqual(
                    res.returncode, 0,
                    f"{guard} did NOT fail its bad fixture {bad}\n{res.stdout}\n{res.stderr}",
                )

    def test_each_guard_passes_good_fixture(self):
        for guard, (_bad, good) in CASES.items():
            with self.subTest(guard=guard):
                res = _run(guard, os.path.join(_GOOD, good))
                self.assertEqual(
                    res.returncode, 0,
                    f"{guard} false-positived on clean fixture {good}\n{res.stdout}\n{res.stderr}",
                )

    def test_pii_guard_stdin_mode_bites_and_passes(self):
        # The same detector, fed over stdin instead of a file path: this is
        # the mode the outbound-payload hook and a pre-push git guard share.
        # See templates/hooks/outbound-pii-screen.md.
        guard = os.path.join(_GUARDS_DIR, "guard_no_pii_in_fixtures.py")
        with open(os.path.join(_BAD, "bad_pii_fixture.json"), encoding="utf-8") as f:
            bad_res = subprocess.run(
                [sys.executable, guard, "--stdin"],
                input=f.read(), cwd=_REPO, capture_output=True, text=True,
            )
        self.assertNotEqual(bad_res.returncode, 0, bad_res.stdout + bad_res.stderr)

        with open(os.path.join(_GOOD, "good_pii_fixture.json"), encoding="utf-8") as f:
            good_res = subprocess.run(
                [sys.executable, guard, "--stdin"],
                input=f.read(), cwd=_REPO, capture_output=True, text=True,
            )
        self.assertEqual(good_res.returncode, 0, good_res.stdout + good_res.stderr)

    def test_pii_guard_allows_digits_inside_a_public_repository_handle(self):
        guard = os.path.join(_GUARDS_DIR, "guard_no_pii_in_fixtures.py")
        res = subprocess.run(
            [sys.executable, guard, "--stdin"],
            input='{"repository":"Mark393295827/public-tool"}',
            cwd=_REPO,
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_silent_catch_guard_since_checks_only_what_the_change_touched(self):
        guard = os.path.join(_GUARDS_DIR, "guard_no_silent_catch.py")
        old = "try:\n    a()\nexcept OSError:\n    pass\n"
        logged = "try:\n    b()\nexcept OSError as error:\n    print(error)\n    pass\n"
        with tempfile.TemporaryDirectory() as repo:
            def git(*args):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                               cwd=repo, check=True, capture_output=True)

            def write(text):
                with open(os.path.join(repo, "job.py"), "w", encoding="utf-8") as handle:
                    handle.write(text)

            def since(ref="start"):
                return subprocess.run([sys.executable, guard, "--since", ref], cwd=repo, capture_output=True, text=True)

            git("init", "-q")
            write(old + logged)
            git("add", ".")
            git("commit", "-q", "-m", "start")
            git("tag", "start")
            write(old + logged + "c()\n")
            self.assertEqual(since().returncode, 0, "an old silent catch blocked an unrelated edit")
            write(old + logged.replace("    print(error)\n", ""))
            res = since()
            self.assertEqual(res.returncode, 1, "removing the log line was not caught")
            self.assertIn("job.py:7:", res.stdout)
            self.assertNotIn("job.py:3:", res.stdout)
            git("checkout", "-q", "--", ".")
            os.mkdir(os.path.join(repo, "sub"))
            git("mv", "job.py", "sub/moved.py")
            self.assertEqual(since().returncode, 0, "moving a file blamed its old catches on the move")
            write(old)
            git("add", ".")
            res = subprocess.run([sys.executable, guard, "--since", "start"], cwd=os.path.join(repo, "sub"),
                                 capture_output=True, text=True)
            self.assertEqual(res.returncode, 1, "run from a subfolder, the rest of the repo was skipped")
            self.assertEqual(since("no-such-ref").returncode, 2, "an unreadable change must not pass")

    def test_em_dash_guard_since_checks_only_added_lines(self):
        guard = os.path.join(_GUARDS_DIR, "guard_no_new_em_dash.py")
        dash = chr(0x2014)
        old = f"old {dash} text\nplain\n"
        with tempfile.TemporaryDirectory() as repo:
            def git(*args):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                               cwd=repo, check=True, capture_output=True)

            def write(text, name="page.md"):
                with open(os.path.join(repo, name), "w", encoding="utf-8", newline="") as handle:
                    handle.write(text)

            def since(ref="start", cwd=repo):
                return subprocess.run([sys.executable, guard, "--since", ref], cwd=cwd, capture_output=True, text=True)

            git("init", "-q")
            write(old)
            git("add", ".")
            git("commit", "-q", "-m", "start")
            git("tag", "start")

            write(old + "a new line\n")
            self.assertEqual(since().returncode, 0, "old text blocked an unrelated edit")
            os.mkdir(os.path.join(repo, "sub"))
            git("mv", "page.md", "sub/moved.md")
            self.assertEqual(since().returncode, 0, "renaming a file blamed its old text on the rename")
            git("reset", "-q", "--hard")

            for mark in (dash, "&" + "mdash;", "&#" + "8212;", "&#x" + "2014;"):
                write(old + f"new {mark} text\n")
                res = since()
                self.assertEqual(res.returncode, 1, f"{mark!a} was not caught")
                self.assertIn("page.md:3:", res.stdout)
                self.assertNotIn("page.md:1:", res.stdout)

            write(old + f"++ b/other.md\nform\x0cfeed\nnew {dash} text\n")
            self.assertIn("page.md:5:", since().stdout, "text that looks like a diff header moved the line number")
            write(old + f"new {dash} text em-dash-ok:\n")
            self.assertEqual(since().returncode, 1, "a marker with no reason was accepted")

            write(old)
            os.makedirs(os.path.join(repo, "sub"), exist_ok=True)
            write(f"new {dash} text\n", "sub/a file.md")
            git("add", ".")
            res = since(cwd=os.path.join(repo, "sub"))
            self.assertIn("sub/a file.md:1:", res.stdout, "run from a subfolder, a new file was missed")
            self.assertEqual(since("no-such-ref").returncode, 2, "an unreadable change must not pass")
            self.assertEqual(subprocess.run([sys.executable, guard], cwd=repo, capture_output=True).returncode, 2,
                             "with nothing to check, the guard must not report clean")


if __name__ == "__main__":
    unittest.main()
