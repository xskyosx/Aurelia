import tempfile
import unittest
from pathlib import Path
from k2_signal.codec import K2CodecError, decode_bytes, decode_source, encode_bytes, encode_source
from k2_signal.waveform import build_signal, write_light_csv, write_wav

class K2CodecTests(unittest.TestCase):
    def test_all_byte_values_round_trip(self):
        data = bytes(range(256)); self.assertEqual(decode_bytes(encode_bytes(data)), data)
    def test_source_round_trip_exact(self):
        source = 'def k2():\\n    return "013"\\n'
        self.assertEqual(decode_source(encode_source(source)), source)
    def test_checksum_detects_corruption(self):
        symbols = encode_source("print('K2')"); replacement = "0" if symbols[-1] != "0" else "1"
        with self.assertRaises(K2CodecError): decode_source(symbols[:-1] + replacement)
    def test_rejects_invalid_symbols(self):
        with self.assertRaises(K2CodecError): decode_bytes("000002")
    def test_signal_plan_has_slow_bounded_slots(self):
        plan = build_signal("013", slot_ms=500)
        self.assertEqual(plan["duration_ms"], 1500)
        self.assertEqual([e["symbol"] for e in plan["events"]], list("013"))
        self.assertTrue(all(0 <= e["light_brightness"] <= 0.32 for e in plan["events"]))
    def test_exports_are_created(self):
        plan = build_signal("013")
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "light.csv"; wav_path = Path(directory) / "audio.wav"
            write_light_csv(plan, csv_path); write_wav(plan, wav_path)
            self.assertGreater(csv_path.stat().st_size, 0); self.assertGreater(wav_path.stat().st_size, 44)

if __name__ == "__main__": unittest.main()
