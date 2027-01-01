# Dream Forge dual-engine studio

**Status:** Local ComfyUI generation API and browser job/result flow are implemented on an isolated draft feature branch. Live hardware generation and end-to-end browser validation still require a device with ComfyUI and an installed checkpoint.

## Product direction

Dream Forge provides one creative workspace with two explicit execution modes:

- **Offline Studio:** local inference through the fixed loopback ComfyUI adapter.
- **Online Studio:** optional provider adapters routed through the AURÉLIA backend. This mode remains disconnected. Provider credentials must remain server-side and must never be embedded in browser JavaScript, local storage, or exported request manifests.

Both modes are intended to feed one asset library and a shared provenance record.

## Current browser surface

`site/dream-forge.html` provides offline/online mode selection, prompt and aspect-ratio controls, bounded steps/CFG/seed settings, a request preview, local-engine checks, an explicit Generate action, job polling, and image display. Online Studio is visibly marked as not connected. The browser sends a generation request only after the user presses Generate.

## Local API

| Method and route | Purpose |
|---|---|
| `GET /api/dream-forge/status` | Probe the fixed loopback ComfyUI health endpoint |
| `GET /api/dream-forge/capabilities` | Discover installed checkpoint models |
| `POST /api/dream-forge/generate` | Submit a bounded fixed-template workflow |
| `GET /api/dream-forge/jobs/{job_id}` | Read job state and validated image metadata |
| `GET /api/dream-forge/image?filename=...&subfolder=...&type=output` | Retrieve a validated output image through the local bridge |

The adapter talks only to `http://127.0.0.1:8188`, disables redirects, bounds JSON responses and image bytes, and never accepts caller-supplied URLs, workflow graphs, model paths, or output paths. It discovers installed checkpoints from ComfyUI metadata. An optional server-side `AURELIA_COMFYUI_CHECKPOINT` selects a particular installed checkpoint.

The generation request accepts only:
- `prompt`: 1 to 4000 characters.
- `aspect_ratio`: one of `1:1`, `16:9`, `9:16`, `4:3`, or `3:2`.
- `steps`: integer 1 to 30.
- `cfg`: numeric value 1 to 12.
- `seed`: integer 0 to 4294967295.

The adapter builds its own fixed seven-node ComfyUI workflow and uses batch size one. Job responses expose validated filenames and subfolders only. Image retrieval validates filename/subfolder syntax, MIME type, file signature, and a 12 MiB maximum before returning bytes.

## Delivery plan

1. UI prototype: implemented.
2. Read-only local health probe and installed-checkpoint discovery: implemented.
3. Fixed-template ComfyUI generation and job-status API: implemented.
4. Browser generation, bounded job polling, image retrieval, and canvas display: implemented; requires live device validation against an installed ComfyUI model.
5. Cancellation, richer failure/progress reporting, image dimension verification, and durable asset provenance: pending.
6. Online provider adapter: pending; explicit opt-in and backend-held secrets required.
7. Unified asset library: pending; save image bytes plus prompt, model/provider, model version, settings, timestamp, and consent/provenance metadata.

## Safety and privacy

- Offline is the default. Online use is not currently connected.
- Generation starts only after an explicit user action.
- The local bridge binds to loopback and restricts browser origins.
- No arbitrary workflow JSON, remote URL, model path, or filesystem path is accepted from the browser.
- Redirects are disabled for ComfyUI requests.
- Request bodies, JSON responses, and image bytes are bounded.
- Image MIME type and file signature are checked; output filenames and subfolders are validated.
- No background generation or silent uploads.
- Never expose API keys in client code, logs, or asset metadata.
- Respect reduced-motion preferences in the interface.
