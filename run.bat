@echo off
python -m unittest discover -s tests
python src/assembler.py tests/vector_sqrt.asm output.bin --test
python src/interpreter.py output.bin dump.csv 0:15