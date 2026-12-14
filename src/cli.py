"""Command-line interface for assembling and running UVM programs."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.assembler import assemble
from src.interpreter import dump_memory, execute
from src.isa import AssemblyError, encode_program, format_fields


def build_parser() -> argparse.ArgumentParser:
    """Create assemble and run subcommands."""
    parser = argparse.ArgumentParser(description="Variant 7 UVM toolchain.")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="assemble a source file")
    assembler.add_argument("source", type=Path)
    assembler.add_argument("binary", type=Path)
    assembler.add_argument("--test", action="store_true")
    runner = commands.add_parser("run", help="execute a binary program")
    runner.add_argument("binary", type=Path)
    runner.add_argument("dump", type=Path)
    runner.add_argument("start", type=int)
    runner.add_argument("end", type=int)
    return parser


def assemble_file(source_path: Path, binary_path: Path, test: bool) -> None:
    """Assemble text to bytecode and optionally print fields and bytes."""
    source = source_path.read_text(encoding="utf-8")
    instructions = assemble(source)
    bytecode = encode_program(instructions)
    binary_path.parent.mkdir(parents=True, exist_ok=True)
    binary_path.write_bytes(bytecode)
    if test:
        offset = 0
        for instruction in instructions:
            encoded = encode_program([instruction])
            print(f"{offset:04d}: {format_fields(instruction)}")
            byte_values = " ".join(f"0x{byte:02X}" for byte in encoded)
            print(f"       bytes: {byte_values}")
            offset += len(encoded)
    print(f"Assembled {len(instructions)} commands to {binary_path}")


def run_file(binary_path: Path, dump_path: Path,
             start: int, end: int) -> None:
    """Execute bytecode and save the selected memory range as CSV."""
    bytecode = binary_path.read_bytes()
    state, command_count = execute(bytecode)
    dump_memory(state.memory, dump_path, start, end)
    print(f"Executed {command_count} commands")
    print(f"Memory dump saved to {dump_path}")


def main(argv: list[str] | None = None) -> int:
    """Run the selected subcommand and report input errors cleanly."""
    args = build_parser().parse_args(argv)
    try:
        if args.command == "assemble":
            assemble_file(args.source, args.binary, args.test)
        else:
            run_file(args.binary, args.dump, args.start, args.end)
    except (OSError, AssemblyError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
