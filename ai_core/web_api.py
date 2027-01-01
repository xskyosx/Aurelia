"""Loopback-only HTTP bridge for the AURÉLIA browser command center.

Run with: python -m ai_core.web_api
The server never binds to a public interface. It exposes chat/status and a
read-only Dream Forge health probe for the fixed local ComfyUI endpoint.
"""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from typing import Iterable
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import urlopen

from ai_core.runtime import build_core
from ai_core import dream_forge

MAX_BODY_BYTES = 16 * 1024
MAX_COMFYUI_STATUS_BYTES = 64 * 1024
COMFYUI_STATUS_URL = "http://127.0.0.1:8188/system_stats"
DEFAULT_ORIGINS = {
    "https://deploy-preview-14--aurelia-pjs7.netlify.app",
    "https://deploy-preview-15--aurelia-pjs7.netlify.app",
    "https://deploy-preview-32--aurelia-pjs7.netlify.app",
    "https://www.aureliapjs7netlify.forum",
    "https://aureliapjs7netlify.forum",
    "https://aurelia-pjs7.netlify.app",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
}


def _origin_set(values: Iterable[str] | None = None) -> set[str]:
    if values is not None:
        return {value.rstrip("/") for value in values if value}
    configured = os.environ.get("AURELIA_WEB_ALLOWED_ORIGINS", "")
    if configured.strip():
        return {item.strip().rstrip("/") for item in configured.split(",") if item.strip()}
    return set(DEFAULT_ORIGINS)


def _comfyui_health():
    """Probe only the fixed loopback ComfyUI status endpoint; never accept a URL."""
    try:
        with urlopen(COMFYUI_STATUS_URL, timeout=1.5) as response:
            if getattr(response, "status", 200) != 200:
                return {"ok": True, "available": False, "provider": "comfyui",
                        "reason": "unexpected-status"}
            raw = response.read(MAX_COMFYUI_STATUS_BYTES + 1)
        if len(raw) > MAX_COMFYUI_STATUS_BYTES:
            return {"ok": True, "available": False, "provider": "comfyui",
                    "reason": "response-too-large"}
        payload = json.loads(raw.decode("utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("status response must be an object")
        return {"ok": True, "available": True, "provider": "comfyui",
                "device_count": len(payload.get("devices", []))
                if isinstance(payload.get("devices", []), list) else None}
    except (OSError, URLError, TimeoutError):
        return {"ok": True, "available": False, "provider": "comfyui",
                "reason": "not-running-or-unreachable"}
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return {"ok": True, "available": False, "provider": "comfyui",
                "reason": "invalid-status-response"}


def make_server(core=None, host="127.0.0.1", port=8765, allowed_origins=None):
    """Create a loopback HTTP server; injectable core/port make it testable."""
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("AURÉLIA web bridge may bind only to loopback")
    assistant = core or build_core()
    origins = _origin_set(allowed_origins)
    conversation_lock = Lock()

    class Handler(BaseHTTPRequestHandler):
        server_version = "AureliaLocalBridge/0.2"

        def _send(self, status, payload=None, extra_headers=None):
            body = b"" if payload is None else json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            origin = self.headers.get("Origin")
            if origin and origin.rstrip("/") in origins:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Private-Network", "true")
            for key, value in (extra_headers or {}).items():
                self.send_header(key, value)
            self.end_headers()
            if body:
                self.wfile.write(body)

        def _send_binary(self, status, body, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; sandbox")
            origin = self.headers.get("Origin")
            if origin and origin.rstrip("/") in origins:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Private-Network", "true")
            self.end_headers()
            self.wfile.write(body)

        def _origin_allowed(self):
            origin = self.headers.get("Origin")
            return not origin or origin.rstrip("/") in origins

        def do_OPTIONS(self):
            if not self._origin_allowed():
                self._send(403, {"error": "Origin is not allowed"})
                return
            self._send(204, None, {
                "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type",
                "Access-Control-Max-Age": "600",
            })

        def do_GET(self):
            if not self._origin_allowed():
                self._send(403, {"error": "Origin is not allowed"})
                return
            parsed = urlsplit(self.path)
            path = parsed.path
            if path == "/api/dream-forge/image":
                query = parse_qs(parsed.query, keep_blank_values=True)
                if (set(query) - {"filename", "subfolder", "type"}
                        or any(len(values) != 1 for values in query.values())
                        or "filename" not in query):
                    self._send(400, {"error": "Invalid image reference fields"})
                    return
                try:
                    filename = query.get("filename", [""])[0]
                    subfolder = query.get("subfolder", [""])[0]
                    image_type = query.get("type", ["output"])[0]
                    body, mime = dream_forge.get_image(filename, subfolder, image_type)
                    self._send_binary(200, body, mime)
                except ValueError as exc:
                    self._send(400, {"error": str(exc)})
                except RuntimeError:
                    self._send(503, {"error": "Generated image is not available"})
                return
            if path == "/api/dream-forge/status":
                health = _comfyui_health()
                self._send(200, {
                    "ok": True,
                    "adapter": "dream-forge.local.v1",
                    "comfyui": health,
                    "generation_enabled": bool(health.get("available")),
                    "message": "Fixed-template local generation is available when a checkpoint is installed."
                    if health.get("available") else
                    "Local ComfyUI is not reachable; generation is unavailable.",
                })
                return
            if path == "/api/dream-forge/capabilities":
                try:
                    checkpoints = dream_forge.installed_checkpoints()
                    self._send(200, {
                        "ok": True, "provider": "comfyui",
                        "generation_enabled": bool(checkpoints),
                        "checkpoints": checkpoints[:100],
                    })
                except (RuntimeError, ValueError):
                    self._send(200, {
                        "ok": True, "provider": "comfyui",
                        "generation_enabled": False, "checkpoints": [],
                        "reason": "local-engine-unavailable-or-unconfigured",
                    })
                return
            if path.startswith("/api/dream-forge/jobs/"):
                job_id = path.rsplit("/", 1)[-1]
                try:
                    self._send(200, dream_forge.get_job(job_id))
                except ValueError as exc:
                    self._send(400, {"error": str(exc)})
                except RuntimeError:
                    self._send(503, {"error": "Local generation service is unavailable"})
                return
            if path != "/api/status":
                self._send(404, {"error": "Not found"})
                return
            provider = assistant.provider
            self._send(200, {
                "ok": True,
                "runtime": "local-python",
                "provider": getattr(provider, "name", type(provider).__name__),
                "active_provider": getattr(provider, "last_provider", None),
                "memory_enabled": bool(assistant.memory_path),
                "bind": "loopback",
            })

        def do_POST(self):
            if not self._origin_allowed():
                self._send(403, {"error": "Origin is not allowed"})
                return
            path = urlsplit(self.path).path
            cancel_prefix = "/api/dream-forge/jobs/"
            cancel_suffix = "/cancel"
            if path.startswith(cancel_prefix) and path.endswith(cancel_suffix):
                job_id = path[len(cancel_prefix):-len(cancel_suffix)]
                try:
                    self._send(200, dream_forge.cancel_job(job_id))
                except ValueError as exc:
                    self._send(400, {"error": str(exc)})
                except RuntimeError:
                    self._send(503, {"error": "Local generation service is unavailable"})
                return
            if path not in ("/api/chat", "/api/dream-forge/generate"):
                self._send(404, {"error": "Not found"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._send(400, {"error": "Invalid Content-Length"})
                return
            if length < 1 or length > MAX_BODY_BYTES:
                self._send(413 if length > MAX_BODY_BYTES else 400,
                           {"error": "Request body must be between 1 and 16384 bytes"})
                return
            try:
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._send(400, {"error": "Body must be valid UTF-8 JSON"})
                return
            if path == "/api/dream-forge/generate":
                try:
                    result = dream_forge.submit_generation(payload)
                    self._send(202, result)
                except ValueError as exc:
                    self._send(400, {"error": str(exc)})
                except RuntimeError:
                    self._send(503, {"error": "Local generation service is unavailable or not configured"})
                return
            prompt = payload.get("prompt") if isinstance(payload, dict) else None
            if not isinstance(prompt, str) or not prompt.strip():
                self._send(400, {"error": "A non-empty prompt is required"})
                return
            if len(prompt) > 8000:
                self._send(413, {"error": "Prompt is limited to 8000 characters"})
                return
            try:
                with conversation_lock:
                    answer = assistant.ask(prompt)
                    active = getattr(assistant.provider, "last_provider", None)
                self._send(200, {"ok": True, "answer": answer, "engine": active or
                                 getattr(assistant.provider, "name", "unknown")})
            except Exception as exc:
                self._send(500, {"error": "Assistant request failed: " + str(exc)})

        def log_message(self, _format, *_args):
            return

    return ThreadingHTTPServer((host, int(port)), Handler)


def main():
    host = os.environ.get("AURELIA_WEB_HOST", "127.0.0.1")
    port = int(os.environ.get("AURELIA_WEB_PORT", "8765"))
    server = make_server(host=host, port=port)
    print("AURÉLIA local bridge listening at http://%s:%s" % (host, port))
    print("Loopback only. Allowed browser origins: %s" %
          ", ".join(sorted(_origin_set())))
    print("Press Ctrl+C to stop. No remote service is opened.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nAURÉLIA bridge stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
