# K2/013 Multi-Architecture Assembler and Disassembler

K2 uses the LLVM/Clang toolchain to assemble and disassemble real instruction
sets. The supported targets are:

| K2 target | LLVM target triple |
| --- | --- |
| `arm64` | `aarch64-linux-gnu` |
| `x86_64` | `x86_64-linux-gnu` |
| `riscv64` | `riscv64-linux-gnu` |

## Requirements

Install Clang and LLVM's `llvm-objdump` and ensure both are on `PATH`.
On Debian/Ubuntu: `sudo apt install clang llvm`.

## Assemble

```bash
python3 -m k2_signal.toolchain assemble examples/k2_add_aarch64.s --arch arm64 --out build/hello-aarch64.o
```

The output is a relocatable object file. Linking it into an executable is a
separate toolchain step and may require a target sysroot and linker.

## Disassemble

```bash
python3 -m k2_signal.toolchain disassemble build/hello-aarch64.o --arch arm64 --out build/hello-aarch64.disasm.txt
```

Disassembly recovers machine instructions, not original comments, source
formatting, or high-level variable names. The architecture must match the
binary's actual instruction set.

## Encode and restore binary through 013

```bash
python3 -m k2_signal.toolchain encode-binary build/hello-aarch64.o --arch arm64 --out build/hello-aarch64.013
python3 -m k2_signal.toolchain decode-binary build/hello-aarch64.013 --out build/hello-restored.o
cmp build/hello-aarch64.o build/hello-restored.o
```

The K2B1 frame stores an architecture tag, exact payload length, SHA-256 digest,
and CRC32. The 013 stream uses the existing six-trit-per-byte codec. This
preserves every input byte; it does not interpret or execute the binary.

## Safety and limits

- Assembly and disassembly invoke external LLVM tools but never execute the
  produced or imported program.
- Imported binaries are treated as untrusted data.
- Object-file disassembly depends on a correct architecture selection.
- K2's trit representation expands each byte to six symbols; it is a reversible
  representation, not compression.
- This adapter creates relocatable object files. Cross-linking, executable
  loading, and emulation are intentionally separate features.
