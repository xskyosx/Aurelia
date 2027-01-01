import json
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from ai_core.runtime import AureliaCore
from ai_core.web_api import make_server


class FakeProvider:
    name = "test-provider"

    def generate(self, messages):
        return "LUNA received: " + messages[-1]["content"]


class FakeResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, _limit=-1):
        return json.dumps({"devices": [{"name": "test-device"}]}).encode("utf-8")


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

    @patch("ai_core.web_api.urlopen", return_value=FakeResponse())
    def test_dream_forge_reports_comfyui_health_and_adapter_readiness(self, opener):
        request = Request(self.base + "/api/dream-forge/status",
                          headers={"Origin": "https://preview.example"})
        with urlopen(request) as response:
            payload = json.loads(response.read().decode("utf-8"))
            self.assertEqual(response.headers["Access-Control-Allow-Origin"],
                             "https://preview.example")
        opener.assert_called_once_with(
            "http://127.0.0.1:8188/system_stats", timeout=1.5
        )
        self.assertTrue(payload["comfyui"]["available"])
        self.assertTrue(payload["generation_enabled"])
        self.assertEqual(payload["adapter"], "dream-forge.local.v1")

    @patch("ai_core.web_api.dream_forge.installed_checkpoints", return_value=[])
    def test_capabilities_reports_no_models_without_server_error(self, _models):
        request = Request(self.base + "/api/dream-forge/capabilities")
        with urlopen(request) as response:
            payload = json.loads(response.read().decode("utf-8"))
            self.assertEqual(response.status, 200)
        self.assertFalse(payload["generation_enabled"])
        self.assertEqual(payload["checkpoints"], [])

    @patch("ai_core.web_api.dream_forge.cancel_job",
           return_value={"ok": True, "job_id": "deadbeef-1234",
                         "cancelled": True, "status": "cancelled"})
    def test_dream_forge_cancel_route_returns_job_cancellation(self, cancel_job):
        request = Request(
            self.base + "/api/dream-forge/jobs/deadbeef-1234/cancel",
            method="POST",
        )
        with urlopen(request) as response:
            payload = json.loads(response.read().decode("utf-8"))
            self.assertEqual(response.status, 200)
        self.assertTrue(payload["cancelled"])
        cancel_job.assert_called_once_with("deadbeef-1234")

    @patch("ai_core.web_api.dream_forge.get_image",
           return_value=(b"\\x89PNG\\r\\n\\x1a\\nimage-data", "image/png"))
    def test_dream_forge_image_route_returns_validated_image_bytes(self, get_image):
        request = Request(
            self.base + "/api/dream-forge/image?filename=result.png&subfolder=&type=output",
            headers={"Origin": "https://preview.example",
                     "Accept": "image/png"},
        )
        with urlopen(request) as response:
            body = response.read()
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers["Content-Type"], "image/png")
            self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
            self.assertEqual(response.headers["Access-Control-Allow-Origin"],
                             "https://preview.example")
        self.assertTrue(body.startswith(b"\\x89PNG\\r\\n\\x1a\\n"))
        get_image.assert_called_once_with("result.png", "", "output")

    def test_dream_forge_image_route_rejects_duplicate_parameters(self):
        request = Request(
            self.base + "/api/dream-forge/image?filename=a.png&filename=b.png"
        )
        with self.assertRaises(HTTPError) as error:
            urlopen(request)
        self.assertEqual(error.exception.code, 400)

    @patch("ai_core.web_api.urlopen", side_effect=OSError("connection refused"))
    def test_dream_forge_reports_missing_comfyui_as_unavailable(self, _opener):
        request = Request(self.base + "/api/dream-forge/status")
        with urlopen(request) as response:
            payload = json.loads(response.read().decode("utf-8"))
        self.assertFalse(payload["comfyui"]["available"])
        self.assertEqual(payload["comfyui"]["reason"],
                         "not-running-or-unreachable")
        self.assertFalse(payload["generation_enabled"])

    def test_private_network_preflight_is_allowed_for_approved_origin(self):
        request = Request(
            self.base,
            headers={
                "Origin": "https://preview.example",
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Private-Network": "true",
            },
            method="OPTIONS",
        )
        with urlopen(request) as response:
            self.assertEqual(response.status, 204)
            self.assertEqual(response.headers["Access-Control-Allow-Origin"],
                             "https://preview.example")
            self.assertEqual(response.headers["Access-Control-Allow-Private-Network"],
                             "true")
            self.assertIn("GET", response.headers["Access-Control-Allow-Methods"])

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
