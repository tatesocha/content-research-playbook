"""Checks exact companion routing and editorial evidence boundaries, not human behavior."""
from pathlib import Path
import re
import unittest
ROOT = Path(__file__).resolve().parents[1]

class AIInteractionEditorialRoutes(unittest.TestCase):
    def test_pinned_design_companion_and_existing_checklist(self):
        mapping = (ROOT / "skills/content-evidence-cycle/references/dependencies.md").read_text()
        matches = re.findall(r"/blob/([0-9a-f]{40})/skills/design/artifact-preflight/references/ai-interaction-review\.md", mapping)
        self.assertEqual(len(matches), 1)
        for name in ("AGENTS.md", "skills/content-evidence-cycle/SKILL.md", "templates/publication-depth.md",
                     "skills/content-evidence-cycle/references/review-checklist.md"):
            doc = ROOT / name
            self.assertIn("dependencies.md", doc.read_text())
        checklist = (ROOT / "skills/content-evidence-cycle/references/review-checklist.md").read_text()
        for cue in ("before hints", "first observable misunderstanding", "hard validity separately",
                    "attractive invalid output stays HOLD", "AI-simulated user", "not independent human evidence",
                    "No contact, provider calls or spend"):
            self.assertIn(cue, checklist)
        self.assertIn("does not trigger on unrelated publications", (ROOT / "templates/publication-depth.md").read_text())

if __name__ == "__main__":
    unittest.main()
