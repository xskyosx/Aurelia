"""Read-only host telemetry for AURÉLIA Mission Control.

Reports physical host CPU/memory data when Linux exposes it. UG-013 virtual
CPU state is separate and must never be presented as host utilization.
"""
import json
import time
from pathlib import Path


def _cpu_counters(proc_root):
    fields = (proc_root / "stat").read_text(encoding="utf-8").splitlines()[0].split()
    if not fields or fields[0] != "cpu":
        raise ValueError("Linux aggregate CPU counters unavailable")
    values = [int(value) for value in fields[1:]]
    idle = values[3] + (values[4] if len(values) > 4 else 0)
    return sum(values), idle


def _memory(proc_root):
    values = {}
    for line in (proc_root / "meminfo").read_text(encoding="utf-8").splitlines():
        key, _, rest = line.partition(":")
        parts = rest.strip().split()
        if parts and parts[0].isdigit():
            values[key] = int(parts[0]) * (1024 if len(parts) > 1 and parts[1] == "kB" else 1)
    total = values.get("MemTotal")
    available = values.get("MemAvailable")
    if total is None:
        return None
    used = total - available if available is not None else None
    return {"total_bytes": total, "available_bytes": available, "used_bytes": used}


def _temperatures(sys_root):
    readings = []
    thermal_root = sys_root / "class" / "thermal"
    for path in sorted(thermal_root.glob("thermal_zone*")):
        temp_path = path / "temp"
        try:
            raw = float(temp_path.read_text(encoding="utf-8").strip())
        except (OSError, ValueError):
            continue
        kind_path = path / "type"
        try:
            kind = kind_path.read_text(encoding="utf-8").strip()
        except OSError:
            kind = path.name
        # Linux thermal sysfs reports millidegrees Celsius on standard kernels.
        celsius = raw / 1000.0
        if -40 <= celsius <= 150:
            readings.append({"sensor": kind, "celsius": round(celsius, 1),
                             "source": str(temp_path)})
    return readings


def collect(interval=0.15, proc_root="/proc", sys_root="/sys"):
    if not isinstance(interval, (int, float)) or interval < 0 or interval > 2:
        raise ValueError("interval must be between 0 and 2 seconds")
    proc_root, sys_root = Path(proc_root), Path(sys_root)
    cpu = None
    try:
        first = _cpu_counters(proc_root)
        if interval:
            time.sleep(interval)
        second = _cpu_counters(proc_root)
        total_delta, idle_delta = second[0] - first[0], second[1] - first[1]
        if total_delta > 0:
            cpu = round(100.0 * (1.0 - idle_delta / total_delta), 1)
    except (OSError, ValueError, IndexError):
        pass
    try:
        memory = _memory(proc_root)
    except (OSError, ValueError, IndexError):
        memory = None
    temperatures = _temperatures(sys_root)
    return {
        "source": "host_os_read_only",
        "platform": "linux_procfs_sysfs" if (proc_root / "stat").exists() else "unsupported",
        "cpu_utilization_percent": cpu,
        "memory": memory,
        "temperatures": temperatures,
        "temperature_note": "Only kernel-exposed thermal zones are listed; an empty list does not mean zero temperature.",
        "virtual_cpu_note": "UG-013 virtual CPU registers and steps are simulation metrics, not host CPU utilization.",
    }


def main():
    print(json.dumps(collect(), indent=2))


if __name__ == "__main__":
    main()
