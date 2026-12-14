"""Parser for the human-readable variant 7 assembly syntax."""

from __future__ import annotations

from src.isa import (
    LOAD_CONSTANT,
    POPCNT,
    READ_MEMORY,
    WRITE_MEMORY,
    AssemblyError,
    Instruction,
    encode_program,
)


DATA_ADDRESS_REGISTER = 30
DATA_VALUE_REGISTER = 31


def parse_integer(token: str, line_number: int) -> int:
    """Parse a decimal or hexadecimal operand with line context."""
    try:
        return int(token.strip(), 0)
    except ValueError as error:
        raise AssemblyError(
            f"line {line_number}: invalid integer {token!r}"
        ) from error


def parse_register(token: str, line_number: int) -> int:
    """Parse a register such as r0 or r31."""
    value = token.strip().lower()
    if not value.startswith("r") or not value[1:].isdigit():
        raise AssemblyError(f"line {line_number}: expected a register like r0")
    return parse_integer(value[1:], line_number)


def split_operands(text: str, count: int, line_number: int) -> list[str]:
    """Split comma-separated operands and check the operand count."""
    operands = [part.strip() for part in text.split(",")]
    if len(operands) != count or any(not item for item in operands):
        raise AssemblyError(
            f"line {line_number}: expected {count} comma-separated operands"
        )
    return operands


def expand_data(address: int, value: int) -> list[Instruction]:
    """Expand a data initializer into load and write instructions."""
    return [
        Instruction(LOAD_CONSTANT, value, DATA_VALUE_REGISTER),
        Instruction(LOAD_CONSTANT, address, DATA_ADDRESS_REGISTER),
        Instruction(WRITE_MEMORY, DATA_ADDRESS_REGISTER, DATA_VALUE_REGISTER),
    ]


def parse_line(line: str, line_number: int) -> list[Instruction]:
    """Parse one assembly instruction or the data initialization directive."""
    command, _, operands_text = line.partition(" ")
    operands_text = operands_text.strip()
    name = command.lower()
    if name == "const":
        value, register = split_operands(operands_text, 2, line_number)
        return [Instruction(
            LOAD_CONSTANT,
            parse_integer(value, line_number),
            parse_register(register, line_number),
        )]
    if name in {"read", "write"}:
        left, right = split_operands(operands_text, 2, line_number)
        opcode = READ_MEMORY if name == "read" else WRITE_MEMORY
        return [Instruction(
            opcode,
            parse_register(left, line_number),
            parse_register(right, line_number),
        )]
    if name == "popcnt":
        offset, target, base = split_operands(operands_text, 3, line_number)
        return [Instruction(
            POPCNT,
            parse_integer(offset, line_number),
            parse_register(target, line_number),
            parse_register(base, line_number),
        )]
    if name == "data":
        address, value = split_operands(operands_text, 2, line_number)
        return expand_data(
            parse_integer(address, line_number),
            parse_integer(value, line_number),
        )
    raise AssemblyError(f"line {line_number}: unknown command {command!r}")


def assemble(source: str) -> list[Instruction]:
    """Parse source text into the instruction intermediate representation."""
    instructions: list[Instruction] = []
    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.partition("#")[0].strip()
        if line:
            instructions.extend(parse_line(line, line_number))
    for instruction in instructions:
        encode_program([instruction])
    return instructions
