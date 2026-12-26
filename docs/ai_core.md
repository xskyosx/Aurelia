# AURÉLIA AI Core (initial integration)

## Included

- Provider-neutral conversation coordinator: ai_core.runtime.AureliaCore.
- Offline deterministic rule-based provider; no network or credentials needed.
- Optional hosted Chat Completions adapter configured through environment variables.
- Opt-in local JSONL journal; it does not automatically record or upload chats.
- Bounded in-memory conversation window and instructions to distinguish simulation from evidence.

## Run offline

From the repository root:

    python -m ai_core.runtime

This is a small rule-based assistant, not a large language model.

## Enable a hosted model

Set these in your shell; never commit secrets:

    export AURELIA_AI_MODE=hosted
    export AURELIA_AI_API_KEY='your-provider-key'
    export AURELIA_AI_MODEL='your-enabled-model-id'
    export AURELIA_AI_BASE_URL='https://api.openai.com/v1'
    python -m ai_core.runtime

The adapter expects an OpenAI-compatible /chat/completions endpoint. The provider and model must be enabled for the account and endpoint. This does not embed this ChatGPT session or copy GPT model weights into the repository. Usage may incur charges and is subject to provider limits.

## Boundaries

- Credentials remain in environment variables, never source code or Git.
- No arbitrary shell, Python, browser, or repository actions are exposed to model output.
- Memory persistence is opt-in and local; review and back up its file yourself.
- Add tools only through explicit, reviewed, allowlisted functions with narrow schemas.
- Network, model context, hardware, permissions, and provider policies bound capability. There is no unlimited mode.
- Ask before destructive, costly, privacy-sensitive, or externally visible actions.

## Next stages

1. Add an allowlisted read-only project-status and experiment tool registry.
2. Add user-controlled memory review, export, and deletion.
3. Add a local-model adapter after selecting hardware-compatible runtime requirements.
4. Add UI and voice clients after validating the command-line core.

This is an initial software integration, not a physical spacecraft controller, autonomous-agent guarantee, consciousness claim, or proof of K2 physical hypotheses.


## LUNA desktop application

The live image includes a Tk desktop client launched from the XFCE application menu
or desktop shortcut as **LUNA Assistant**. It offers three explicit modes:

- Offline rules: deterministic responses; no model and no network.
- Local model: an OpenAI-compatible inference server bound to loopback.
- Hosted API: an OpenAI-compatible provider configured in the Settings window.

The API key is held only in the running GUI process, is not written to a settings
file, and is cleared from the app's references when the window closes. Hosted
requests send the conversation text to the configured provider. A bounded
in-memory conversation context is used; the desktop client does not persist chats.
The UI does not expose shell, filesystem, browser, or arbitrary tool execution.
