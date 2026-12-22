import unittest
from k2_lab.run_experiment import run
from k2_lab.observer import coincidence_report
from virtual_cpu.cpu import Instruction, UG013CPU, CPUError
from core.roles import LunaInputCore, AdaVerificationCore, AuroraComputeCore

class K2Tests(unittest.TestCase):
    def test_requested_baseline_is_reproducible(self):
        a = run()
        b = run()
        self.assertEqual(a, b)
        self.assertEqual(a["status"], "SIMULATION_ONLY")
        self.assertEqual(a["coincidence"]["light_events"], 44)
        self.assertEqual(a["coincidence"]["sound_events"], 44)
    def test_wide_window_accepts_all_generated_pairs(self):
        result = run(window_ms=0.50)
        self.assertEqual(result["coincidence"]["coincidences"], 44)
    def test_bad_window_rejected(self):
        with self.assertRaises(ValueError):
            coincidence_report([0.0], [0.0], -0.1)

class CPUTests(unittest.TestCase):
    def test_add_and_store(self):
        program = [Instruction("LOAD",0,7), Instruction("LOAD",1,5),
                   Instruction("ADD",0,1), Instruction("STORE",0,0),
                   Instruction("HALT")]
        state = UG013CPU().run(program)
        self.assertEqual(state.registers[0], 12)
        self.assertEqual(state.memory[0], 12)
        self.assertTrue(state.halted)
    def test_requires_halt(self):
        with self.assertRaises(CPUError):
            UG013CPU().run([Instruction("LOAD",0,1)])

class CoreTests(unittest.TestCase):
    def test_roles(self):
        self.assertEqual(LunaInputCore().accept("card"), "card")
        self.assertTrue(AdaVerificationCore().verify_range(3,0,4))
        self.assertEqual(AuroraComputeCore().summarize([2,5])["maximum"], 5)

if __name__ == "__main__":
    unittest.main()
