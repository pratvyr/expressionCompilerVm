import unittest
from src.cli import main
from src.compiler import compile_source
from src.errors import VMError
from src.vm import VM, evaluate


class TestVM(unittest.TestCase):
    def test_arithmetic_and_precedence(self):
        self.assertEqual(evaluate("1 + 2 * 3;"), 7)
        self.assertEqual(evaluate("(1 + 2) * 3;"), 9)
        self.assertEqual(evaluate("2 ** 3 ** 2;"), 512)
        self.assertEqual(evaluate("10 % 3;"), 1)
        self.assertEqual(evaluate("-5 + 3;"), -2)

    def test_variables_and_assignment(self):
        self.assertEqual(evaluate("let x = 6; x = x * 7; x;"), 42)

    def test_comparisons_and_if_else(self):
        src = "let x = 0; if (3 > 2) { x = 1; } else { x = 2; } x;"
        self.assertEqual(evaluate(src), 1)
        self.assertEqual(evaluate("3 == 3;"), True)
        self.assertEqual(evaluate("!false;"), True)

    def test_while_loop(self):
        src = "let i = 1; let s = 0; while (i <= 5) { s = s + i; i = i + 1; } s;"
        self.assertEqual(evaluate(src), 15)

    def test_function_and_recursion(self):
        src = ("fn fib(n) { if (n < 2) { return n; } "
               "return fib(n - 1) + fib(n - 2); } fib(10);")
        self.assertEqual(evaluate(src), 55)

    def test_builtins(self):
        self.assertEqual(evaluate("max(3, 9, 4);"), 9)
        self.assertEqual(evaluate("abs(0 - 5);"), 5)

    def test_locals_do_not_clobber_globals(self):
        src = "let x = 1; fn f(x) { return x + 1; } let y = f(10); x + y;"
        self.assertEqual(evaluate(src), 12)

    def test_errors(self):
        with self.assertRaises(VMError):
            evaluate("nope + 1;")
        with self.assertRaises(VMError):
            evaluate("1 / 0;")
        with self.assertRaises(VMError):
            evaluate("fn f(a) { return a; } f(1, 2);")

    def test_disassembly_mentions_opcodes(self):
        text = compile_source("1 + 2;").disassemble()
        self.assertIn("LOAD_CONST", text)
        self.assertIn("ADD", text)

    def test_example_file_and_cli(self):
        vm = VM()
        vm.run_source(open("examples/fib.lang").read())
        self.assertEqual(vm.last_value, 88)  # fib(0)+...+fib(9)
        self.assertEqual(main(["-e", "6 * 7;"]), 0)
        self.assertEqual(main(["--disassemble", "-e", "1 + 2;"]), 0)
        self.assertEqual(main(["-e", "1 +;"]), 1)


if __name__ == "__main__":
    unittest.main()
