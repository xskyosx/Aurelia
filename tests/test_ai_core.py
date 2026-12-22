import os
import tempfile
import unittest
from ai_core.runtime import AureliaCore, LocalProvider, build_core
from ai_core.memory import append_memory, read_memory

class FakeProvider:
    def generate(self, messages): return "received: " + messages[-1]["content"]

class AICoreTests(unittest.TestCase):
    def test_local_core_starts_without_credentials(self):
        core = build_core("local")
        self.assertIsInstance(core.provider, LocalProvider)
        self.assertIn("simulation", core.ask("Explain the K2 simulation").lower())
    def test_provider_receives_prompt(self):
        self.assertEqual(AureliaCore(FakeProvider()).ask("hello"), "received: hello")
    def test_empty_prompt_rejected(self):
        with self.assertRaises(ValueError): AureliaCore().ask("  ")
    def test_history_is_bounded(self):
        core = AureliaCore(FakeProvider(), history_limit=4)
        for index in range(8): core.ask("message %d" % index)
        self.assertLessEqual(len(core.history), 4)
        self.assertEqual(core.history[0]["role"], "system")
    def test_memory_is_local_jsonl(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "memory.jsonl")
            append_memory(path, "user", "test entry")
            self.assertEqual(read_memory(path)[0]["content"], "test entry")

if __name__ == "__main__": unittest.main()
