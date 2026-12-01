import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestDataAssets(unittest.TestCase):
    def test_metrics_scope_and_no_private_paths(self):
        text = (ROOT / "data/recorded_metrics.json").read_text(encoding="utf-8")
        data = json.loads(text)
        self.assertEqual(data["model"]["parameters"], 8189195264)
        self.assertEqual(data["training"]["final_step"], 2516)
        self.assertFalse(data["training"]["production_promoted"])
        self.assertEqual(data["quality"]["objective_total"], 115)
        self.assertNotIn("/home/", text)
        self.assertNotIn("student_" + "server", text)
        self.assertNotIn("GPU-", text)

    def test_demo_is_self_contained_and_interactive(self):
        html = (ROOT / "demo/index.html").read_text(encoding="utf-8")
        self.assertIn("HeteroTrain Explorer", html)
        self.assertIn("id=\"p\"", html)
        self.assertIn("addEventListener", html)
        self.assertNotIn("http://", html)
        self.assertNotIn("https://", html)

    def test_skill_has_boundary(self):
        text = (ROOT / "skills/heterotrain-explorer/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Do not use to start, resume, kill", text)
        self.assertIn("private archive", text)


if __name__ == "__main__":
    unittest.main()
