"""Encrypted, local, append-only LUNA continuity ledger.

The complete event ledger is encrypted with AES-256-GCM. A per-ledger key is
derived from a user passphrase with scrypt. Keep the passphrase out of source
code and environment variables; prompt with getpass in interactive tools.
"""
import base64
import hashlib
import json
import os
import shutil
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

GENESIS = "GENESIS"
FORMAT = "LUNA-ETERNITY-ENC"
FORMAT_VERSION = 1
KDF_N = 2 ** 15
KDF_R = 8
KDF_P = 1
AAD = b"LUNA-ETERNITY-ENC:v1"


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _hash(value):
    return hashlib.sha256(_canonical(value)).hexdigest()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _derive_key(passphrase, salt):
    if not isinstance(passphrase, str) or len(passphrase) < 12:
        raise ValueError("Memory passphrase must be at least 12 characters.")
    return Scrypt(salt=salt, length=32, n=KDF_N, r=KDF_R, p=KDF_P).derive(passphrase.encode("utf-8"))


class ContinuityLedger:
    """Encrypted ledger. The passphrase remains in memory for this object/session."""

    def __init__(self, path, passphrase, backups_to_keep=3):
        self.path = Path(path).expanduser()
        self.backup_dir = self.path.parent / "backups"
        self.backups_to_keep = max(1, int(backups_to_keep))
        self._passphrase = passphrase
        if not isinstance(passphrase, str) or len(passphrase) < 12:
            raise ValueError("Memory passphrase must be at least 12 characters.")

    def _encrypt(self, data):
        salt, nonce = os.urandom(16), os.urandom(12)
        key = _derive_key(self._passphrase, salt)
        ciphertext = AESGCM(key).encrypt(nonce, _canonical(data), AAD)
        return {
            "format": FORMAT,
            "version": FORMAT_VERSION,
            "kdf": {"name": "scrypt", "n": KDF_N, "r": KDF_R, "p": KDF_P},
            "cipher": "AES-256-GCM",
            "salt": base64.b64encode(salt).decode("ascii"),
            "nonce": base64.b64encode(nonce).decode("ascii"),
            "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
        }

    def _decrypt(self, envelope):
        if envelope.get("format") != FORMAT or envelope.get("version") != FORMAT_VERSION:
            if "events" in envelope:
                raise ValueError("Legacy plaintext ledger detected. It was not changed; migrate it explicitly before use.")
            raise ValueError("Unsupported or invalid encrypted continuity ledger.")
        kdf = envelope.get("kdf", {})
        if kdf != {"name": "scrypt", "n": KDF_N, "r": KDF_R, "p": KDF_P} or envelope.get("cipher") != "AES-256-GCM":
            raise ValueError("Unsupported encryption parameters.")
        try:
            salt = base64.b64decode(envelope["salt"], validate=True)
            nonce = base64.b64decode(envelope["nonce"], validate=True)
            ciphertext = base64.b64decode(envelope["ciphertext"], validate=True)
            if len(salt) != 16 or len(nonce) != 12:
                raise ValueError("Invalid encryption salt or nonce.")
            key = _derive_key(self._passphrase, salt)
            cleartext = AESGCM(key).decrypt(nonce, ciphertext, AAD)
            data = json.loads(cleartext.decode("utf-8"))
        except InvalidTag as exc:
            raise ValueError("Cannot unlock memory: wrong passphrase or encrypted data was modified.") from exc
        except (KeyError, TypeError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Invalid encrypted continuity ledger.") from exc
        if data.get("format_version") != 1 or not isinstance(data.get("events"), list):
            raise ValueError("Unsupported or invalid continuity ledger contents.")
        return data

    def _load(self):
        if not self.path.exists():
            return {"format_version": 1, "events": []}
        with self.path.open("r", encoding="utf-8") as handle:
            envelope = json.load(handle)
        return self._decrypt(envelope)

    @staticmethod
    def verify(data):
        previous = GENESIS
        for index, event in enumerate(data.get("events", []), 1):
            supplied = event.get("event_hash")
            body = {key: value for key, value in event.items() if key != "event_hash"}
            if event.get("previous_hash") != previous:
                return {"valid": False, "events_checked": index - 1, "error": "Broken hash link at event %d" % index}
            if _hash(body) != supplied:
                return {"valid": False, "events_checked": index - 1, "error": "Content hash mismatch at event %d" % index}
            previous = supplied
        return {"valid": True, "events_checked": len(data.get("events", [])), "head_hash": previous}

    def _save(self, data):
        verification = self.verify(data)
        if not verification["valid"]:
            raise ValueError("Refusing to save invalid ledger: " + verification["error"])
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        try:
            os.chmod(self.path.parent, 0o700)
        except OSError:
            pass
        fd, temporary = tempfile.mkstemp(prefix=self.path.name + ".", dir=str(self.path.parent))
        try:
            os.fchmod(fd, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(self._encrypt(data), handle, ensure_ascii=True, indent=2)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.path)
            os.chmod(self.path, 0o600)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    def _append(self, data, memory_id, action, payload):
        previous = data["events"][-1]["event_hash"] if data["events"] else GENESIS
        event = {"event_id": str(uuid.uuid4()), "memory_id": memory_id,
                 "action": action, "timestamp": _now(), "payload": payload,
                 "previous_hash": previous}
        event["event_hash"] = _hash(event)
        data["events"].append(event)
        self._save(data)
        return event

    def add(self, title, text, tags=None, visibility="private"):
        if not isinstance(title, str) or not title.strip() or not isinstance(text, str) or not text.strip():
            raise ValueError("title and text must be non-empty strings")
        if visibility not in {"private", "public"}:
            raise ValueError("visibility must be private or public")
        data, memory_id = self._load(), str(uuid.uuid4())
        self._append(data, memory_id, "create", {"title": title.strip(), "text": text.strip(),
                      "tags": list(tags or []), "visibility": visibility})
        return memory_id

    def list(self, include_deleted=False):
        data, records = self._load(), {}
        verified = self.verify(data)
        if not verified["valid"]:
            raise ValueError("Continuity integrity check failed: " + verified["error"])
        for event in data["events"]:
            mid, action = event["memory_id"], event["action"]
            if action == "create":
                records[mid] = {"id": mid, "created": event["timestamp"], "updated": event["timestamp"],
                                "deleted": False, **event["payload"]}
            elif action == "update" and mid in records:
                records[mid].update(event["payload"])
                records[mid]["updated"] = event["timestamp"]
            elif action == "delete" and mid in records:
                records[mid]["deleted"] = True
                records[mid]["updated"] = event["timestamp"]
        return [item for item in records.values() if include_deleted or not item["deleted"]]

    def edit(self, memory_id, **changes):
        allowed = {"title", "text", "tags", "visibility"}
        if not changes or set(changes) - allowed:
            raise ValueError("Provide supported fields: title, text, tags, visibility")
        existing = next((item for item in self.list() if item["id"] == memory_id), None)
        if existing is None:
            raise ValueError("Active memory not found")
        if "visibility" in changes and changes["visibility"] not in {"private", "public"}:
            raise ValueError("visibility must be private or public")
        self._append(self._load(), memory_id, "update", changes)
        return memory_id

    def delete(self, memory_id):
        existing = next((item for item in self.list() if item["id"] == memory_id), None)
        if existing is None:
            raise ValueError("Active memory not found")
        self._append(self._load(), memory_id, "delete", {"reason": "user-requested"})
        return memory_id

    def backup(self):
        if not self.path.exists():
            raise FileNotFoundError("No continuity ledger exists yet")
        self.backup_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        try:
            os.chmod(self.backup_dir, 0o700)
        except OSError:
            pass
        target = self.backup_dir / ("continuity-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".enc.json")
        shutil.copy2(self.path, target)
        os.chmod(target, 0o600)
        backups = sorted(self.backup_dir.glob("continuity-*.enc.json"), reverse=True)
        for old in backups[self.backups_to_keep:]:
            old.unlink()
        return target

    def verify_file(self):
        return self.verify(self._load())
