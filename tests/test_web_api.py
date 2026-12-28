import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from ai_core.runtime import AureliaCore
from ai_core.web_api import make_server


class FakeProvider:
    name = "test-provider"

    def generate(self, messages):
        return "LUNA received: " + messages[-1]["content"]


class WebBridgeTests(unittest.TestCase):
    def setUp(self):
        self.server = make_server(
            core=AureliaCore(FakeProvider()),
            port=0,
            allowed_origins={"https://preview.example"},
        )
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:%s" % self.server.server_port

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def test_status_reports_local_runtime_and_cors(self):
        request = Request(self.base + "/api/status",
                          headers={"Origin": "https://preview.example"})
        with urlopen(request) as response:
            payload = json.loads(response.read().decode("utf-8"))
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers["Access-Control-Allow-Origin"],
                             "https://preview.example")
        self.assertEqual(payload["runtime"], "local-python")
        self.assertEqual(payload["bind"], "loopback")
        self.assertFalse(payload["memory_enabled"])

    def test_chat_uses_existing_assistant_core(self):
        request = Request(
            self.base + "/api/chat",
            data=json.dumps({"prompt": "hello"}).encode("utf-8"),
            headers={"Content-Type": "application/json",
                     "Origin": "https://preview.example"},
            method="POST",
        )
        with urlopen(request) as response:
            payload = json.loads(response.read().decode("utf-8"))
        self.assertIn("LUNA received: hello", payload["answer"])
        self.assertEqual(payload["engine"], "test-provider")

    def test_unapproved_origin_is_rejected(self):
        request = Request(self.base + "/api/status",
                          headers={"Origin": "https://untrusted.example"})
        with self.assertRaises(HTTPError) as error:
            urlopen(request)
        self.assertEqual(error.exception.code, 403)

    def test_public_bind_is_rejected(self):
        with self.assertRaises(ValueError):
            make_server(host="0.0.0.0", port=0)


if __name__ == "__main__":
    unittest.main()
