"""A bounded, deterministic LUNA Assembly interpreter; no host access."""
from dataclasses import dataclass, field
import math
import re


class AssemblyError(ValueError):
    """Invalid or unsafe assembly program."""


@dataclass
class AssemblyResult:
    output: list[str]
    registers: dict[str, float]
    steps: int
    halted: bool = True


@dataclass
class _Instruction:
    line: int
    op: str
    args: list[str] = field(default_factory=list)


class LunaVM:
    REGISTERS = tuple("ABCDEFGH")
    OPS = {"SET": 2, "MOV": 2, "ADD": 2, "SUB": 2, "MUL": 2,
           "K2": 1, "CMP": 2, "JMP": 1, "JZ": 1, "JNZ": 1,
           "PRINT": 1, "HALT": 0}

    def __init__(self, max_steps: int = 1000):
        if not isinstance(max_steps, int) or max_steps < 1:
            raise ValueError("max_steps must be a positive integer")
        self.max_steps = max_steps

    def run(self, source: str) -> AssemblyResult:
        if not isinstance(source, str):
            raise AssemblyError("Program must be text.")
        instructions, labels = self._parse(source)
        registers = {name: 0.0 for name in self.REGISTERS}
        output, pc, steps, comparison = [], 0, 0, 0

        def register(token, line):
            name = token.upper()
            if name not in registers:
                raise AssemblyError("line %d: expected register A-H, got %s" % (line, token))
            return name

        def value(token, line):
            name = token.upper()
            if name in registers:
                return registers[name]
            try:
                number = float(token)
            except ValueError as exc:
                raise AssemblyError("line %d: unknown value/register %s" % (line, token)) from exc
            if not math.isfinite(number):
                raise AssemblyError("line %d: numeric values must be finite" % line)
            return number

        while pc < len(instructions):
            if steps >= self.max_steps:
                raise AssemblyError("Instruction limit reached; possible infinite loop.")
            ins = instructions[pc]
            steps += 1
            args, op, line = ins.args, ins.op, ins.line
            next_pc = pc + 1
            if op == "HALT":
                return AssemblyResult(output, registers, steps, True)
            if op in {"SET", "MOV"}:
                registers[register(args[0], line)] = value(args[1], line)
            elif op in {"ADD", "SUB", "MUL"}:
                target, rhs = register(args[0], line), value(args[1], line)
                if op == "ADD":
                    registers[target] += rhs
                elif op == "SUB":
                    registers[target] -= rhs
                else:
                    registers[target] *= rhs
            elif op == "K2":
                target = register(args[0], line)
                registers[target] = -registers[target]
            elif op == "CMP":
                left, right = value(args[0], line), value(args[1], line)
                comparison = (left > right) - (left < right)
            elif op in {"JMP", "JZ", "JNZ"}:
                jump = op == "JMP" or (op == "JZ" and comparison == 0) or (op == "JNZ" and comparison != 0)
                if jump:
                    next_pc = labels[args[0].upper()]
            elif op == "PRINT":
                output.append(str(value(args[0], line)))
            pc = next_pc
        raise AssemblyError("Program ended without HALT.")

    def _parse(self, source):
        instructions, labels = [], {}
        for number, raw in enumerate(source.splitlines(), 1):
            text = raw.split(";", 1)[0].strip()
            if not text:
                continue
            if text.endswith(":"):
                label = text[:-1].strip().upper()
                if not re.fullmatch(r"[A-Z_][A-Z0-9_]*", label):
                    raise AssemblyError("line %d: invalid label" % number)
                if label in labels:
                    raise AssemblyError("line %d: duplicate label %s" % (number, label))
                labels[label] = len(instructions)
                continue
            parts = text.split()
            op, args = parts[0].upper(), parts[1:]
            if op not in self.OPS:
                raise AssemblyError("line %d: unknown instruction %s" % (number, op))
            if len(args) != self.OPS[op]:
                raise AssemblyError("line %d: %s expects %d argument(s)" % (number, op, self.OPS[op]))
            instructions.append(_Instruction(number, op, args))
        for ins in instructions:
            if ins.op in {"JMP", "JZ", "JNZ"} and ins.args[0].upper() not in labels:
                raise AssemblyError("line %d: unknown label %s" % (ins.line, ins.args[0]))
        if not instructions or instructions[-1].op != "HALT":
            raise AssemblyError("Program must end with HALT.")
        return instructions, labels
