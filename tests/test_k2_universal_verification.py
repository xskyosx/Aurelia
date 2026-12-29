"""End-to-end K2 Universal Verification Engine tests.

Requires Clang and llvm-objdump. These tests assemble and inspect object files;
they never execute generated machine code.
"""
from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from k2_signal.codec import K2CodecError
from k2_signal.toolchain import ARCHES, assemble, decode_binary, disassemble, encode_binary

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = {
    "arm64": ("examples/k2_add_aarch64.s", "add"),
    "x86_64": ("examples/k2_add_x86_64.s", "leaq"),
    "riscv64": ("examples/k2_add_riscv64.s", "add"),
}


@unittest.skipUnless(
    shutil.which("clang") and any(
        shutil.which(name)
        for name in ("llvm-objdump", "llvm-objdump-19", "llvm-objdump-18", "llvm-objdump-17")
    ),
    "Clang and llvm-objdump are required for end-to-end toolchain tests",
)
class K2UniversalVerificationTests(unittest.TestCase):
    def test_all_architectures_assemble_round_trip_and_disassemble(self):
        with tempfile.TemporaryDirectory(prefix="k2-uve-") as temp:
            work = Path(temp)

            for arch, (source_name, expected_instruction) in EXAMPLES.items():
                with self.subTest(architecture=arch):
                    source = ROOT / source_name
                    original = work / f"{arch}.o"
                    restored = work / f"{arch}-restored.o"
                    stream = work / f"{arch}.013"
                    listing = work / f"{arch}.txt"

                    metadata = assemble(source, arch, original)
                    self.assertEqual(metadata["architecture"], arch)
                    self.assertGreater(metadata["bytes"], 0)

                    symbols = encode_binary(original.read_bytes(), arch)
                    payload, decoded_arch = decode_binary(symbols)
                    self.assertEqual(decoded_arch, arch)
                    self.assertEqual(payload, original.read_bytes())

                    restored.write_bytes(payload)
                    self.assertEqual(restored.read_bytes(), original.read_bytes())

                    rendered = disassemble(restored, arch, listing)
                    self.assertTrue(listing.is_file())
                    self.assertIn("<k2_add>", rendered)
                    self.assertIn(expected_instruction, rendered)
                    self.assertRegex(rendered, r"\\bret")

    def test_corrupted_stream_is_rejected(self):
        symbols = encode_binary(b"verification-payload", "arm64")
        index = len(symbols) // 2
        replacement = "0" if symbols[index] != "0" else "1"
        damaged = symbols[:index] + replacement + symbols[index + 1 :]
        with self.assertRaises(K2CodecError):
            decode_binary(damaged)

    def test_architecture_tags_remain_distinct(self):
        payload = b"same-object-bytes"
        decoded = {
            arch: decode_binary(encode_binary(payload, arch))[1]
            for arch in ARCHES
        }
        self.assertEqual(decoded, {arch: arch for arch in ARCHES})


if __name__ == "__main__":
    unittest.main()
