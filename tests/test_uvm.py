import sys
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_DIR))

from assembler import assemble, format_bytes
from interpreter import UvmInterpreter

TESTS_DIR = Path(__file__).resolve().parent


class TestUvmVariant33(unittest.TestCase):
    def test_spec_bytes(self) -> None:
        source = (TESTS_DIR / "spec_test.asm").read_text(encoding="utf-8")
        _, chunks = assemble(source)
        formatted = [format_bytes(chunk) for chunk in chunks]
        expected = [
            "0x19, 0x1C, 0x14, 0x00",
            "0x8B, 0x89, 0x26, 0x00, 0x00",
            "0x07, 0x5B",
            "0x80, 0x2B, 0x1D, 0x00, 0x00",
        ]
        self.assertEqual(formatted, expected)

    def test_copy_array(self) -> None:
        source = (TESTS_DIR / "copy_array.asm").read_text(encoding="utf-8")
        _, chunks = assemble(source)
        vm = UvmInterpreter()
        vm.run(b"".join(chunks))
        self.assertEqual(vm.data_memory[10:13], [10, 20, 30])

    def test_vector_sqrt(self) -> None:
        source = (TESTS_DIR / "vector_sqrt.asm").read_text(encoding="utf-8")
        _, chunks = assemble(source)
        vm = UvmInterpreter()
        vm.run(b"".join(chunks))
        self.assertEqual(vm.data_memory[0:10], list(range(10)))


if __name__ == "__main__":
    unittest.main()