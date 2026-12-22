# API-key-free offline AI

AURÉLIA's default mode is local. It never needs an API key and does not
contact a hosted service.

## Runtime layers

1. **Local model adapter** sends Chat Completions-compatible requests to a
   server bound to this same device (loopback only).
2. **Rules-only fallback** keeps the console usable when no local model is
   installed or running. This fallback is deliberately described as a basic
   deterministic assistant, not as a large language model.
3. **Optional hosted mode** remains available only if deliberately selected
   with `AURELIA_AI_MODE=hosted` and credentials supplied. It is not the
   default and is not needed for offline operation.

## Configure a local model server

Install a local inference runtime compatible with the OpenAI Chat Completions
API (for example, a llama.cpp server build that supports that endpoint), obtain
a model file suitable for the device, and start the server listening only on
127.0.0.1. Model choice must account for available RAM, storage, heat, and
battery; do not assume every desktop model fits a phone.

Example environment:

```sh
export AURELIA_AI_MODE=local
export AURELIA_LOCAL_MODEL_URL=http://127.0.0.1:8080/v1
export AURELIA_LOCAL_MODEL_NAME=local-model
python -m ai_core.runtime
```

The local adapter sends no Authorization header and rejects non-loopback
URLs. It tries the local server first; if unavailable, AURÉLIA falls back to
the rules-only provider. The exact server command and model format depend on
the inference runtime and Android build. The Fold5 still needs on-device
compatibility validation.

## Privacy and limits

- No API key, cloud account, or network connection is needed in local mode.
- The model server must be running locally for full language-model inference.
- Rules-only fallback is not equivalent to an LLM.
- Conversation context is bounded in memory; persistent memory remains
  opt-in through the separate local memory journal.
- Camera, microphone, and file capture remain explicit user actions. Captured
  media is not automatically transcribed, interpreted, used for training, or
  uploaded.
- Do not bind the local inference server to a public network interface.
