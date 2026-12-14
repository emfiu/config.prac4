"""Tests for parsing, encoding, and decoding UVM instructions."""

import unittest

from src.assembler import assemble
from src.isa import AssemblyError, decode_program, encode_program


class AssemblerTests(unittest.TestCase):
    def test_instruction_bytes_match_specification(self) -> None:
        source = """
        const 327, r0
        read r29, r16
        write r31, r22
        popcnt 22, r2, r17
        """
        expected = bytes.fromhex(
            "15 47 01 00 00 18 1d 02 50 df 02 b8 56 44"
        )
        self.assertEqual(encode_program(assemble(source)), expected)

    def test_round_trip_binary(self) -> None:
        instructions = assemble("const 17, r4\npopcnt 3, r2, r1")
        decoded = decode_program(encode_program(instructions))
        self.assertEqual(decoded, instructions)

    def test_data_directive_expands_to_loads_and_write(self) -> None:
        instructions = assemble("data 100, 42")
        self.assertEqual(len(instructions), 3)
        decoded = decode_program(encode_program(instructions))
        self.assertEqual(decoded, instructions)

    def test_rejects_bad_command(self) -> None:
        with self.assertRaisesRegex(AssemblyError, "unknown command"):
            assemble("jump r0")

    def test_rejects_out_of_range_fields(self) -> None:
        with self.assertRaisesRegex(AssemblyError, "24 bits"):
            assemble("const 16777216, r0")

    def test_rejects_incomplete_binary(self) -> None:
        with self.assertRaisesRegex(AssemblyError, "incomplete instruction"):
            decode_program(bytes.fromhex("15 00"))


if __name__ == "__main__":
    unittest.main()
