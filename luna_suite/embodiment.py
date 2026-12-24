"""AURÉLIA embodiment adapter boundary; default implementation is simulation-only.

No physical sensor or actuator is touched by this module.
"""
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class BridgeStatus:
    mode: str = "SIMULATION_ONLY"
    hardware_connected: bool = False
    actuation_enabled: bool = False
    permissions_required: tuple[str, ...] = ()


class EmbodimentBridge:
    def __init__(self):
        self.status = BridgeStatus()

    def sensor_sample(self):
        return {"adapter": "simulated", "sample": None,
                "note": "No physical sensor connected",
                "timestamp_utc": datetime.now(timezone.utc).isoformat()}

    def display_text(self, message):
        if not isinstance(message, str) or not message.strip():
            raise ValueError("Display message must be non-empty text")
        return {"displayed": False, "mode": self.status.mode,
                "message": message, "note": "Returned as a simulation event only"}

    def health(self):
        return {"mode": self.status.mode, "hardware_connected": False,
                "actuation_enabled": False, "sensor_adapter": "simulated"}
