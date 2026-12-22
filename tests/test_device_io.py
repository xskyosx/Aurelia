import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from ai_core.device_io import TermuxDevice, DeviceIOError
class DeviceIOTests(unittest.TestCase):
 def test_import_selected_file(self):
  with tempfile.TemporaryDirectory() as d:
   src=Path(d)/"note.txt"; src.write_text("hello")
   target=Path(TermuxDevice(Path(d)/"vault").import_selected_file(src))
   self.assertEqual(target.read_text(),"hello")
 def test_rejects_unapproved_extension(self):
  with tempfile.TemporaryDirectory() as d:
   src=Path(d)/"x.exe"; src.write_bytes(b"x")
   with self.assertRaises(ValueError): TermuxDevice(Path(d)/"v").import_selected_file(src)
 def test_camera_requires_explicit_call_and_checks_file(self):
  with tempfile.TemporaryDirectory() as d:
   device=TermuxDevice(d)
   def fake(args): Path(args[-1]).write_bytes(b"jpeg")
   with patch.object(device,"_run",side_effect=fake): self.assertTrue(Path(device.capture_photo()).is_file())
 def test_missing_api_is_reported(self):
  with tempfile.TemporaryDirectory() as d:
   device=TermuxDevice(d)
   with patch("ai_core.device_io.subprocess.run",side_effect=FileNotFoundError()):
    with self.assertRaises(DeviceIOError): device._run(["termux-camera-photo"])
if __name__ == "__main__": unittest.main()
