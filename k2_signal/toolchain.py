"""Multi-architecture assembler/disassembler adapter and K2B/013 binary transport.

Uses installed LLVM/Clang tools for real instruction assembly/disassembly.
Never executes imported or assembled programs.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

from .codec import K2CodecError, decode_bytes, encode_bytes

ARCHES = {
    "arm64": ("aarch64-linux-gnu", 1),
    "x86_64": ("x86_64-linux-gnu", 2),
    "riscv64": ("riscv64-linux-gnu", 3),
}
ARCH_IDS = {value[1]: key for key, value in ARCHES.items()}
MAGIC = b"K2B1"


class ToolchainError(RuntimeError):
    """Missing toolchain or failed assembler/disassembler operation."""


def _tool(*names: str) -> str:
    for name in names:
        path = shutil.which(name)
        if path:
            return path
    raise ToolchainError(
        f"Required tool not found ({' or '.join(names)}). Install LLVM/Clang "
        "and ensure the tools are on PATH."
    )


def assemble(source: Path, arch: str, output: Path) -> dict:
    """Assemble source into a relocatable object file using Clang's LLVM backend."""
    if arch not in ARCHES:
        raise ToolchainError(f"Unsupported architecture {arch!r}; choose {', '.join(ARCHES)}.")
    if not source.is_file():
        raise ToolchainError(f"Assembly source does not exist: {source}")
    clang = _tool("clang")
    target = ARCHES[arch][0]
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [clang, f"--target={target}", "-c", "-x", "assembler", str(source), "-o", str(output)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise ToolchainError(result.stderr.strip() or f"clang exited with {result.returncode}")
    return {"architecture": arch, "target": target, "output": str(output), "bytes": output.stat().st_size}


def disassemble(binary: Path, arch: str, output: Path | None = None) -> str:
    """Disassemble an object/binary to text. This inspects bytes; it never runs them."""
    if arch not in ARCHES:
        raise ToolchainError(f"Unsupported architecture {arch!r}; choose {', '.join(ARCHES)}.")
    if not binary.is_file():
        raise ToolchainError(f"Binary does not exist: {binary}")
    objdump = _tool("llvm-objdump", "llvm-objdump-19", "llvm-objdump-18", "llvm-objdump-17")
    command = [objdump, "-d", f"--triple={ARCHES[arch][0]}", str(binary)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise ToolchainError(result.stderr.strip() or f"objdump exited with {result.returncode}")
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(result.stdout, encoding="utf-8")
    return result.stdout


def encode_binary(data: bytes, arch: str) -> str:
    """Wrap exact binary bytes with architecture, length, SHA-256 and CRC32, then encode 013."""
    if arch not in ARCHES:
        raise K2CodecError(f"Unsupported architecture {arch!r}.")
    arch_id = ARCHES[arch][1]
    header = MAGIC + bytes((arch_id,)) + struct.pack(">Q", len(data)) + hashlib.sha256(data).digest()
    frame = header + data
    frame += struct.pack(">I", zlib.crc32(frame) & 0xFFFFFFFF)
    return encode_bytes(frame)


def decode_binary(symbols: str) -> tuple[bytes, str]:
    """Decode and validate a K2B/013 stream, returning exact bytes and architecture."""
    frame = decode_bytes(symbols.strip())
    minimum = 4 + 1 + 8 + 32 + 4
    if len(frame) < minimum or frame[:4] != MAGIC:
        raise K2CodecError("Invalid or truncated K2B binary frame.")
    arch_id = frame[4]
    if arch_id not in ARCH_IDS:
        raise K2CodecError("Unknown architecture identifier in K2B frame.")
    size = struct.unpack(">Q", frame[5:13])[0]
    digest = frame[13:45]
    if len(frame) != 45 + size + 4:
        raise K2CodecError("K2B payload length mismatch.")
    expected_crc = struct.unpack(">I", frame[-4:])[0]
    if zlib.crc32(frame[:-4]) & 0xFFFFFFFF != expected_crc:
        raise K2CodecError("K2B CRC32 mismatch.")
    payload = frame[45:-4]
    if hashlib.sha256(payload).digest() != digest:
        raise K2CodecError("K2B SHA-256 mismatch.")
    return payload, ARCH_IDS[arch_id]


def main() -> None:
    parser = argparse.ArgumentParser(description="AURÉLIA multi-architecture K2/013 toolchain")
    sub = parser.add_subparsers(dest="command", required=True)

    asm = sub.add_parser("assemble", help="assemble .s source to a relocatable object")
    asm.add_argument("source", type=Path)
    asm.add_argument("--arch", choices=ARCHES, required=True)
    asm.add_argument("--out", type=Path, required=True)

    dis = sub.add_parser("disassemble", help="disassemble an object/binary to text")
    dis.add_argument("binary", type=Path)
    dis.add_argument("--arch", choices=ARCHES, required=True)
    dis.add_argument("--out", type=Path)

    enc = sub.add_parser("encode-binary", help="encode any binary file as a framed 013 stream")
    enc.add_argument("binary", type=Path)
    enc.add_argument("--arch", choices=ARCHES, required=True)
    enc.add_argument("--out", type=Path, required=True)

    dec = sub.add_parser("decode-binary", help="restore exact bytes from a framed 013 stream")
    dec.add_argument("stream", type=Path)
    dec.add_argument("--out", type=Path, required=True)

    args = parser.parse_args()
    try:
        if args.command == "assemble":
            print(assemble(args.source, args.arch, args.out))
        elif args.command == "disassemble":
            rendered = disassemble(args.binary, args.arch, args.out)
            if not args.out:
                sys.stdout.write(rendered)
        elif args.command == "encode-binary":
            symbols = encode_binary(args.binary.read_bytes(), args.arch)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(symbols + "\\n", encoding="ascii")
            print(f"Encoded {args.binary.stat().st_size} bytes as {len(symbols)} 013 symbols.")
        else:
            payload, arch = decode_binary(args.stream.read_text(encoding="ascii"))
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_bytes(payload)
            print(f"Restored {len(payload)} bytes; architecture={arch}; output={args.out}")
    except (ToolchainError, K2CodecError, OSError) as exc:
        parser.exit(2, f"k2-toolchain: {exc}\\n")


if __name__ == "__main__":
    main()
