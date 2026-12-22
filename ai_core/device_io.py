"""Explicit, permission-gated Android/Termux device capture and file import."""
import os, shutil, subprocess, time
from pathlib import Path
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".wav", ".m4a", ".mp3", ".ogg", ".flac", ".mp4", ".3gp", ".txt", ".pdf", ".json", ".csv", ".md"}
DEFAULT_MAX_BYTES = 100 * 1024 * 1024
class DeviceIOError(RuntimeError): pass
class TermuxDevice:
    def __init__(self, vault_dir=None, command_timeout=180):
        root = vault_dir or os.environ.get("AURELIA_VAULT", str(Path.home() / "aurelia_vault"))
        self.vault = Path(root).expanduser().resolve()
        self.vault.mkdir(parents=True, exist_ok=True)
        self.command_timeout = command_timeout
    def _run(self, args):
        try:
            return subprocess.run(args, check=True, capture_output=True, text=True, timeout=self.command_timeout)
        except FileNotFoundError as exc:
            raise DeviceIOError("Missing command %s. Install Termux:API and its termux-api package." % args[0]) from exc
        except subprocess.CalledProcessError as exc:
            raise DeviceIOError("Device command failed: " + (exc.stderr or exc.stdout or str(exc))[-1200:]) from exc
        except subprocess.TimeoutExpired as exc:
            raise DeviceIOError("Device command timed out") from exc
    def capture_photo(self, camera_id=0):
        """Take one still photo only when explicitly called; Android permission required."""
        if not isinstance(camera_id, int) or camera_id < 0: raise ValueError("camera_id must be non-negative")
        target = self.vault / ("photo_%d.jpg" % time.time_ns())
        self._run(["termux-camera-photo", "-c", str(camera_id), str(target)])
        if not target.is_file() or target.stat().st_size == 0: raise DeviceIOError("No usable camera image returned")
        return str(target)
    def record_audio(self, seconds=5):
        """Record one bounded clip only when explicitly called; Android permission required."""
        if not isinstance(seconds, int) or not 1 <= seconds <= 60: raise ValueError("Recording length must be 1..60 seconds")
        target = self.vault / ("audio_%d.m4a" % time.time_ns())
        self._run(["termux-microphone-record", "-f", str(target), "-l", str(seconds)])
        if not target.is_file() or target.stat().st_size == 0: raise DeviceIOError("No usable audio recording returned")
        return str(target)
    def import_selected_file(self, source_path, max_bytes=DEFAULT_MAX_BYTES):
        """Copy one user-selected file; never recursively scans phone storage."""
        source = Path(source_path).expanduser().resolve(strict=True)
        if not source.is_file(): raise ValueError("Selected source must be a regular file")
        if source.suffix.lower() not in ALLOWED_EXTENSIONS: raise ValueError("File extension is not allowlisted")
        size = source.stat().st_size
        if size <= 0 or size > max_bytes: raise ValueError("File empty or exceeds size limit")
        target = self.vault / ("import_%d_%s" % (time.time_ns(), source.name))
        shutil.copy2(str(source), str(target))
        return str(target)
    def play_audio(self, audio_path):
        path = Path(audio_path).expanduser().resolve(strict=True)
        if not path.is_file() or path.suffix.lower() not in ALLOWED_EXTENSIONS: raise ValueError("Unsupported media file")
        self._run(["termux-media-player", "play", str(path)])
        return str(path)
    def list_vault_files(self): return sorted(str(p) for p in self.vault.iterdir() if p.is_file())
