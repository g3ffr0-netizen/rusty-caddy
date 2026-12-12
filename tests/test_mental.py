import os
import tempfile
import unittest
from pathlib import Path

from caddy import mental as M
import mental_coach_ui as MC


class MentalCoachTests(unittest.TestCase):
    def test_summarize_commitment_empty_and_grades(self):
        empty = M.summarize_commitment({})
        self.assertEqual(empty.tracked_holes, 0)
        self.assertEqual(empty.pct, 0.0)
        self.assertEqual(empty.current_streak, 0)
        self.assertEqual(empty.grade, "Start Tracking")

        locked = M.summarize_commitment({i: True for i in range(1, 11)})
        self.assertEqual(locked.tracked_holes, 10)
        self.assertEqual(locked.committed_holes, 10)
        self.assertEqual(locked.skipped_holes, 0)
        self.assertEqual(locked.pct, 100.0)
        self.assertEqual(locked.current_streak, 10)
        self.assertEqual(locked.grade, "Tour Locked (90%+)")

        solid = M.summarize_commitment({1: True, 2: False, 3: True, 4: True, 5: True})
        self.assertEqual(solid.pct, 80.0)
        self.assertEqual(solid.current_streak, 3)
        self.assertEqual(solid.grade, "Solid (75–89%)")

        refocus = M.summarize_commitment({1: True, 2: False, 3: False})
        self.assertEqual(refocus.pct, 33.3)
        self.assertEqual(refocus.current_streak, 0)
        self.assertEqual(refocus.grade, "Refocus (<75%)")

    def test_mental_html_self_contained_and_prompts_present(self):
        out = MC._mental_reset_html("Turn · Drop · Post")
        self.assertNotIn("http://", out)
        self.assertNotIn("https://", out)
        self.assertIn("Think Box", out)
        self.assertIn("Play Box", out)
        self.assertIn("10-Second Bad Shot Flush", out)
        self.assertIn("Turn · Drop · Post", out)

    def test_app_renders_mental_coach_panel_without_errors(self):
        try:
            from streamlit.testing.v1 import AppTest
        except ImportError:  # pragma: no cover
            self.skipTest("streamlit not installed")
        app = str(Path(__file__).resolve().parents[1] / "caddy_app.py")
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["RUSTY_CADDY_DATA"] = tmp
            try:
                at = AppTest.from_file(app, default_timeout=60).run()
                self.assertFalse(at.exception, [e.value for e in at.exception])
                btn_labels = [b.label for b in at.button]
                self.assertIn("✅ Stuck to Routine", btn_labels)
                self.assertIn("❌ Skipped Routine", btn_labels)
            finally:
                os.environ.pop("RUSTY_CADDY_DATA", None)


if __name__ == "__main__":
    unittest.main()
