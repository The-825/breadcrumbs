"""Try to get past scripts/decisions_in_hand.py: stale lists, hidden lines, title-only quotes, retired entries."""

import importlib.util
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts/decisions_in_hand.py"
spec = importlib.util.spec_from_file_location("decisions_in_hand", SCRIPT)
hand = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hand)

LEDGER = """# Ledger

## D-1 · 2026-01-01 · Notes live in one place

Ruling: every note goes in the shared folder, never in a
private `scratch` file that nobody else can open.
Superseded by D-3.

## D-2 ? 2026-01-02 ? Tests run before the push
Ruling: the author runs the "whole suite" | twice, before every push.
Why: a broken main branch stops everyone at once.

## D-3 — Notes live with the work
Decision: each project keeps its own notes beside the code. Supersedes D-1.
"""
GOOD = 'Relied on: D-2 "a broken main branch stops everyone" | the check runs before the push'


def problem(body):
    return hand.receipt_problem(body, LEDGER)


class ListTests(unittest.TestCase):
    def test_lists_what_is_in_force_whatever_the_separator(self):
        text = hand.block(LEDGER)
        self.assertNotIn("- D-1", text)
        self.assertIn("- D-2 (2026-01-02): Tests run before the push\n", text)
        self.assertIn("- D-3: Notes live with the work\n", text)

    def test_put_adds_then_replaces_and_keeps_the_rest(self):
        once = hand.put("# Rules\n", "\n".join([hand.START, "old", hand.END]))
        twice = hand.put(once + "after\n", hand.block(LEDGER))
        self.assertTrue(twice.startswith("# Rules\n\n" + hand.START))
        self.assertTrue(twice.endswith(hand.END + "\nafter\n"))
        self.assertNotIn("old", twice)

    def test_broken_markers_stop(self):
        for agents in (hand.START, hand.END, hand.END + hand.START, (hand.START + hand.END) * 2):
            with self.subTest(agents=agents), self.assertRaises(ValueError):
                hand.put(agents, "x")

    def test_ledgers_that_cannot_be_trusted_stop(self):
        for ledger in ("", "# Ledger\n", LEDGER + "\n## D-2 · 2026-01-04 · Again\n", "## D-4 ·\ntext\n"):
            with self.subTest(ledger=ledger), self.assertRaises(ValueError):
                hand.decisions(ledger)

    def test_a_title_cannot_hide_text_or_import_a_file(self):
        for title in ("Do <!-- this", "Read @secrets.md first", "@~/notes"):
            with self.subTest(title=title), self.assertRaises(ValueError):
                hand.block(f"## D-1 · 2026-01-01 · {title}\nRuling: x\n")

    def test_the_real_list_is_current_and_loaded_by_both_files(self):
        done = subprocess.run([sys.executable, str(SCRIPT), "--check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("\n@AGENTS.md\n", (ROOT / "CLAUDE.md").read_text(encoding="utf-8"))


class ReceiptTests(unittest.TestCase):
    def test_good_lines_pass(self):
        for body in (
            GOOD,
            f"## Summary\r\n\r\n- **Relied on:** {GOOD[11:]}\r\n",
            GOOD.replace('"', "“", 1).replace('" |', "” |"),
            'Relied on: D-2 "the author runs the "whole suite"" | so the hook runs it | twice',
            'Relied on: D-3 "its own notes beside the code" | notes moved next to it',
            f"{GOOD}\n\ntext\n\n{GOOD}",
        ):
            with self.subTest(body=body):
                self.assertEqual(problem(body), "")

    def test_emphasis_and_line_breaks_in_the_entry_do_not_matter(self):
        ledger = LEDGER.replace("Superseded by D-3.\n", "")
        line = 'Relied on: D-1 "never in a private scratch file" | moved the notes out'
        self.assertEqual(hand.receipt_problem(line, ledger), "")

    def test_bad_lines_fail(self):
        for body, why in (
            ("", "does not say"),
            ("I relied on: nothing", "does not say"),
            (f"<!-- {GOOD} -->", "does not say"),
            (f"<!-- {GOOD}", "does not say"),
            (f"```\n{GOOD}\n```", "does not say"),
            (f"````md\n{GOOD}\n````", "does not say"),
            (f"````\n```\n{GOOD}\n```\n````", "does not say"),
            (f"Uses `a` <!-- `b`\n{GOOD}\n-->", "does not say"),
            (f"    {GOOD}", "does not say"),
            (f"> {GOOD}", "does not say"),
            ("Relied on: D-2", "form"),
            ("Relied on: D-2 a broken main branch stops everyone | why it matters", "form"),
            (GOOD.replace("D-2", "D-9"), "not in the ledger"),
            ('Relied on: D-1 "every note goes in the shared folder" | moved the notes', "superseded"),
            ('Relied on: D-2 "Tests run before the push" | ran them all first', "title does not count"),
            ('Relied on: D-3 "a broken main branch stops everyone" | the wrong entry quoted', "not in the text of D-3"),
            ('Relied on: D-2 "a broken main" | ran them all first', "fewer than 5"),
            ('Relied on: D-2 "a broken main branch stops everyone" | yes', "how"),
            (f'{GOOD}\nRelied on: D-9 "made up words that are not there" | hides behind the first', "line 2"),
        ):
            with self.subTest(body=body):
                self.assertIn(why, problem(body))

    def run_script(self, body, *extra):
        return subprocess.run([sys.executable, str(SCRIPT), "--receipt", *extra], input=body, capture_output=True)

    def test_exit_codes_tell_a_refusal_from_a_broken_check(self):
        self.assertEqual(self.run_script(b"").returncode, 1)
        self.assertEqual(self.run_script(b"\xff").returncode, 2)
        self.assertEqual(self.run_script(b"", "--ledger-ref", "no-such-ref").returncode, 2)

    def test_the_real_ledger_and_the_documented_form(self):
        body = 'Relied on: D-3 "Planned work is written as planned" | the limits are stated in the PR'
        done = self.run_script(body.encode(), "--ledger-ref", "HEAD")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


class NoticeTests(unittest.TestCase):
    def test_the_notice_is_unprivileged_and_reads_the_base_ledger(self):
        source = (ROOT / ".github/workflows/relied-on.yml").read_text(encoding="utf-8")
        self.assertIn("name: Relied on\n", source)
        self.assertIn("permissions:\n  contents: read\n", source)
        self.assertIn("edited", source)
        self.assertIn("--ledger-ref HEAD^1", source)
        self.assertIn('printf \'%s\' "$PR_BODY" |', source)
        for forbidden in ("pull_request_target", "secrets.", "github.token", "write"):
            self.assertNotIn(forbidden, source.split("\non:\n", 1)[1])


if __name__ == "__main__":
    unittest.main()
