import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "imagine_os" / "modules.json"
PUBLISHED_MANIFEST = ROOT / "site" / "modules.json"
ALLOWED_STATUSES = {
    "available",
    "source_present",
    "documented",
    "prototype",
    "alpha",
    "planned",
}


class ImagineOSManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_schema_version_and_product(self):
        self.assertEqual(self.data["schema_version"], 1)
        self.assertEqual(self.data["product"], "AURELIA_IMAGINE_OS")
        self.assertEqual(self.data["default_mode"], "offline")

    def test_published_catalog_matches_canonical_manifest(self):
        published = json.loads(PUBLISHED_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(published, self.data)

    def test_module_ids_are_unique_and_nonempty(self):
        modules = self.data["modules"]
        ids = [module["id"] for module in modules]
        self.assertTrue(ids)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(isinstance(value, str) and value for value in ids))

    def test_each_module_has_a_truthful_status_and_launch_contract(self):
        for module in self.data["modules"]:
            with self.subTest(module=module.get("id")):
                self.assertTrue(module.get("name"))
                self.assertIn(module.get("status"), ALLOWED_STATUSES)
                self.assertIsInstance(module.get("capabilities"), list)
                self.assertIsInstance(module.get("launch"), dict)
                self.assertTrue(module["launch"].get("kind"))
                self.assertTrue(
                    module["launch"].get("path")
                    or module["launch"].get("command")
                )
                self.assertTrue(module.get("health_source"))


if __name__ == "__main__":
    unittest.main()
