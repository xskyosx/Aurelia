import unittest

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


class DeviceApiTests(unittest.TestCase):
    def test_simulation_adapter_never_claims_physical_io(self):
        adapter = SimulationAdapter(descriptor())
        self.assertIs(adapter.self_test()["physical_io"], False)
        result = adapter.simulate({"action": "move", "target_mm": 2.0})
        self.assertIs(result["accepted"], True)
        self.assertIs(result["physical_io"], False)
        self.assertEqual(result["provenance"], "synthetic")

    def test_registry_lists_simulated_devices(self):
        registry = AdapterRegistry()
        adapter = SimulationAdapter(descriptor())
        registry.register(adapter)
        self.assertIs(registry.get("demo-stage"), adapter)
        self.assertEqual(registry.inventory()[0].model, "VirtualStage")

    def test_registry_rejects_physical_mode(self):
        class UnsafeAdapter(SimulationAdapter):
            mode = Mode.PHYSICAL

        with self.assertRaises(PermissionError):
            AdapterRegistry().register(UnsafeAdapter(descriptor("real-device")))

    def test_registry_rejects_duplicate_ids(self):
        registry = AdapterRegistry()
        registry.register(SimulationAdapter(descriptor()))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            registry.register(SimulationAdapter(descriptor()))


if __name__ == "__main__":
    unittest.main()
