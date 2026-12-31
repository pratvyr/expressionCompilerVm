"""CLI / REPL.

  python -m src.cli -e "let x = 6; x * 7;"
  python -m src.cli examples/fib.lang
  python -m src.cli --disassemble -e "1 + 2 * 3;"
  python -m src.cli            (REPL; Ctrl-D to exit)
"""
import argparse
import sys

from .compiler import compile_source
from .errors import LangError
from .vm import VM


def repl():
    vm = VM()
    print("expression-compiler-vm REPL. One statement per line, Ctrl-D to exit.")
    while True:
        try:
            line = input(">>> ")
        except EOFError:
            print()
            return 0
        if not line.strip():
            continue
        if not line.rstrip().endswith((";", "}")):
            line += ";"
        try:
            vm.run_source(line)
            if vm.last_value is not None:
                print(vm.last_value)
        except LangError as e:
            print(f"error: {e}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Expression compiler + stack VM")
    parser.add_argument("file", nargs="?", help="source file to run")
    parser.add_argument("-e", "--expr", help="source code to run")
    parser.add_argument("--disassemble", action="store_true",
                        help="print bytecode instead of running")
    args = parser.parse_args(argv)

    if args.file:
        with open(args.file) as f:
            source = f.read()
    elif args.expr is not None:
        source = args.expr
    else:
        return repl()

    try:
        if args.disassemble:
            print(compile_source(source).disassemble())
            return 0
        vm = VM()
        vm.run_source(source)
        if vm.last_value is not None:
            print(vm.last_value)
        return 0
    except LangError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
