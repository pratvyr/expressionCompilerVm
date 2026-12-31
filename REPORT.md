# Report — expression-compiler-vm (2026-12-30)

## Objective

Build a small language end to end — lexer, recursive-descent parser,
AST, bytecode compiler, stack VM — with variables, functions/recursion,
control flow, position-aware errors, a REPL/CLI, and tests.

## How it works

`src/lexer.py` tokenises with line/col tracking. `src/parser.py` is
recursive descent with explicit precedence levels (comparison, term,
factor, right-associative power, unary, call). `src/compiler.py` emits
`(opcode, arg)` instructions, backpatching jump targets for `if`/`while`
and compiling each function to its own code object; it can disassemble.
`src/vm.py` executes with per-call frames (stack + locals), shared
globals, builtins (`abs`/`min`/`max`/`print`), arithmetic type checks,
division-by-zero handling, and a step limit against infinite loops.

## Tests actually run

`python3 -m unittest discover -s tests` — **17 tests, OK** (run
2026-12-30). Covers token positions, comments, bad-character errors with
column, precedence shape, right-associative `**` (2**3**2 = 512),
missing-semicolon parse errors, duplicate parameters, arithmetic,
variables/assignment, if/else, while loops, recursive fib(10) = 55,
builtins, locals not clobbering globals, undefined variable /
division-by-zero / wrong-arity errors, disassembly, the example file
(summing fib(0)..fib(9) = 88), and CLI exit codes including 1 on a
parse error.

CLI verified manually: `examples/fib.lang` prints 88;
`-e "let x = 6; x * 7;"` prints 42; `--disassemble` shows the bytecode
in the README.

## Honest limitations

- No strings, collections, closures, or classes — deliberately small.
- No short-circuit `and`/`or` yet.
- Runtime errors don't carry source positions (lexer/parser errors do).
- No tail-call handling; deep recursion hits Python's own limits via
  frame list growth only as memory, but the step limit caps runaway code.

## Next steps

Add `and`/`or` with jump-based short-circuiting, string literals, and
source positions on instructions so runtime errors can point at a line.
