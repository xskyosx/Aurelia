# Offline operation and phone-device inputs

## Compute architecture

The physical Android CPU runs Python and, when configured, a local quantized language model. The UG-013 virtual CPU is an educational simulated instruction engine; it is not the phone's physical processor and cannot directly operate sensors.

## Offline and reconnect behavior

- Default mode is offline rule-based fallback.
- Hosted mode attempts the configured Chat Completions endpoint; if it fails, it falls back locally.
- For full offline language generation, install a compatible local inference server and model on the phone or another local device. Configure AURELIA_AI_BASE_URL to its local endpoint, AURELIA_AI_MODEL to the installed model, and AURELIA_AI_MODE=hosted. Model weights are not included. Select a model that fits RAM, storage, heat, and battery limits.
- The built-in fallback is rules-based, not equivalent to a large language model. Captured media is not automatically used to train a model.

## Termux:API

Install the Termux:API Android app from the same trusted source as Termux, install the termux-api package inside Termux, and grant Android permissions when prompted. From the repository root, call TermuxDevice.capture_photo() for one still image or TermuxDevice.record_audio(5) for one bounded five-second clip. These are explicit calls, never background capture.

Use import_selected_file(path) only after choosing the exact file path. The app does not crawl shared storage. Imports are extension-allowlisted and size-limited. The vault defaults to ~/aurelia_vault; set AURELIA_VAULT to change it. Audio playback uses play_audio(path) through Termux:API.

Image understanding, speech transcription, and learning from media require separately installed local vision/speech models and a reviewed pipeline. This release captures and stores media but does not yet interpret it or train from it. Do not capture private conversations or other people without appropriate consent.

## Privacy

No background camera or microphone access, no continuous recording, no silent storage crawl, no automatic upload, and no automatic training on personal media. Keep sensitive files local, inspect the vault, and delete anything you do not want retained.

## Validation status

The Termux adapters and unit tests are committed but still require validation on the target Android device with Termux:API installed and permissions granted. The virtual CPU remains a simulator.
