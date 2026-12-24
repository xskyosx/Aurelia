import tempfile
import unittest
from pathlib import Path

from luna_suite.system_monitor import collect


class HostTelemetryTests(unittest.TestCase):
    def test_reports_memory_and_separates_host_cpu_from_virtual_cpu(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            proc = root / "proc"
            sysroot = root / "sys"
            thermal = sysroot / "class" / "thermal" / "thermal_zone0"
            proc.mkdir()
            thermal.mkdir(parents=True)
            (proc / "stat").write_text("cpu 100 0 50 850 0 0 0 0 0 0\\n", encoding="utf-8")
            (proc / "meminfo").write_text(
                "MemTotal: 1000 kB\\nMemAvailable: 400 kB\\n", encoding="utf-8")
            (thermal / "type").write_text("cpu-thermal", encoding="utf-8")
            (thermal / "temp").write_text("42000", encoding="utf-8")
            result = collect(interval=0, proc_root=proc, sys_root=sysroot)
            self.assertEqual(result["source"], "host_os_read_only")
            self.assertEqual(result["memory"]["total_bytes"], 1024000)
            self.assertEqual(result["temperatures"][0]["celsius"], 42.0)
            self.assertIn("not host CPU utilization", result["virtual_cpu_note"])

    def test_missing_procfs_is_graceful(self):
        with tempfile.TemporaryDirectory() as folder:
            result = collect(interval=0, proc_root=Path(folder) / "missing",
                             sys_root=Path(folder) / "missing-sys")
            self.assertIsNone(result["cpu_utilization_percent"])
            self.assertIsNone(result["memory"])
            self.assertEqual(result["temperatures"], [])


if __name__ == "__main__":
    unittest.main()
