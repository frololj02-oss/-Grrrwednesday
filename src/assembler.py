"""Assembler for UVM variant 33 with algebraic syntax."""

import argparse
import re
from pathlib import Path
from typing import Dict, List, Tuple

from uvm_spec import (
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_SQRT,
    OP_WRITE_MEM,
)

Instruction = Dict[str, int]

PATTERNS: List[Tuple[str, int]] = [
    (r"^r\[(\d+)\]\s*=\s*(\d+)$", OP_LOAD_CONST),
    (r"^r\[(\d+)\]\s*=\s*mem\[(\d+)\]$", OP_READ_MEM),
    (r"^mem\[r\[(\d+)\]\]\s*=\s*r\[(\d+)\]$", OP_WRITE_MEM),
    (r"^mem\[r\[(\d+)\]\]\s*=\s*sqrt\(mem\[(\d+)\]\)$", OP_SQRT),
]


def parse_line(line: str) -> Instruction:
    """Parse a single algebraic assembly line into intermediate dict."""
    cleaned = line.strip()
    for pattern, opcode in PATTERNS:
        match = re.match(pattern, cleaned)
        if match is not None:
            return {
                "A": opcode,
                "B": int(match.group(1)),
                "C": int(match.group(2)),
            }
    raise ValueError(f"Unknown instruction syntax: {cleaned}")


def parse_program(source: str) -> List[Instruction]:
    """Parse full assembly text into a list of instructions."""
    instructions: List[Instruction] = []
    for raw_line in source.splitlines():
        stripped = raw_line.strip()
        if stripped:
            instructions.append(parse_line(stripped))
    return instructions


def build_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser for the assembler."""
    parser = argparse.ArgumentParser(description="UVM Variant 33 Assembler")
    parser.add_argument("source", type=Path, help="Input assembly file")
    parser.add_argument("output", type=Path, help="Output binary file")
    parser.add_argument(
        "--test",
        action="store_true",
        help="Print intermediate representation fields",
    )
    return parser


def main() -> None:
    """Run assembler CLI."""
    args = build_parser().parse_args()
    source_text = args.source.read_text(encoding="utf-8")
    ir_list = parse_program(source_text)
    if args.test:
        for inst in ir_list:
            print(f"A={inst['A']}, B={inst['B']}, C={inst['C']}")


if __name__ == "__main__":
    main()