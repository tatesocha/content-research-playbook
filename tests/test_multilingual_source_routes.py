"""Structural routing only; no audio/source/translation or publication verification."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = "skills/research-evidence/references/multilingual-source-review.md"

class MultilingualSourceRoutes(unittest.TestCase):
    def test_existing_skill_and_start_route(self):
        self.assertEqual(len(list(ROOT.glob("skills/*/SKILL.md"))), 3)
        skill = ROOT / "skills/research-evidence/SKILL.md"
        self.assertIn("](references/multilingual-source-review.md)", skill.read_text())
        self.assertIn("](" + REFERENCE + ")", (ROOT / "README.md").read_text())
        self.assertTrue((ROOT / REFERENCE).is_file())

    def test_reference_retains_all_review_boundaries(self):
        text = (ROOT / REFERENCE).read_text()
        for heading in ("## 1. Find and qualify the original source",
                        "## 2. Keep source, transcript, translation and analysis separate",
                        "## 3. Evaluation plan and admission",
                        "## 4. Language-specific reference and review",
                        "## 5. Proposed multilingual web/PDF handoff (not deployment)",
                        "## 6. Handoff receipt"):
            self.assertIn(heading, text)
        for boundary in ("Spanish", "Korean", "Modern Standard Arabic", "WER", "CER",
                         "diarization error rate", "HOLD", "native/bilingual reviewer",
                         'dir="rtl"', "hreflang", "no site changes"):
            self.assertIn(boundary, text)
        # Existing mandatory gates are linked, not replaced by language-specific lint.
        for link in ("../../../templates/source-ledger.md",
                     "../../../templates/research-quality.md",
                     "../../../templates/publication-depth.md"):
            self.assertIn("](" + link + ")", text)

if __name__ == "__main__":
    unittest.main()
