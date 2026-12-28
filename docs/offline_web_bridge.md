# AURÉLIA local web bridge

The browser Command Center can talk to the existing Python assistant without
putting the assistant on a public server.

## Start the bridge

From the repository root, run:

```sh
python3 -m ai_core.web_api
```

The bridge listens on `http://127.0.0.1:8765` and binds only to loopback.
It uses the same `build_core()` provider selection as the desktop and terminal
assistant. By default, the local model endpoint is tried first and the
rules-only provider is the fallback. No hosted API key is required.

Open the deployed Command Center, enter `http://127.0.0.1:8765` in the
Local Python Bridge field, and select **Connect**. Browser security may ask
permission to access a local network service; allow it only for the AURÉLIA
site you opened.

## Browser origin allowlist

The bridge checks the browser Origin header. Defaults include the current
Netlify deploy preview, the configured AURÉLIA custom domain, and localhost
development origins. To replace the defaults, set a comma-separated allowlist:

```sh
AURELIA_WEB_ALLOWED_ORIGINS="https://your-preview.example,https://your-site.example" python3 -m ai_core.web_api
```

Use exact origins (scheme + host + optional port), with no path. The bridge
rejects non-loopback bind addresses, unapproved browser origins, oversized
requests, and unknown routes. It exposes only `GET /api/status` and
`POST /api/chat`. It does not expose filesystem, shell, device, or project
management operations.

## Optional local model

The bridge inherits the runtime settings described in [offline AI](offline_ai.md).
For example, if a compatible inference server is listening on this device,
set `AURELIA_LOCAL_MODEL_URL` and `AURELIA_LOCAL_MODEL_NAME` before starting
the bridge. Conversation memory remains off unless `AURELIA_MEMORY_PATH` is
explicitly configured.
