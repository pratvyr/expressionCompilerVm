# expression-compiler-vm

A tiny programming language built the proper way: lexer → recursive-descent
parser → AST → bytecode compiler → stack VM. I wanted to actually
understand how interpreters work instead of just reading about them, and
compiling to bytecode (instead of walking the AST) was the interesting part.

The language has numbers, booleans, `let`/assignment, `if`/`else`,
`while`, functions with recursion, comparisons, `**` (right-associative),
comments with `#`, and builtins `abs`/`min`/`max`/`print`.

## How it works

- `src/lexer.py` — tokens with line/col; errors point at the character.
- `src/parser.py` — recursive descent, one method per precedence level:
  comparison → term → factor → power → unary → call → primary.
- `src/ast_nodes.py` — dataclass AST nodes carrying positions.
- `src/compiler.py` — AST → `(opcode, arg)` bytecode; jump targets are
  backpatched; functions compile to their own code object. Has a
  disassembler, which is half the fun.
- `src/vm.py` — stack VM with call frames (own stack + locals per call,
  shared globals so recursion works), a step limit so infinite loops
  error out instead of hanging, and type checks on arithmetic.
- `src/cli.py` — run a file, run `-e` code, `--disassemble`, or a REPL.

## Run it

Python 3.10+, standard library only.

```bash
python -m src.cli examples/fib.lang
python -m src.cli -e "let x = 6; x * 7;"
python -m src.cli --disassemble -e "let x = 6; x * 7;"
python -m src.cli            # REPL
python -m unittest discover -s tests
```

Sample output (real runs):

```
$ python -m src.cli examples/fib.lang
88
$ python -m src.cli --disassemble -e "let x = 6; x * 7;"
== <main>() ==
   0 LOAD_CONST       6
   1 STORE_VAR        'x'
   2 LOAD_VAR         'x'
   3 LOAD_CONST       7
   4 MUL
   5 POP
   6 LOAD_CONST
   7 RETURN
```

(`fib.lang` sums fib(0)..fib(9) with a while loop calling a recursive
function — that's the 88.)

## Limitations

- No strings, lists, or closures; functions see globals + their locals.
- Assignment inside a function always creates a local (no `global`).
- Error positions are good in lexer/parser, weaker at runtime.
