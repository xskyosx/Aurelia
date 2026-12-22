"""Small register-based educational virtual CPU."""
from dataclasses import dataclass, field

class CPUError(Exception):
    pass

@dataclass(frozen=True)
class Instruction:
    op: str
    a: int = 0
    b: int = 0

@dataclass
class State:
    registers: list = field(default_factory=lambda: [0] * 4)
    memory: list = field(default_factory=lambda: [0] * 16)
    halted: bool = False
    steps: int = 0

class AdaVerifier:
    OPS = {"LOAD", "ADD", "XOR", "STORE", "HALT"}
    def verify(self, program):
        if not program or program[-1].op != "HALT":
            raise CPUError("Program must be non-empty and end in HALT")
        for i, ins in enumerate(program):
            if ins.op not in self.OPS:
                raise CPUError(f"Unknown opcode at {i}: {ins.op}")
            if ins.op in {"LOAD", "ADD", "XOR", "STORE"} and not 0 <= ins.a < 4:
                raise CPUError(f"Register out of range at {i}")
            if ins.op in {"ADD", "XOR"} and not 0 <= ins.b < 4:
                raise CPUError(f"Second register out of range at {i}")
            if ins.op == "STORE" and not 0 <= ins.b < 16:
                raise CPUError(f"Memory address out of range at {i}")
            if ins.op == "LOAD" and ins.b < 0:
                raise CPUError("LOAD immediate must be non-negative")
        return True

class UG013CPU:
    def __init__(self):
        self.verifier = AdaVerifier()
    def run(self, program, max_steps=100):
        self.verifier.verify(program)
        state = State()
        for ins in program:
            if state.steps >= max_steps:
                raise CPUError("Execution step limit reached")
            state.steps += 1
            if ins.op == "LOAD":
                state.registers[ins.a] = ins.b
            elif ins.op == "ADD":
                state.registers[ins.a] += state.registers[ins.b]
            elif ins.op == "XOR":
                state.registers[ins.a] ^= state.registers[ins.b]
            elif ins.op == "STORE":
                state.memory[ins.b] = state.registers[ins.a]
            elif ins.op == "HALT":
                state.halted = True
                break
        if not state.halted:
            raise CPUError("CPU did not halt")
        return state
