import argparse
import csv
import math
from pathlib import Path
from typing import Dict, List, Tuple

from uvm_spec import (
    DATA_MEMORY_SIZE,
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
    REGISTER_COUNT,
    SHIFT_B,
    SHIFT_C,
)

Instruction = Dict[str, int]
RANGE_PARTS = 2
INITIAL_PC = 0


def decode_instruction(code: bytes, offset: int) -> Tuple[Instruction, int]:
    opcode = code[offset] & MASK_A
    if opcode not in OPCODE_SIZES:
        raise ValueError(f"Unknown opcode: {opcode}")
    size = OPCODE_SIZES[opcode]
    raw = int.from_bytes(code[offset:offset + size], byteorder="little")
    reg_b = (raw >> SHIFT_B) & MASK_B
    if opcode == OP_LOAD_CONST:
        val_c = (raw >> SHIFT_C) & MASK_C_CONST
    elif opcode == OP_WRITE_MEM:
        val_c = (raw >> SHIFT_C) & MASK_C_REG
    else:
        val_c = (raw >> SHIFT_C) & MASK_C_ADDR
    return {"A": opcode, "B": reg_b, "C": val_c}, offset + size


class UvmInterpreter:
    def __init__(self, mem_size: int = DATA_MEMORY_SIZE) -> None:
        self.registers: List[int] = [0] * REGISTER_COUNT
        self.data_memory: List[int] = [0] * mem_size

    def execute_instruction(self, inst: Instruction) -> None:
        opcode = inst["A"]
        reg_b = inst["B"]
        val_c = inst["C"]
        if opcode == OP_LOAD_CONST:
            self.registers[reg_b] = val_c
        elif opcode == OP_READ_MEM:
            self.registers[reg_b] = self.data_memory[val_c]
        elif opcode == OP_WRITE_MEM:
            addr = self.registers[reg_b]
            self.data_memory[addr] = self.registers[val_c]
        elif opcode == OP_SQRT:
            addr = self.registers[reg_b]
            self.data_memory[addr] = math.isqrt(self.data_memory[val_c])

    def run(self, code_memory: bytes) -> None:
        pc = INITIAL_PC
        code_len = len(code_memory)
        while pc < code_len:
            inst, pc = decode_instruction(code_memory, pc)
            self.execute_instruction(inst)

    def dump_csv(self, output_path: Path, start: int, end: int) -> None:
        with output_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["address", "value"])
            for addr in range(start, end):
                writer.writerow([addr, self.data_memory[addr]])


def parse_range(range_text: str) -> Tuple[int, int]:
    parts = range_text.split(":")
    if len(parts) != RANGE_PARTS:
        raise ValueError("Range must be in start:end format")
    return int(parts[0]), int(parts[1])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="UVM Variant 33 Interpreter")
    parser.add_argument("binary", type=Path, help="Input binary program")
    parser.add_argument("dump", type=Path, help="Output CSV memory dump")
    parser.add_argument("mem_range", type=str, help="Address range start:end")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    code_memory = args.binary.read_bytes()
    start, end = parse_range(args.mem_range)
    vm = UvmInterpreter()
    vm.run(code_memory)
    vm.dump_csv(args.dump, start, end)


if __name__ == "__main__":
    main()