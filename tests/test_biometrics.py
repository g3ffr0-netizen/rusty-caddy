import os
import tempfile
import unittest
from pathlib import Path

from caddy import biometrics as B
import swing_biometrics_ui as SB


class BiometricsEngineTests(unittest.TestCase):
    def test_cross_dominant_lead_side_right_swinger(self):
        prof = B.classify_dominance("Right", "Left", "Left")
        self.assertEqual(prof.archetype, "Cross-Dominant Lead-Side")
        self.assertIn("Strong Left", prof.grip_cue)
        self.assertIn("Weak Right", prof.grip_cue)
        self.assertIn("Lead Eye", prof.eye_head_cue)
        self.assertIn("Front-Left / Back-Right", prof.footwork_cue)
        self.assertIn("Back-Left Heel", prof.footwork_cue)
        self.assertIn("Left Eye", prof.putting_cue)

    def test_cross_dominant_mirrors_for_left_swinger(self):
        prof = B.classify_dominance("Left", "Right", "Right")
        self.assertEqual(prof.archetype, "Cross-Dominant Lead-Side")
        self.assertIn("Strong Right", prof.grip_cue)
        self.assertIn("Weak Left", prof.grip_cue)
        self.assertIn("Front-Right / Back-Left", prof.footwork_cue)
        self.assertIn("Back-Right Heel", prof.footwork_cue)
        self.assertIn("Right Eye", prof.putting_cue)

    def test_ambidextrous_and_same_side_variants(self):
        ambi = B.classify_dominance("Right", "Ambidextrous", "Left")
        self.assertEqual(ambi.archetype, "Ambidextrous Lead-Led")
        same = B.classify_dominance("Right", "Right", "Right")
        self.assertEqual(same.archetype, "Same-Side Trail-Dominant")

    def test_progressive_levels_and_card_formatting(self):
        lvl0 = B.get_lessons_by_level(0)
        lvl1 = B.get_lessons_by_level(1)
        lvl2 = B.get_lessons_by_level(2)
        lvl3 = B.get_lessons_by_level(3)
        self.assertEqual(len(lvl0), 1)
        self.assertEqual(len(lvl1), 3)
        self.assertEqual(len(lvl2), 5)
        self.assertEqual(len(lvl3), 6)
        self.assertEqual(len(B.get_lessons_by_level(3, include_beginner=False)), 5)
        self.assertEqual(len(B.fulcrum_dict_list()), 3)

        prof = B.classify_dominance("Right", "Left", "Left")
        card = B.format_remote_lesson_card(
            student_name="Geoff",
            pro_name="Mangrove Pro",
            profile=prof,
            selected_lessons=[lvl3[-1]],
            club_used="Driver",
            notes="Firm left heel then snap left leg straight.",
        )
        self.assertIn("Geoff", card)
        self.assertIn("Mangrove Pro", card)
        self.assertIn("PRESS HEEL. POST STRAIGHT.", card)

    def test_html_components_self_contained_zero_external_urls(self):
        mib_html = SB._man_in_black_html("Right", "Left", "Left")
        vid_html = SB._video_biometrics_html()
        self.assertNotIn("http://", mib_html)
        self.assertNotIn("https://", mib_html)
        self.assertNotIn("http://", vid_html)
        self.assertNotIn("https://", vid_html)
        self.assertIn("golferRig", mib_html)
        self.assertIn("fulcrumLittleRock", mib_html)
        self.assertIn("fulcrumHub", mib_html)
        self.assertIn("fulcrumCrowbar", mib_html)
        self.assertIn("Level 0", mib_html)
        self.assertIn("drawCanvas", vid_html)

    def test_streamlit_app_renders_fourth_swing_lab_tab(self):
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
                labels = [t.label for t in at.tabs]
                for expected in ("🍺 Player", "🏆 Organiser", "🧠 Pro & Weather", "🕶️ Swing Lab"):
                    self.assertIn(expected, labels)
            finally:
                os.environ.pop("RUSTY_CADDY_DATA", None)


if __name__ == "__main__":
    unittest.main()
