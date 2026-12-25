"""Distribution checks that run without API access or a seller account."""
from pathlib import Path
import re
import tempfile
import unittest

from package_skill import NAME, ROOT, FILES, run

SKILL = ROOT / "skills" / NAME
EXAMPLES = ROOT / "examples" / NAME


class Distribution(unittest.TestCase):
    def test_local_references(self):
        for file in [ROOT / "README.md", EXAMPLES / "README.md", SKILL / "README.md",
                     SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", file.read_text("utf-8")):
                if link.startswith(("https://", "mailto:")):
                    continue
                target = (file.parent / link).resolve()
                base = SKILL if file.is_relative_to(SKILL) else ROOT
                self.assertTrue(target.is_relative_to(base) and target.is_file(), link)

    def test_no_campaign_parameters_in_skill(self):
        for name in FILES:
            if not name.endswith(".xlsx"):
                self.assertNotIn("utm_", (SKILL / name).read_text("utf-8"))

    def test_website_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            def example(key):
                result = run(SKILL, "run", "--request", EXAMPLES / (key + ".json"),
                             "--out", Path(tmp) / key, bare=True)
                self.assertTrue(result["verification"]["passed"])
                return result["items"][0]["display_values"]

            unit = example("one-unit")
            self.assertEqual([unit[k] for k in ("unit_profit", "margin", "roi")],
                             ["$6.00", "20.00%", "36.36%"])
            self.assertEqual(unit["break_even"]["minimum_price"], "$22.95")
            target = example("target-price")
            self.assertEqual(target["target_margin_price"]["minimum_price"], "$30.00")
            self.assertEqual(target["break_even"]["minimum_price"], "$21.18")
            self.assertIsNone(target["roi"])
