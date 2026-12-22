import json
import os
import tempfile
import unittest
from k2_lab.run_ledger import append_record, read_ledger, verify_ledger


class RunLedgerTests(unittest.TestCase):
    def test_append_and_verify_multiple_records(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "runs.jsonl")
            append_record(path, "003", 13, {"status": "SIMULATION_ONLY", "value": 4})
            append_record(path, "004", 14, {"status": "SIMULATION_ONLY", "value": 5})
            records = read_ledger(path)
            result = verify_ledger(records)
            self.assertTrue(result["valid"])
            self.assertEqual(result["entries_checked"], 2)
            self.assertEqual(records[1]["previous_hash"], records[0]["hash"])

    def test_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "runs.jsonl")
            append_record(path, "003", 13, {"value": 4})
            records = read_ledger(path)
            records[0]["result"]["value"] = 999
            self.assertFalse(verify_ledger(records)["valid"])

    def test_broken_chain_is_detected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "runs.jsonl")
            append_record(path, "003", 13, {"value": 4})
            append_record(path, "003", 14, {"value": 5})
            records = read_ledger(path)
            records[1]["previous_hash"] = "f" * 64
            self.assertIn("Broken previous-hash", verify_ledger(records)["error"])

    def test_invalid_ledger_refuses_append(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "runs.jsonl")
            append_record(path, "003", 13, {"value": 4})
            records = read_ledger(path)
            records[0]["result"]["value"] = 100
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(json.dumps(records[0]) + "\n")
            with self.assertRaises(ValueError):
                append_record(path, "003", 14, {"value": 5})


if __name__ == "__main__":
    unittest.main()
