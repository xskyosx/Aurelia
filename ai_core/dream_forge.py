"""Safe, fixed-template ComfyUI adapter for Dream Forge.

The adapter never accepts workflow JSON, endpoint URLs, file paths, or model
names from callers. The checkpoint is selected from the local server's
installed-model list using an optional server-side environment setting.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from urllib.parse import quote, urlencode

BASE_URL = "http://127.0.0.1:8188"
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
MAX_PROMPT_CHARS = 4000
MAX_STEPS = 30
MAX_CFG = 12.0
MAX_SIDE = 1024
MIN_SIDE = 256
RATIOS = {
    "1:1": (768, 768),
    "16:9": (1024, 576),
    "9:16": (576, 1024),
    "4:3": (896, 640),
    "3:2": (960, 640),
}
JOB_ID_RE = re.compile(r"^[a-fA-F0-9-]{8,64}$")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _open(request, timeout=3.0):
    opener = urllib.request.build_opener(_NoRedirect)
    return opener.open(request, timeout=timeout)


def _json_request(path, method="GET", payload=None, timeout=3.0):
    if not path.startswith("/") or "://" in path or "\\.." in path or "/../" in path:
        raise ValueError("Invalid local adapter path")
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        BASE_URL + path, data=data, method=method,
        headers={"Accept": "application/json", "Content-Type": "application/json"},
    )
    try:
        with _open(request, timeout=timeout) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
        if len(raw) > MAX_RESPONSE_BYTES:
            raise ValueError("Local engine response exceeded size limit")
        decoded = json.loads(raw.decode("utf-8"))
        if not isinstance(decoded, dict):
            raise ValueError("Local engine returned an invalid response")
        return decoded
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise RuntimeError("Local ComfyUI is unavailable") from exc


def installed_checkpoints():
    """Return installed checkpoint names from ComfyUI object metadata."""
    info = _json_request("/object_info/CheckpointLoaderSimple")
    node = info.get("CheckpointLoaderSimple")
    if not isinstance(node, dict):
        raise RuntimeError("ComfyUI checkpoint metadata is unavailable")
    inputs = node.get("input", {}).get("required", {})
    choices = inputs.get("ckpt_name", [None])
    names = choices[0] if isinstance(choices, list) and choices else None
    if not isinstance(names, list):
        raise RuntimeError("ComfyUI returned an invalid checkpoint list")
    safe = [name for name in names if isinstance(name, str) and name and
            len(name) <= 240 and not any(ord(ch) < 32 for ch in name)]
    return safe


def _settings(payload):
    allowed = {"prompt", "aspect_ratio", "steps", "cfg", "seed"}
    if set(payload) - allowed:
        raise ValueError("Unsupported generation request fields")
    prompt = payload.get("prompt")
    ratio = payload.get("aspect_ratio", "1:1")
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > MAX_PROMPT_CHARS:
        raise ValueError("Prompt must contain 1 to 4000 characters")
    if ratio not in RATIOS:
        raise ValueError("Unsupported aspect ratio")
    width, height = RATIOS[ratio]
    steps = payload.get("steps", 20)
    cfg = payload.get("cfg", 7.0)
    seed = payload.get("seed", 0)
    if isinstance(steps, bool) or not isinstance(steps, int) or not 1 <= steps <= MAX_STEPS:
        raise ValueError("Steps must be an integer from 1 to 30")
    if isinstance(cfg, bool) or not isinstance(cfg, (int, float)) or not 1.0 <= cfg <= MAX_CFG:
        raise ValueError("CFG must be between 1 and 12")
    if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed <= 4294967295:
        raise ValueError("Seed must be an integer from 0 to 4294967295")
    if max(width, height) > MAX_SIDE or min(width, height) < MIN_SIDE:
        raise ValueError("Requested dimensions exceed safe limits")
    return prompt.strip(), width, height, steps, float(cfg), seed


def build_workflow(prompt, checkpoint, width, height, steps, cfg, seed):
    """Construct the only supported workflow from trusted node templates."""
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": checkpoint}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage", "inputs": {
            "width": width, "height": height, "batch_size": 1}},
        "5": {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": steps, "cfg": cfg, "sampler_name": "euler",
            "scheduler": "normal", "denoise": 1.0, "model": ["1", 0],
            "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0]}},
        "6": {"class_type": "VAEDecode", "inputs": {
            "samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {
            "filename_prefix": "aurelia_dream_forge", "images": ["6", 0]}},
    }


def submit_generation(payload):
    """Submit one bounded generation job to the fixed local ComfyUI instance."""
    if not isinstance(payload, dict):
        raise ValueError("Request must be a JSON object")
    prompt, width, height, steps, cfg, seed = _settings(payload)
    available = installed_checkpoints()
    configured = os.environ.get("AURELIA_COMFYUI_CHECKPOINT", "").strip()
    if configured:
        if configured not in available:
            raise RuntimeError("Configured checkpoint is not installed in ComfyUI")
        checkpoint = configured
    elif available:
        checkpoint = available[0]
    else:
        raise RuntimeError("No ComfyUI checkpoint models are installed")
    workflow = build_workflow(prompt, checkpoint, width, height, steps, cfg, seed)
    result = _json_request("/prompt", method="POST", payload={
        "prompt": workflow, "client_id": "aurelia-dream-forge",
    }, timeout=5.0)
    prompt_id = result.get("prompt_id")
    if not isinstance(prompt_id, str) or not JOB_ID_RE.fullmatch(prompt_id):
        raise RuntimeError("ComfyUI returned an invalid job identifier")
    return {
        "ok": True, "job_id": prompt_id, "provider": "comfyui",
        "checkpoint": checkpoint, "width": width, "height": height,
        "steps": steps, "seed": seed, "status": "queued",
    }



def cancel_job(job_id):
    """Cancel a queued job only; never interrupt unrelated active work."""
    if not isinstance(job_id, str) or not JOB_ID_RE.fullmatch(job_id):
        raise ValueError("Invalid job identifier")
    queue = _json_request("/queue")
    pending = queue.get("queue_pending", [])
    running = queue.get("queue_running", [])

    def contains(items):
        return isinstance(items, list) and any(
            isinstance(item, list) and len(item) > 1 and item[1] == job_id
            for item in items
        )

    if contains(running):
        return {
            "ok": True, "job_id": job_id, "cancelled": False,
            "status": "running",
            "reason": "ComfyUI cannot safely cancel one active job without interrupting other work.",
        }
    if contains(pending):
        _json_request("/queue", method="POST", payload={"delete": [job_id]})
        return {"ok": True, "job_id": job_id, "cancelled": True,
                "status": "cancelled"}
    current = get_job(job_id)
    if current["status"] == "completed":
        return {"ok": True, "job_id": job_id, "cancelled": False,
                "status": "completed", "reason": "Job has already completed."}
    return {"ok": True, "job_id": job_id, "cancelled": False,
            "status": current["status"], "reason": "Job is not in the pending queue."}

def get_job(job_id):
    """Read job state and safe output metadata; never return server file paths."""
    if not isinstance(job_id, str) or not JOB_ID_RE.fullmatch(job_id):
        raise ValueError("Invalid job identifier")
    history = _json_request("/history/" + quote(job_id, safe=""))
    record = history.get(job_id)
    if not isinstance(record, dict):
        return {"ok": True, "job_id": job_id, "status": "pending", "images": []}
    status = record.get("status", {})
    completed = bool(status.get("completed")) if isinstance(status, dict) else False
    outputs = record.get("outputs", {})
    images = []
    if isinstance(outputs, dict):
        for node in outputs.values():
            if not isinstance(node, dict):
                continue
            for item in node.get("images", []) if isinstance(node.get("images", []), list) else []:
                if not isinstance(item, dict):
                    continue
                filename = item.get("filename")
                subfolder = item.get("subfolder", "")
                image_type = item.get("type", "output")
                safe_filename = (
                    isinstance(filename, str) and filename not in ("", ".", "..")
                    and bool(re.fullmatch(r"[A-Za-z0-9._ -]{1,255}", filename))
                )
                safe_subfolder = (
                    isinstance(subfolder, str) and len(subfolder) <= 255
                    and bool(re.fullmatch(r"[A-Za-z0-9._/-]{0,255}", subfolder))
                    and not subfolder.startswith("/") and not subfolder.endswith("/")
                    and all(part not in ("", ".", "..") for part in subfolder.split("/"))
                    if subfolder else subfolder == ""
                )
                if safe_filename and safe_subfolder and image_type == "output":
                    images.append({"filename": filename, "subfolder": subfolder,
                                   "type": image_type})
    return {"ok": True, "job_id": job_id,
            "status": "completed" if completed else "running", "images": images[:8]}



def get_image(filename, subfolder="", image_type="output"):
    """Fetch one validated ComfyUI output image through the fixed local endpoint."""
    safe_filename = (
        isinstance(filename, str) and filename not in ("", ".", "..")
        and bool(re.fullmatch(r"[A-Za-z0-9._ -]{1,255}", filename))
    )
    safe_subfolder = (
        isinstance(subfolder, str) and len(subfolder) <= 255
        and bool(re.fullmatch(r"[A-Za-z0-9._/-]{0,255}", subfolder))
        and not subfolder.startswith("/") and not subfolder.endswith("/")
        and all(part not in ("", ".", "..") for part in subfolder.split("/"))
        if subfolder else subfolder == ""
    )
    if not safe_filename or not safe_subfolder or image_type != "output":
        raise ValueError("Invalid generated image reference")
    query = urlencode({"filename": filename, "subfolder": subfolder, "type": "output"})
    request = urllib.request.Request(
        BASE_URL + "/view?" + query,
        headers={"Accept": "image/png, image/jpeg, image/webp"},
    )
    try:
        with _open(request, timeout=5.0) as response:
            mime = response.headers.get_content_type()
            if mime not in ("image/png", "image/jpeg", "image/webp"):
                raise ValueError("Local engine returned an unsupported image type")
            raw = response.read(12 * 1024 * 1024 + 1)
        if len(raw) > 12 * 1024 * 1024:
            raise ValueError("Generated image exceeds the 12 MiB limit")
        if not raw:
            raise ValueError("Local engine returned an empty image")
        signatures = {
            "image/png": raw.startswith(b"\\x89PNG\\r\\n\\x1a\\n"),
            "image/jpeg": raw.startswith(b"\\xff\\xd8\\xff"),
            "image/webp": len(raw) >= 12 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP",
        }
        if not signatures[mime]:
            raise ValueError("Image content does not match its media type")
        return raw, mime
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise RuntimeError("Generated image is not available from local ComfyUI") from exc
