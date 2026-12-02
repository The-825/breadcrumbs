import importlib.util
import json
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("sync_labels", KIT / "sync_labels.py")
sync_labels = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync_labels)


class SyncLabelsTests(unittest.TestCase):
    def test_selftest_passes(self):
        sync_labels.selftest()

    def test_ship_it_is_the_approval_label_and_greenlight_the_alias(self):
        core = {l["name"]: l for l in json.loads((KIT / "labels.json").read_text())["groups"]["core"]}
        self.assertNotIn("Deprecated", core["ship-it"]["description"])
        self.assertTrue(core["greenlight"]["description"].startswith("Deprecated alias for ship-it"))

    def test_plan_never_proposes_a_delete(self):
        creates, updates = sync_labels.plan(
            [{"name": "bug", "color": "D73A4A", "description": "x"}],
            {"stale": {"name": "stale", "color": "ffffff", "description": ""}},
        )
        self.assertEqual([c["name"] for c in creates], ["bug"])
        self.assertEqual(updates, [])


if __name__ == "__main__":
    unittest.main()
