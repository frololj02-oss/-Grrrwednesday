
import argparse
import re
from pathlib import Path
from typing import Dict, List, Tuple

from uvm_spec import (
    MASK_A,
    MASK_B,
    MASK_C_ADDR,
    MASK_C_CONST,
    MASK_C_REG,
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_SQRT,
    OP_WRITE_MEM,
    OPCODE_SIZES,
    SHIFT_B,
    SHIFT_C,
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


def encode_instruction(inst: Instruction) -> bytes:
    """Encode one intermediate instruction into little-endian bytes."""
    opcode = inst["A"]
    reg_b = inst["B"] & MASK_B
    val_c = inst["C"]
    if opcode == OP_LOAD_CONST:
        masked_c = val_c & MASK_C_CONST
    elif opcode == OP_WRITE_MEM:
        masked_c = val_c & MASK_C_REG
    else:
        masked_c = val_c & MASK_C_ADDR
    word = (opcode & MASK_A) | (reg_b << SHIFT_B) | (masked_c << SHIFT_C)
    size = OPCODE_SIZES[opcode]
    return word.to_bytes(size, byteorder="little")


def assemble(source: str) -> Tuple[List[Instruction], List[bytes]]:
    """Translate assembly text into IR and encoded byte chunks."""
    ir_list = parse_program(source)
    encoded = [encode_instruction(inst) for inst in ir_list]
    return ir_list, encoded


def format_bytes(chunk: bytes) -> str:
    """Format byte sequence as comma-separated hex values."""
    return ", ".join(f"0x{byte:02X}" for byte in chunk)


def build_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser for the assembler."""
    parser = argparse.ArgumentParser(description="UVM Variant 33 Assembler")
    parser.add_argument("source", type=Path, help="Input assembly file")
    parser.add_argument("output", type=Path, help="Output binary file")
    parser.add_argument(
        "--test",
        action="store_true",
        help="Print encoded instructions in hex format",
    )
    return parser


def main() -> None:
    """Run assembler CLI."""
    args = build_parser().parse_args()
    source_text = args.source.read_text(encoding="utf-8")
    _, chunks = assemble(source_text)
    args.output.write_bytes(b"".join(chunks))
    print(f"Assembled instructions: {len(chunks)}")
    if args.test:
        for chunk in chunks:
            print(format_bytes(chunk))


if __name__ == "__main__":
    main()