"""Local review storage checks using a temporary directory and mocked source reads."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


SOURCE = Path(__file__).resolve().parents[1] / "review_gate.py"
spec = importlib.util.spec_from_file_location("review_gate", SOURCE)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
HEAD = "a" * 40
KEY = "b" * 64


class ReviewAuditTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = folder.name
        self.path = Path(self.repo) / (KEY + ".json")
        self.log = Path(self.repo) / gate.LOG_NAME
        for name, result in (
            ("measure", (22, KEY)),
            ("authors", {"writer@example.test"}),
            ("review_mode", "required"),
            ("receipt_path", str(self.path)),
            ("log_path", str(self.log)),
        ):
            stub = patch.object(gate, name, return_value=result)
            stub.start()
            self.addCleanup(stub.stop)

    def record(self, reviewer="Reader"):
        return gate.record(self.repo, HEAD, "main", reviewer, "clean", "", "agent", "synthetic-run")

    def accepted(self, head=HEAD):
        return gate.check(self.repo, head, "codex/example", "main")[0]

    def test_success_requires_matching_audit_and_preserves_diff_based_rebase(self):
        self.assertEqual(self.record(), str(self.path))
        value = json.loads(self.path.read_text(encoding="utf-8"))
        row = json.loads(self.log.read_text(encoding="utf-8"))
        self.assertEqual(row["event"], "recorded")
        self.assertEqual([row[key] for key in gate.AUDIT_FIELDS],
                         [value[key] for key in gate.AUDIT_FIELDS])
        self.assertTrue(self.accepted())
        self.assertTrue(self.accepted("c" * 40))

    def test_missing_or_unreadable_audit_refuses_existing_receipt(self):
        self.record()
        self.log.unlink()
        self.assertFalse(self.accepted())
        self.log.mkdir()
        self.assertFalse(self.accepted())

    def test_log_sync_failure_publishes_no_clean_receipt(self):
        with patch.object(gate.os, "fsync", side_effect=OSError("synthetic sync failure")):
            with self.assertRaisesRegex(SystemExit, "No new receipt"):
                self.record()
        self.assertFalse(self.path.exists())
        self.assertFalse(self.accepted())

    def test_failed_log_append_keeps_the_previous_receipt(self):
        self.record()
        previous = self.path.read_bytes()
        with patch.object(gate, "_log", side_effect=SystemExit("synthetic append failure")):
            with self.assertRaisesRegex(SystemExit, "append failure"):
                self.record("Second Reader")
        self.assertEqual(self.path.read_bytes(), previous)
        self.assertTrue(self.accepted())

    def test_failed_receipt_replace_leaves_audit_without_approval(self):
        with patch.object(gate.os, "replace", side_effect=OSError("synthetic replace failure")):
            with self.assertRaisesRegex(SystemExit, "could not publish"):
                self.record()
        self.assertTrue(self.log.is_file())
        self.assertEqual(list(Path(self.repo).iterdir()), [self.log])
        self.assertFalse(self.accepted())
