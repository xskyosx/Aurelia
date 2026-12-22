import json
from .cpu import Instruction, UG013CPU

def main():
    program = [
        Instruction("LOAD", 0, 7),
        Instruction("LOAD", 1, 5),
        Instruction("ADD", 0, 1),
        Instruction("STORE", 0, 0),
        Instruction("HALT"),
    ]
    state = UG013CPU().run(program)
    print(json.dumps({
        "status": "SIMULATION",
        "halted": state.halted,
        "steps": state.steps,
        "registers": state.registers,
        "memory": state.memory,
    }, indent=2))

if __name__ == "__main__":
    main()
