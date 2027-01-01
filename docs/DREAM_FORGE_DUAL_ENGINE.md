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

The local bridge exposes `GET /api/dream-forge/status` and `GET /api/dream-forge/capabilities`. The status route probes only the fixed loopback ComfyUI endpoint. Capabilities discovers installed checkpoints from ComfyUI's object metadata. The first generation adapter is now implemented through `POST /api/dream-forge/generate` and `GET /api/dream-forge/jobs/{job_id}`.

The backend must validate every field and enforce provider allowlists. Do not accept arbitrary remote URLs from the browser. Local mode must bind to loopback and reject non-loopback destinations. Online mode must use a server-side provider adapter with explicit user consent and secrets held outside the frontend.

## Delivery plan

1. UI prototype.
2. Read-only ComfyUI health probe and browser status control (implemented; does not generate images).
3. Offline adapter: initial fixed-template ComfyUI submission and job-status routes implemented. The adapter discovers installed checkpoints, optionally selects one using the server-side `AURELIA_COMFYUI_CHECKPOINT` setting, and constructs a fixed seven-node workflow. It accepts only a prompt, one of five fixed aspect ratios, bounded steps/CFG, and a 32-bit seed. It does not accept caller workflow JSON, model names, file paths, or engine URLs. Remaining adapter work: cancellation, image-byte proxy/validation, and a polished browser job/result flow.
4. Online adapter: implement provider abstraction behind the AURÉLIA backend; secrets supplied through environment/secret management, never browser fields.
5. Unified asset library: save image bytes plus prompt, model/provider, model version, settings, timestamp, and consent/provenance metadata.
6. Tests: request schema, provider allowlist, loopback enforcement, credential redaction, output size/type limits, failure paths, and offline behavior.

## Safety and privacy

- Offline is the default.
- Online use is opt-in per generation.
- No background generation or silent uploads.
- Never expose API keys in client code, logs, or asset metadata.
- Validate image MIME type and dimensions before serving generated output; enforce output size and request timeouts. Image-byte proxying remains pending.
- Keep generation disabled until an adapter reports healthy.
- Respect reduced-motion preferences in the interface.
