import json
import tempfile
import unittest
from pathlib import Path

from luna_suite.assembly import AssemblyError, LunaVM
from luna_suite.continuity import ContinuityLedger
from luna_suite.embodiment import EmbodimentBridge
from luna_suite.mission_control import self_check
from luna_suite.symbols import SymbolError, decode, encode, reference_vector

TEST_PASSPHRASE = "test-only-passphrase-013"


class SymbolLabTests(unittest.TestCase):
    def test_round_trip(self):
        self.assertEqual(decode(encode("000110").encoded), "000110")

    def test_reserved_pair_is_rejected(self):
        with self.assertRaises(SymbolError):
            encode("0011")

    def test_reference_is_not_misrepresented_as_encoded_output(self):
        self.assertEqual(reference_vector()["status"], "REFERENCE_ONLY_NOT_DERIVED_FROM_STARTER_TABLE")


class AssemblyTests(unittest.TestCase):
    def test_demo_program(self):
        result = LunaVM().run("SET A 7\nSET B -2\nADD A B\nPRINT A\nK2 A\nPRINT A\nHALT")
        self.assertEqual(result.output, ["5.0", "-5.0"])

    def test_loop_is_bounded(self):
        with self.assertRaises(AssemblyError):
            LunaVM(max_steps=8).run("LOOP:\nJMP LOOP\nHALT")

    def test_requires_halt(self):
        with self.assertRaises(AssemblyError):
            LunaVM().run("SET A 1")


class ContinuityTests(unittest.TestCase):
    def test_add_edit_delete_and_verify(self):
        with tempfile.TemporaryDirectory() as folder:
            ledger = ContinuityLedger(Path(folder) / "continuity.enc.json", TEST_PASSPHRASE)
            item = ledger.add("first", "hello", tags=["demo"])
            ledger.edit(item, text="updated")
            self.assertEqual(ledger.list()[0]["text"], "updated")
            ledger.delete(item)
            self.assertEqual(ledger.list(), [])
            self.assertTrue(ledger.verify_file()["valid"])

    def test_plaintext_is_not_written_and_wrong_password_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "continuity.enc.json"
            ledger = ContinuityLedger(path, TEST_PASSPHRASE)
            ledger.add("classified title", "private memory contents")
            raw = path.read_text(encoding="utf-8")
            self.assertNotIn("classified title", raw)
            self.assertNotIn("private memory contents", raw)
            with self.assertRaisesRegex(ValueError, "wrong passphrase"):
                ContinuityLedger(path, "another-test-passphrase").list()

    def test_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "continuity.enc.json"
            ledger = ContinuityLedger(path, TEST_PASSPHRASE)
            ledger.add("first", "hello")
            envelope = json.loads(path.read_text(encoding="utf-8"))
            envelope["ciphertext"] = envelope["ciphertext"][:-4] + "AAAA"
            path.write_text(json.dumps(envelope), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "wrong passphrase"):
                ledger.verify_file()


class EmbodimentTests(unittest.TestCase):
    def test_bridge_is_simulation_only(self):
        bridge = EmbodimentBridge()
        self.assertFalse(bridge.health()["hardware_connected"])
        self.assertFalse(bridge.health()["actuation_enabled"])


class MissionControlTests(unittest.TestCase):
    def test_self_check(self):
        self.assertTrue(self_check()["passed"])


if __name__ == "__main__":
    unittest.main()
