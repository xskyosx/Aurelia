import pytest

from nexus.device_api import (
    AdapterRegistry,
    Capability,
    DeviceDescriptor,
    Mode,
    SimulationAdapter,
)


def descriptor(device_id="demo-stage"):
    return DeviceDescriptor(
        device_id=device_id,
        adapter_id="nexus.simulation.stage",
        make="NEXUS",
        model="VirtualStage",
        firmware="sim-0.1",
        protocol="in-process",
        capabilities=(Capability.INVENTORY, Capability.TELEMETRY),
        units={"position": "mm"},
        safety_class="simulation",
    )


def test_simulation_adapter_never_claims_physical_io():
    adapter = SimulationAdapter(descriptor())
    assert adapter.self_test()["physical_io"] is False
    result = adapter.simulate({"action": "move", "target_mm": 2.0})
    assert result["accepted"] is True
    assert result["physical_io"] is False
    assert result["provenance"] == "synthetic"


def test_registry_lists_simulated_devices():
    registry = AdapterRegistry()
    adapter = SimulationAdapter(descriptor())
    registry.register(adapter)
    assert registry.get("demo-stage") is adapter
    assert registry.inventory()[0].model == "VirtualStage"


def test_registry_rejects_physical_mode():
    class UnsafeAdapter(SimulationAdapter):
        mode = Mode.PHYSICAL

    with pytest.raises(PermissionError):
        AdapterRegistry().register(UnsafeAdapter(descriptor("real-device")))


def test_registry_rejects_duplicate_ids():
    registry = AdapterRegistry()
    registry.register(SimulationAdapter(descriptor()))
    with pytest.raises(ValueError, match="duplicate"):
        registry.register(SimulationAdapter(descriptor()))
