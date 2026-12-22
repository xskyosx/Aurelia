# AURÉLIA local conversation memory

AURÉLIA can optionally keep a local JSON Lines (JSONL) journal of conversation
turns. Memory is **off by default**. It is enabled only when the user explicitly
sets `AURELIA_MEMORY_PATH` or passes `memory_path` to `AureliaCore`.

## Enable on Termux

Choose a private location in your Termux home directory:

```sh
mkdir -p ~/aurelia_vault
export AURELIA_MEMORY_PATH="$HOME/aurelia_vault/conversation.jsonl"
python -m ai_core.runtime
```

AURÉLIA will append each user prompt and assistant response as separate JSONL
records. On restart, it loads the most recent conversational records into its
bounded context. The journal is ordinary editable text; it is not encrypted,
and anyone with access to the file can read it. Keep it in Termux's private
home directory and do not put sensitive secrets into it.

## Inspect or back up

```sh
cat "$AURELIA_MEMORY_PATH"
cp "$AURELIA_MEMORY_PATH" "$AURELIA_MEMORY_PATH.backup"
```

To turn persistence off for a session:

```sh
unset AURELIA_MEMORY_PATH
```

To remove the journal, first stop AURÉLIA, then delete the file yourself:

```sh
rm "$HOME/aurelia_vault/conversation.jsonl"
```

This is a local conversation journal, not autonomous model training. It does
not change Qwen's weights, upload data, or sync to a cloud service. It stores
the turns that the runtime sends and receives; it does not decide which facts
are important. Treat it as a private transcript, review it, and edit it
directly when needed.
