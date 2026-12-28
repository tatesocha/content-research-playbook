"""Checks editorial routing structure, not human language/visual quality."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MarketingReviewRoutes(unittest.TestCase):
    def test_existing_content_entrypoints_reach_inventory(self):
        target = ROOT / "templates/marketing-distinctiveness.md"
        for path in ("AGENTS.md", "README.md", "skills/content-evidence-cycle/SKILL.md",
                     "skills/content-evidence-cycle/references/review-checklist.md",
                     "skills/content-evidence-cycle/references/dependencies.md"):
            doc = ROOT / path
            links = re.findall(r"\]\(([^)]+)\)", doc.read_text())
            local = [(doc.parent / x.split("#", 1)[0]).resolve() for x in links if "://" not in x]
            self.assertIn(target.resolve(), local, path)
        self.assertTrue(target.is_file())
        mapping = (ROOT / "skills/content-evidence-cycle/references/dependencies.md").read_text()
        pins = re.findall(r"/blob/([0-9a-f]{40})/skills/design/artifact-preflight/references/marketing-distinctiveness\.md", mapping)
        self.assertEqual(len(pins), 1)
        self.assertIn(f"/tree/{pins[0]}/skills/studio/website-art-director", mapping)


if __name__ == "__main__":
    unittest.main()
