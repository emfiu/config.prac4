"""Execution engine and CSV memory dump for the educational UVM."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

from src.isa import (
    LOAD_CONSTANT,
    MAX_CONSTANT,
    REGISTER_COUNT,
    POPCNT,
    READ_MEMORY,
    WRITE_MEMORY,
    AssemblyError,
    decode_program,
)


MAX_DUMP_CELLS = 100000
MIN_ADDRESS = 0


@dataclass
class MachineState:
    """Separated register file and sparse data memory."""

    registers: list[int] = field(
        default_factory=lambda: [0] * REGISTER_COUNT
    )
    memory: dict[int, int] = field(default_factory=dict)


def memory_address(value: int) -> int:
    """Check that an address fits the UVM memory model."""
    if not MIN_ADDRESS <= value <= MAX_CONSTANT:
        raise AssemblyError(f"memory address out of range: {value}")
    return value


def execute(bytecode: bytes) -> tuple[MachineState, int]:
    """Decode and execute a program, returning state and command count."""
    instructions = decode_program(bytecode)
    state = MachineState()
    for instruction in instructions:
        opcode = instruction.opcode
        if opcode == LOAD_CONSTANT:
            state.registers[instruction.c] = instruction.b
        elif opcode == READ_MEMORY:
            address = memory_address(state.registers[instruction.c])
            state.registers[instruction.b] = state.memory.get(address, 0)
        elif opcode == WRITE_MEMORY:
            address = memory_address(state.registers[instruction.b])
            state.memory[address] = state.registers[instruction.c]
        elif opcode == POPCNT:
            base = state.registers[int(instruction.d)]
            address = memory_address(base + instruction.b)
            value = state.memory.get(address, 0)
            state.registers[instruction.c] = value.bit_count()
        else:
            raise AssemblyError(f"unsupported opcode: {opcode}")
    return state, len(instructions)


def dump_memory(
    memory: dict[int, int],
    path: Path,
    start: int,
    end: int,
) -> None:
    """Write an inclusive address range to a two-column CSV file."""
    first = memory_address(start)
    last = memory_address(end)
    if first > last:
        raise AssemblyError("dump start address must not exceed its end")
    if last - first + 1 > MAX_DUMP_CELLS:
        raise AssemblyError(f"dump range exceeds {MAX_DUMP_CELLS} cells")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["address", "value"])
        for address in range(first, last + 1):
            writer.writerow([address, memory.get(address, 0)])
