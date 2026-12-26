"""Mission Control aggregates module health and runs safe smoke checks."""
import json
import tempfile
from pathlib import Path

from .assembly import LunaVM
from .continuity import ContinuityLedger
from .embodiment import EmbodimentBridge
from .symbols import decode, encode, reference_vector


def status():
    bridge = EmbodimentBridge()
    return {
        "suite": "LUNA Systems Suite",
        "version": "0.2.0",
        "modules": {
            "013_symbol_lab": "ready",
            "luna_assembly": "ready",
            "project_eternity_memory": "encrypted-at-rest",
            "embodiment_bridge": bridge.health()["mode"].lower(),
        },
        "hardware": bridge.health(),
        "privacy": {
            "memory": "local AES-256-GCM encrypted file; passphrase never stored",
            "key_derivation": "scrypt with per-file random salt",
            "network": "not used by suite modules",
            "device_access": "disabled by default",
        },
    }


def self_check():
    checks = {}
    encoded = encode("000110")
    checks["symbol_round_trip"] = decode(encoded.encoded) == "000110"
    result = LunaVM().run("SET A 7\nSET B -2\nADD A B\nPRINT A\nK2 A\nPRINT A\nHALT")
    checks["assembly_vm"] = result.output == ["5.0", "-5.0"] and result.halted
    checks["reference_vector_preserved"] = reference_vector()["symbols"] == "0301030330"
    bridge = EmbodimentBridge()
    checks["bridge_safe_default"] = not bridge.health()["hardware_connected"] and not bridge.health()["actuation_enabled"]
    with tempfile.TemporaryDirectory(prefix="aurelia-luna-") as folder:
        ledger = ContinuityLedger(Path(folder) / "continuity.enc.json", "self-check-only-passphrase")
        memory_id = ledger.add("self-check", "temporary test record", tags=["test"])
        checks["encrypted_memory_round_trip"] = ledger.list()[0]["id"] == memory_id and ledger.verify_file()["valid"]
    return {"passed": all(checks.values()), "checks": checks}


def main():
    print(json.dumps({"status": status(), "self_check": self_check()}, indent=2))


if __name__ == "__main__":
    main()
