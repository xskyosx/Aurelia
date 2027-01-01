import unittest
from unittest.mock import patch

from ai_core import dream_forge


class DreamForgeAdapterTests(unittest.TestCase):
    def test_workflow_is_fixed_and_uses_only_bounded_parameters(self):
        workflow = dream_forge.build_workflow(
            "a crystal city", "model.safetensors", 768, 768, 20, 7.0, 42
        )
        self.assertEqual(set(workflow), {"1", "2", "3", "4", "5", "6", "7"})
        self.assertEqual(workflow["1"]["class_type"], "CheckpointLoaderSimple")
        self.assertEqual(workflow["2"]["inputs"]["text"], "a crystal city")
        self.assertEqual(workflow["4"]["inputs"]["batch_size"], 1)
        self.assertEqual(workflow["5"]["inputs"]["steps"], 20)
        self.assertEqual(workflow["7"]["inputs"]["filename_prefix"],
                         "aurelia_dream_forge")

    def test_rejects_arbitrary_workflow_and_invalid_settings(self):
        with self.assertRaises(ValueError):
            dream_forge._settings({"prompt": "test", "workflow": {"arbitrary": {}}})
        with self.assertRaises(ValueError):
            dream_forge._settings({"prompt": "test", "steps": 999})
        with self.assertRaises(ValueError):
            dream_forge._settings({"prompt": "test", "aspect_ratio": "custom"})
        with self.assertRaises(ValueError):
            dream_forge._settings({"prompt": "x" * 4001})

    @patch("ai_core.dream_forge._json_request")
    def test_submission_discovers_installed_model_and_posts_fixed_graph(self, request):
        request.side_effect = [
            {"CheckpointLoaderSimple": {"input": {"required": {
                "ckpt_name": [["local-model.safetensors"]]
            }}}},
            {"prompt_id": "12345678-abcd-1234-abcd-123456789012"},
        ]
        result = dream_forge.submit_generation({
            "prompt": "a violet observatory", "aspect_ratio": "16:9",
            "steps": 18, "seed": 7,
        })
        self.assertEqual(result["status"], "queued")
        self.assertEqual(result["checkpoint"], "local-model.safetensors")
        self.assertEqual(result["width"], 1024)
        self.assertEqual(result["height"], 576)
        posted = request.call_args_list[1]
        self.assertEqual(posted.args[0], "/prompt")
        self.assertEqual(posted.kwargs["method"], "POST")
        self.assertIn("prompt", posted.kwargs["payload"])
        self.assertEqual(posted.kwargs["payload"]["client_id"],
                         "aurelia-dream-forge")

    @patch("ai_core.dream_forge._json_request")
    def test_cancel_removes_only_a_queued_job(self, request):
        request.side_effect = [
            {"queue_pending": [[1, "deadbeef-1234", {}, [], {}]],
             "queue_running": []},
            {},
        ]
        result = dream_forge.cancel_job("deadbeef-1234")
        self.assertTrue(result["cancelled"])
        self.assertEqual(result["status"], "cancelled")
        self.assertEqual(request.call_args_list[1].args[0], "/queue")
        self.assertEqual(request.call_args_list[1].kwargs["method"], "POST")
        self.assertEqual(request.call_args_list[1].kwargs["payload"],
                         {"delete": ["deadbeef-1234"]})

    @patch("ai_core.dream_forge._json_request")
    def test_cancel_does_not_interrupt_an_active_job(self, request):
        request.return_value = {
            "queue_pending": [],
            "queue_running": [[1, "deadbeef-1234", {}, [], {}]],
        }
        result = dream_forge.cancel_job("deadbeef-1234")
        self.assertFalse(result["cancelled"])
        self.assertEqual(result["status"], "running")
        request.assert_called_once_with("/queue")

    @patch("ai_core.dream_forge._json_request")
    def test_job_response_exposes_only_safe_image_metadata(self, request):
        request.return_value = {
            "deadbeef-1234": {
                "status": {"completed": True},
                "outputs": {"7": {"images": [
                    {"filename": "result.png", "subfolder": "", "type": "output"},
                    {"filename": "../secret.png", "subfolder": "/etc", "type": "output"},
                ]}},
            }
        }
        result = dream_forge.get_job("deadbeef-1234")
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["images"], [
            {"filename": "result.png", "subfolder": "", "type": "output"}
        ])

    @patch("ai_core.dream_forge._open")
    def test_image_proxy_fetches_fixed_endpoint_and_validates_png(self, opener):
        class Headers:
            def get_content_type(self):
                return "image/png"
        class Response:
            headers = Headers()
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                return False
            def read(self, _limit):
                return b"\\x89PNG\\r\\n\\x1a\\n" + b"payload"
        opener.return_value = Response()
        body, mime = dream_forge.get_image("render one.png", "dreams/session-1")
        self.assertEqual(mime, "image/png")
        self.assertTrue(body.startswith(b"\\x89PNG\\r\\n\\x1a\\n"))
        request = opener.call_args.args[0]
        self.assertTrue(request.full_url.startswith(
            "http://127.0.0.1:8188/view?"
        ))
        self.assertIn("filename=render+one.png", request.full_url)

    @patch("ai_core.dream_forge._open")
    def test_image_proxy_rejects_traversal_and_wrong_mime(self, opener):
        with self.assertRaises(ValueError):
            dream_forge.get_image("../private.png")
        opener.assert_not_called()

        class Headers:
            def get_content_type(self):
                return "text/html"
        class Response:
            headers = Headers()
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                return False
            def read(self, _limit):
                return b"<html>not an image</html>"
        opener.return_value = Response()
        with self.assertRaises(ValueError):
            dream_forge.get_image("result.png")

    def test_job_id_is_validated_before_request(self):
        with patch("ai_core.dream_forge._json_request") as request:
            with self.assertRaises(ValueError):
                dream_forge.get_job("../../etc/passwd")
            request.assert_not_called()


if __name__ == "__main__":
    unittest.main()
