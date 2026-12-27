import json
import tempfile
import unittest
from pathlib import Path

from nexus.project_fabric import ManifestError, ProjectFabric


def manifest(project_id="ug013"):
    return {
        "schema_version": 1,
        "project_id": project_id,
        "name": "UG-013",
        "description": "Educational virtual compute and mesh simulations.",
        "source_repositories": ["https://github.com/xskyosx/luna-os"],
        "dependencies": [],
        "maturity": "simulation",
    }


class ProjectFabricTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.fabric = ProjectFabric(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_register_and_read_manifest(self):
        created = self.fabric.register(manifest())
        loaded = self.fabric.get("ug013")
        self.assertEqual(created, loaded)
        self.assertEqual(loaded.maturity, "simulation")
        self.assertEqual(len(self.fabric.list_projects()), 1)

    def test_rejects_path_traversal_project_id(self):
        with self.assertRaises(ManifestError):
            self.fabric.register(manifest("../outside"))

    def test_rejects_unknown_schema(self):
        data = manifest()
        data["schema_version"] = 2
        with self.assertRaises(ManifestError):
            self.fabric.register(data)

    def test_duplicate_project_is_rejected(self):
        self.fabric.register(manifest())
        with self.assertRaises(FileExistsError):
            self.fabric.register(manifest())

    def test_registration_writes_verifiable_provenance(self):
        self.fabric.register(manifest())
        valid, count = self.fabric.verify_ledger()
        self.assertTrue(valid)
        self.assertEqual(count, 1)

    def test_ledger_detects_modified_event(self):
        self.fabric.register(manifest())
        ledger = Path(self.temp.name) / "provenance.jsonl"
        event = json.loads(ledger.read_text(encoding="utf-8"))
        event["details"]["maturity"] = "validated"
        ledger.write_text(json.dumps(event) + "\n", encoding="utf-8")
        valid, count = self.fabric.verify_ledger()
        self.assertFalse(valid)
        self.assertEqual(count, 0)


if __name__ == "__main__":
    unittest.main()
