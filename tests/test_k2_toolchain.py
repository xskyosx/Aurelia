import unittest

from k2_signal.codec import K2CodecError
from k2_signal.toolchain import decode_binary, encode_binary


class K2BinaryTransportTests(unittest.TestCase):
    def test_round_trip_all_architecture_tags(self):
        payload = bytes(range(256)) + b"\\x00" + "AURÉLIA".encode("utf-8") + b"\\xff"
        for arch in ("arm64", "x86_64", "riscv64"):
            with self.subTest(arch=arch):
                symbols = encode_binary(payload, arch)
                restored, restored_arch = decode_binary(symbols)
                self.assertEqual(restored, payload)
                self.assertEqual(restored_arch, arch)

    def test_rejects_unknown_architecture(self):
        with self.assertRaises(K2CodecError):
            encode_binary(b"sample", "mips")

    def test_rejects_corrupted_stream(self):
        symbols = encode_binary(b"machine-code", "arm64")
        replacement = "0" if symbols[0] != "0" else "1"
        with self.assertRaises(K2CodecError):
            decode_binary(replacement + symbols[1:])


if __name__ == "__main__":
    unittest.main()
