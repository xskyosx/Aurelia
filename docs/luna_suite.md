# LUNA Systems Suite

LUNA is an offline-first suite integrated into AURÉLIA.

## Modules

- **013 Symbol Lab** (`luna_suite.symbols`): reversible starter pair table:
  `00 -> 0`, `01 -> 1`, `10 -> 3`; `11` is reserved. The historical
  vector `01101011011110 -> 0301030330` is reference-only, not claimed as
  output from the starter table.
- **LUNA Assembly** (`luna_suite.assembly`): deterministic A-H register VM
  with bounded execution and no filesystem, network, import, or device instructions.
- **Project Eternity Memory** (`luna_suite.continuity`): local append-only
  hash-chained event ledger, now encrypted at rest.
- **Embodiment Bridge** (`luna_suite.embodiment`): simulation only; no hardware
  connection or actuation.
- **Host System Monitor** (`luna_suite.system_monitor`): read-only host
  metrics; unavailable readings are reported honestly.

## Project Eternity encryption

The complete event ledger (including titles, text, tags, and timestamps) is
encrypted with **AES-256-GCM**. A fresh random 16-byte salt and 12-byte nonce
are generated for every write. A 256-bit key is derived from a passphrase using
scrypt (N=32768, r=8, p=1). The authenticated-encryption tag detects wrong
passphrases and modified ciphertext. The JSON envelope exposes only format and
cryptographic parameters plus salt, nonce, and ciphertext.

The passphrase is never written to disk by the library. Keep it in a password
manager; loss of the passphrase means the encrypted memories cannot be recovered.
There is no password reset or recovery backdoor. Backups are encrypted copies.
Files are created with owner-only permissions where supported. Encryption does
not protect data while the account is unlocked, from malware running as that
account, or from an already-compromised device. Do not use a passphrase from
another account or reuse a login password.

The ledger API requires an explicit passphrase:

```python
from getpass import getpass
from pathlib import Path
from luna_suite.continuity import ContinuityLedger

phrase = getpass("Unlock Project Eternity: ")
memory = ContinuityLedger(
    Path.home() / ".local/share/aurelia/eternity.enc.json",
    phrase,
)
print(memory.verify_file())
```

The Python object holds the passphrase only for its lifetime. Close the
application/session to release it; command-line unlock prompts are per run.
Legacy plaintext ledgers are rejected rather than silently rewritten. Export
and migration must be an explicit future operation; keep any old plaintext
file private until securely migrated.

## Mission Control and tests

Run `python -m luna_suite.mission_control` for health and self-check output.
Run `python -m unittest discover -s tests -v` for the test suite.
On Debian, install the runtime crypto binding with `sudo apt install
python3-cryptography`.

The suite does not require network access. Hardware access and actuation remain
disabled.
