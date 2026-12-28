import tempfile
import unittest
from pathlib import Path

from nexus.command_center import CommandCenter
from nexus.device_api import (
    AdapterRegistry, Capability, DeviceDescriptor, SimulationAdapter,
)


class CommandCenterTests(unittest.TestCase):
    def test_empty_workspace_is_safe_and_observable(self):
        with tempfile.TemporaryDirectory() as folder:
            center = CommandCenter(workspace=folder, repository_root=folder)
            snapshot = center.snapshot()
            self.assertEqual(snapshot["projects"], [])
            self.assertEqual(snapshot["devices"], [])
            self.assertEqual(snapshot["operating_mode"], "OBSERVE")
            self.assertFalse(snapshot["physical_io"])
            self.assertTrue(snapshot["provenance"]["valid"])
            self.assertEqual(snapshot["provenance"]["entries"], 0)

    def test_lists_simulation_adapter_without_physical_io(self):
        registry = AdapterRegistry()
        descriptor = DeviceDescriptor(
            device_id="virtual-sensor-01",
            adapter_id="demo-sim-v1",
            make="NEXUS",
            model="Virtual Sensor",
            firmware="synthetic",
            protocol="in-process",
            capabilities=(Capability.TELEMETRY,),
            safety_class="simulation",
        )
        registry.register(SimulationAdapter(descriptor))
        with tempfile.TemporaryDirectory() as folder:
            center = CommandCenter(
                workspace=Path(folder) / "workspace",
                repository_root=folder,
                adapters=registry,
            )
            devices = center.devices()
            self.assertEqual(len(devices), 1)
            self.assertEqual(devices[0]["mode"], "simulation")
            self.assertEqual(devices[0]["device_id"], "virtual-sensor-01")

    def test_blueprint_index_is_explicit_about_missing_files(self):
        with tempfile.TemporaryDirectory() as folder:
            entries = CommandCenter(workspace=folder, repository_root=folder).blueprints()
            self.assertEqual(len(entries), 5)
            self.assertTrue(all(entry["exists"] == "false" for entry in entries))


if __name__ == "__main__":
    unittest.main()
