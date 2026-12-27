"""AURÉLIA NEXUS device adapter contracts.

This reference implementation is intentionally simulation-only. It does not
open serial ports, sockets, USB devices, PLCs, instruments, or actuators.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Protocol


class Mode(str, Enum):
    READ_ONLY = "read_only"
    SIMULATION = "simulation"
    PHYSICAL = "physical"


class Capability(str, Enum):
    INVENTORY = "inventory"
    TELEMETRY = "telemetry"
    CONFIGURE = "configure"
    MOTION = "motion"
    PROCESS = "process"
    HAZARDOUS_ENERGY = "hazardous_energy"
    MEDICAL = "medical"


@dataclass(frozen=True)
class DeviceDescriptor:
    device_id: str
    adapter_id: str
    make: str
    model: str
    firmware: str
    protocol: str
    capabilities: tuple[Capability, ...] = ()
    units: dict[str, str] = field(default_factory=dict)
    safety_class: str = "unclassified"


@dataclass(frozen=True)
class DeviceStatus:
    state: str
    observed_at: str
    values: dict[str, Any] = field(default_factory=dict)
    provenance: str = "synthetic"


class Adapter(Protocol):
    descriptor: DeviceDescriptor
    mode: Mode

    def identify(self) -> DeviceDescriptor: ...
    def self_test(self) -> dict[str, Any]: ...
    def get_status(self) -> DeviceStatus: ...
    def simulate(self, request: dict[str, Any]) -> dict[str, Any]: ...


class SimulationAdapter:
    """Deterministic placeholder device; never communicates with hardware."""

    mode = Mode.SIMULATION

    def __init__(self, descriptor: DeviceDescriptor) -> None:
        self.descriptor = descriptor

    def identify(self) -> DeviceDescriptor:
        return self.descriptor

    def self_test(self) -> dict[str, Any]:
        return {"ok": True, "mode": self.mode.value, "physical_io": False}

    def get_status(self) -> DeviceStatus:
        return DeviceStatus(
            state="simulated_ready",
            observed_at=datetime.now(timezone.utc).isoformat(),
            values={"connected": False, "physical_io": False},
            provenance="synthetic",
        )

    def simulate(self, request: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(request, dict):
            raise TypeError("request must be a dictionary")
        return {
            "accepted": True,
            "mode": self.mode.value,
            "physical_io": False,
            "request": request,
            "provenance": "synthetic",
        }


class AdapterRegistry:
    """Registry that rejects physical adapters in the v0.1 runtime."""

    def __init__(self) -> None:
        self._adapters: dict[str, Adapter] = {}

    def register(self, adapter: Adapter) -> None:
        descriptor = adapter.identify()
        if not descriptor.device_id or not descriptor.adapter_id:
            raise ValueError("device_id and adapter_id are required")
        if adapter.mode is Mode.PHYSICAL:
            raise PermissionError(
                "Physical adapters are disabled in NEXUS v0.1; "
                "use a simulation or read-only reviewed adapter."
            )
        if descriptor.device_id in self._adapters:
            raise ValueError(f"duplicate device_id: {descriptor.device_id}")
        self._adapters[descriptor.device_id] = adapter

    def get(self, device_id: str) -> Adapter:
        try:
            return self._adapters[device_id]
        except KeyError as exc:
            raise KeyError(f"unknown device: {device_id}") from exc

    def inventory(self) -> list[DeviceDescriptor]:
        return [adapter.identify() for adapter in self._adapters.values()]
