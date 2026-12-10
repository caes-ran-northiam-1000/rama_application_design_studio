"""Focused unit checks for the brief model and pure Markdown generator."""
import unittest

from application_design_brief_studio.models import ProjectDocument
from application_design_brief_studio.services.brief_export import build_brief


class ProjectDocumentTests(unittest.TestCase):
    def test_versioned_json_shape_round_trips(self):
        original = ProjectDocument("Mobile application", {"product_name": "Example"})
        restored = ProjectDocument.from_dict(original.to_dict())
        self.assertEqual(restored.product_type, original.product_type)
        self.assertEqual(restored.values, original.values)


class BriefExportTests(unittest.TestCase):
    def test_brief_contains_product_sections_and_approval(self):
        brief = build_brief({"product_name": "Example", "platforms": ["iOS"]}, "Mobile application")
        self.assertIn("# Example — Mobile application Design Brief", brief)
        self.assertIn("## 04. Platform & architecture", brief)
        self.assertIn("iOS", brief)
        self.assertIn("## Approval", brief)


if __name__ == "__main__":
    unittest.main()
