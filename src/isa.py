"""Instruction definitions, validation, and binary encoding."""

from __future__ import annotations

from dataclasses import dataclass


LOAD_CONSTANT = 21
READ_MEMORY = 24
WRITE_MEMORY = 80
POPCNT = 184
REGISTER_COUNT = 32
MAX_CONSTANT = 0xFFFFFF
MAX_DISPLACEMENT = 31
MAX_REGISTER = REGISTER_COUNT - 1
MIN_FIELD = 0
LOAD_SIZE = 5
MEMORY_SIZE = 3


class AssemblyError(ValueError):
    """Invalid assembly source or instruction fields."""


@dataclass(frozen=True)
class Instruction:
    """Decoded UVM instruction fields."""

    opcode: int
    b: int
    c: int
    d: int | None = None


def instruction_size(opcode: int) -> int:
    """Return the encoded width for a supported instruction."""
    if opcode == LOAD_CONSTANT:
        return LOAD_SIZE
    if opcode in {READ_MEMORY, WRITE_MEMORY, POPCNT}:
        return MEMORY_SIZE
    raise AssemblyError(f"unknown opcode: {opcode}")


def validate_instruction(instruction: Instruction) -> None:
    """Check every field against the width in the UVM specification."""
    opcode = instruction.opcode
    if opcode == LOAD_CONSTANT:
        if not MIN_FIELD <= instruction.b <= MAX_CONSTANT:
            raise AssemblyError("constant must fit in 24 bits")
        if not MIN_FIELD <= instruction.c <= MAX_REGISTER:
            raise AssemblyError("register address must fit in 5 bits")
        if instruction.d is not None:
            raise AssemblyError("load does not have a D field")
        return
    if opcode in {READ_MEMORY, WRITE_MEMORY}:
        fields = (instruction.b, instruction.c)
        if any(not MIN_FIELD <= field <= MAX_REGISTER for field in fields):
            raise AssemblyError("register addresses must fit in 5 bits")
        if instruction.d is not None:
            raise AssemblyError("instruction does not have a D field")
        return
    if opcode == POPCNT:
        fields = (instruction.b, instruction.c, instruction.d)
        if any(field is None or not MIN_FIELD <= field <= MAX_DISPLACEMENT
               for field in fields):
            raise AssemblyError("popcnt fields must fit in 5 bits")
        return
    raise AssemblyError(f"unknown opcode: {opcode}")


def encode_instruction(instruction: Instruction) -> bytes:
    """Pack one instruction into its little-endian byte sequence."""
    validate_instruction(instruction)
    if instruction.opcode == LOAD_CONSTANT:
        word = instruction.opcode | (instruction.b << 8) | (instruction.c << 32)
    elif instruction.opcode in {READ_MEMORY, WRITE_MEMORY}:
        word = instruction.opcode | (instruction.b << 8) | (instruction.c << 13)
    else:
        word = (
            instruction.opcode
            | (instruction.b << 8)
            | (instruction.c << 13)
            | (int(instruction.d) << 18)
        )
    return word.to_bytes(instruction_size(instruction.opcode), "little")


def encode_program(instructions: list[Instruction]) -> bytes:
    """Encode a sequence of instructions into one bytecode stream."""
    return b"".join(encode_instruction(item) for item in instructions)


def decode_program(bytecode: bytes) -> list[Instruction]:
    """Decode a bytecode stream and reject incomplete or unknown commands."""
    instructions: list[Instruction] = []
    offset = 0
    while offset < len(bytecode):
        opcode = bytecode[offset]
        size = instruction_size(opcode)
        chunk = bytecode[offset:offset + size]
        if len(chunk) != size:
            raise AssemblyError(f"incomplete instruction at byte {offset}")
        word = int.from_bytes(chunk, "little")
        if opcode == LOAD_CONSTANT:
            item = Instruction(opcode, (word >> 8) & MAX_CONSTANT,
                               (word >> 32) & MAX_REGISTER)
        elif opcode in {READ_MEMORY, WRITE_MEMORY}:
            item = Instruction(opcode, (word >> 8) & MAX_REGISTER,
                               (word >> 13) & MAX_REGISTER)
        else:
            item = Instruction(
                opcode,
                (word >> 8) & MAX_DISPLACEMENT,
                (word >> 13) & MAX_REGISTER,
                (word >> 18) & MAX_REGISTER,
            )
        validate_instruction(item)
        instructions.append(item)
        offset += size
    return instructions


def format_fields(instruction: Instruction) -> str:
    """Format the intermediate representation used in test mode."""
    fields = [f"A={instruction.opcode}", f"B={instruction.b}",
              f"C={instruction.c}"]
    if instruction.d is not None:
        fields.append(f"D={instruction.d}")
    return ", ".join(fields)
