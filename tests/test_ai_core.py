import json
import os
import tempfile
import unittest
from unittest.mock import patch
from ai_core.runtime import (AureliaCore, LocalProvider, LocalModelProvider,
                             FallbackProvider, build_core)
from ai_core.memory import append_memory, read_memory


class FakeProvider:
    name = "fake"

    def generate(self, messages):
        return "received: " + messages[-1]["content"]


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class AICoreTests(unittest.TestCase):
    def test_local_core_starts_without_credentials(self):
        core = build_core("local")
        self.assertIsInstance(core.provider, FallbackProvider)
        self.assertIn("offline", core.provider.name)
        self.assertIsNone(core.memory_path)

    def test_provider_receives_prompt(self):
        self.assertEqual(AureliaCore(FakeProvider()).ask("hello"), "received: hello")

    def test_empty_prompt_rejected(self):
        with self.assertRaises(ValueError):
            AureliaCore().ask("  ")

    def test_history_is_bounded(self):
        core = AureliaCore(FakeProvider(), history_limit=4)
        for index in range(8):
            core.ask("message %d" % index)
        self.assertLessEqual(len(core.history), 4)
        self.assertEqual(core.history[0]["role"], "system")

    def test_memory_is_local_jsonl(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "memory.jsonl")
            append_memory(path, "user", "test entry")
            self.assertEqual(read_memory(path)[0]["content"], "test entry")

    def test_missing_memory_file_is_empty(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(read_memory(os.path.join(folder, "missing.jsonl")), [])

    def test_runtime_memory_is_opt_in_and_survives_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "memory.jsonl")
            first = AureliaCore(FakeProvider(), memory_path=path)
            first.ask("remember this local test")
            second = AureliaCore(FakeProvider(), memory_path=path)
            self.assertEqual(second.history[-2]["content"], "remember this local test")
            self.assertEqual(second.history[-1]["content"],
                             "received: remember this local test")
            self.assertEqual(len(read_memory(path)), 2)

    def test_memory_path_environment_opt_in(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "memory.jsonl")
            with patch.dict(os.environ, {"AURELIA_MEMORY_PATH": path}):
                core = build_core("local")
            self.assertEqual(core.memory_path, path)

    def test_local_model_sends_no_authorization_header(self):
        provider = LocalModelProvider("http://127.0.0.1:8080/v1")
        payload = {"choices": [{"message": {"content": "local answer"}}]}

        def fake_open(request, timeout):
            self.assertNotIn("Authorization", request.headers)
            self.assertEqual(request.full_url,
                             "http://127.0.0.1:8080/v1/chat/completions")
            return FakeResponse(payload)

        with patch("ai_core.runtime.urllib.request.urlopen", side_effect=fake_open):
            self.assertEqual(provider.generate([{"role": "user", "content": "hi"}]),
                             "local answer")

    def test_local_model_rejects_non_loopback_url(self):
        with self.assertRaises(ValueError):
            LocalModelProvider("https://example.com/v1")

    def test_local_mode_falls_back_without_server(self):
        core = build_core("local")
        with patch.object(core.provider.primary, "generate",
                          side_effect=RuntimeError("offline")):
            answer = core.ask("hello")
        self.assertIn("LUNA", answer)
        self.assertEqual(core.provider.last_provider, "local-rule-based")

    def test_hosted_mode_still_requires_credentials(self):
        with patch.dict(os.environ, {"AURELIA_AI_API_KEY": "",
                                     "AURELIA_AI_MODEL": ""}):
            with self.assertRaises(ValueError):
                build_core("hosted")


if __name__ == "__main__":
    unittest.main()
