# Dream Forge dual-engine studio

**Status:** UI prototype on an isolated feature branch. No generation adapter is connected yet.

## Product direction

Dream Forge provides one creative workspace with two explicit execution modes:

- **Offline Studio:** local inference through a locally installed image model and a loopback-only adapter. The first adapter candidates are ComfyUI and AUTOMATIC1111.
- **Online Studio:** optional provider adapters routed through the AURÉLIA backend. Provider credentials must remain server-side and must never be embedded in browser JavaScript, local storage, or exported request manifests.

Both modes feed one asset library and a shared provenance record.

## Prototype surface

The site/dream-forge.html page currently provides offline/online mode selection, local provider selection, prompt/style/aspect-ratio controls, a prepared versioned request preview, and honest status text. It does not generate images yet.

## Request contract

The first request envelope is dream-forge.request.v1:

| Field | Meaning |
|---|---|
| mode | offline or online |
| provider | Adapter identifier |
| prompt | User-authored prompt |
| style | Requested visual direction |
| aspect_ratio | Requested output ratio |
| local_endpoint | Local endpoint for offline mode only |
| execution | Must remain not_started until an adapter accepts the request |

The local bridge now exposes `GET /api/dream-forge/status`. It probes only the fixed loopback ComfyUI status URL (`http://127.0.0.1:8188/system_stats`) with a short timeout and bounded response size. The browser UI can use this read-only check to confirm whether the local bridge and ComfyUI are reachable. This health probe does not submit prompts or enable generation.\n\nThe backend must validate every field and enforce provider allowlists. Do not accept arbitrary remote URLs from the browser. Local mode must bind to loopback and reject non-loopback destinations. Online mode must use a server-side provider adapter with explicit user consent and secrets held outside the frontend.

## Delivery plan

1. UI prototype.
2. Read-only ComfyUI health probe and browser status control (implemented; does not generate images).
3. Offline adapter: implement one provider first (ComfyUI recommended), with health check, workflow allowlist, bounded generation settings, timeout, cancellation, and output validation.
4. Online adapter: implement provider abstraction behind the AURÉLIA backend; secrets supplied through environment/secret management, never browser fields.
5. Unified asset library: save image bytes plus prompt, model/provider, model version, settings, timestamp, and consent/provenance metadata.
6. Tests: request schema, provider allowlist, loopback enforcement, credential redaction, output size/type limits, failure paths, and offline behavior.

## Safety and privacy

- Offline is the default.
- Online use is opt-in per generation.
- No background generation or silent uploads.
- Never expose API keys in client code, logs, or asset metadata.
- Validate image MIME type and dimensions; enforce output size and request timeouts.
- Keep generation disabled until an adapter reports healthy.
- Respect reduced-motion preferences in the interface.
