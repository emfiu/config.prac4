"""Tests for UVM execution and CSV memory output."""

import csv
import tempfile
import unittest
from pathlib import Path

from src.assembler import assemble
from src.interpreter import dump_memory, execute
from src.isa import encode_program


class InterpreterTests(unittest.TestCase):
    def test_read_and_write_copy_values_between_memory_cells(self) -> None:
        source = """
        data 300, 11
        const 300, r0
        const 400, r1
        read r2, r0
        write r1, r2
        """
        state, count = execute(encode_program(assemble(source)))
        self.assertEqual(state.memory[300], 11)
        self.assertEqual(state.memory[400], 11)
        self.assertEqual(count, 7)

    def test_popcnt_reads_offset_and_stores_register_result(self) -> None:
        source = """
        data 900, 255
        const 900, r0
        popcnt 0, r1, r0
        """
        state, _ = execute(encode_program(assemble(source)))
        self.assertEqual(state.registers[1], 8)

    def test_vector_eight_popcnt_writes_back_in_place(self) -> None:
        source_path = (
            Path(__file__).parents[1]
            / "examples"
            / "vector8_popcnt.asm"
        )
        instructions = assemble(source_path.read_text(encoding="utf-8"))
        state, _ = execute(encode_program(instructions))
        self.assertEqual(
            [state.memory[address] for address in range(900, 908)],
            [0, 1, 2, 3, 4, 8, 4, 16],
        )

    def test_csv_dump_includes_empty_cells(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "memory.csv"
            dump_memory({10: 5}, path, 10, 12)
            with path.open(encoding="utf-8", newline="") as source:
                rows = list(csv.reader(source))
            expected = [["address", "value"], ["10", "5"],
                        ["11", "0"], ["12", "0"]]
            self.assertEqual(rows, expected)


if __name__ == "__main__":
    unittest.main()
