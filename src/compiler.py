"""AST -> bytecode. Instructions are (opcode, arg) tuples.

Jump targets are patched after the target address is known, the usual
backpatching trick. Functions compile to their own Code object.
"""
from dataclasses import dataclass, field

from . import ast_nodes as ast
from .errors import ParseError

BINARY_OPS = {
    "+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD", "**": "POW",
    "==": "EQ", "!=": "NE", "<": "LT", "<=": "LE", ">": "GT", ">=": "GE",
}


@dataclass
class Code:
    name: str = "<main>"
    params: list = field(default_factory=list)
    instructions: list = field(default_factory=list)

    def disassemble(self):
        lines = [f"== {self.name}({', '.join(self.params)}) =="]
        for i, (op, arg) in enumerate(self.instructions):
            lines.append(f"{i:4d} {op:16s} {'' if arg is None else repr(arg)}")
        return "\n".join(lines)


class Compiler:
    def __init__(self):
        self.code = Code()

    def emit(self, op, arg=None):
        self.code.instructions.append((op, arg))
        return len(self.code.instructions) - 1

    def patch(self, index, target):
        op, _ = self.code.instructions[index]
        self.code.instructions[index] = (op, target)

    def compile_program(self, stmts):
        for stmt in stmts:
            self.compile_stmt(stmt)
        self.emit("LOAD_CONST", None)
        self.emit("RETURN")
        return self.code

    def compile_block(self, stmts):
        for stmt in stmts:
            self.compile_stmt(stmt)

    def compile_stmt(self, stmt):
        if isinstance(stmt, ast.Let):
            self.compile_expr(stmt.value)
            self.emit("STORE_VAR", stmt.name)
        elif isinstance(stmt, ast.Assign):
            self.compile_expr(stmt.value)
            self.emit("STORE_VAR", stmt.name)
        elif isinstance(stmt, ast.ExprStmt):
            self.compile_expr(stmt.expr)
            self.emit("POP")
        elif isinstance(stmt, ast.Return):
            if stmt.value is None:
                self.emit("LOAD_CONST", None)
            else:
                self.compile_expr(stmt.value)
            self.emit("RETURN")
        elif isinstance(stmt, ast.If):
            self.compile_expr(stmt.condition)
            jump_false = self.emit("JUMP_IF_FALSE", None)
            self.compile_block(stmt.then_branch)
            if stmt.else_branch:
                jump_end = self.emit("JUMP", None)
                self.patch(jump_false, len(self.code.instructions))
                self.compile_block(stmt.else_branch)
                self.patch(jump_end, len(self.code.instructions))
            else:
                self.patch(jump_false, len(self.code.instructions))
        elif isinstance(stmt, ast.While):
            start = len(self.code.instructions)
            self.compile_expr(stmt.condition)
            jump_false = self.emit("JUMP_IF_FALSE", None)
            self.compile_block(stmt.body)
            self.emit("JUMP", start)
            self.patch(jump_false, len(self.code.instructions))
        elif isinstance(stmt, ast.FuncDef):
            sub = Compiler()
            sub.code = Code(name=stmt.name, params=list(stmt.params))
            sub.compile_block(stmt.body)
            sub.emit("LOAD_CONST", None)
            sub.emit("RETURN")
            self.emit("MAKE_FUNCTION", sub.code)
            self.emit("STORE_VAR", stmt.name)
        else:
            raise ParseError(f"cannot compile {type(stmt).__name__}",
                             stmt.line, stmt.col)

    def compile_expr(self, expr):
        if isinstance(expr, (ast.Number, ast.Bool)):
            self.emit("LOAD_CONST", expr.value)
        elif isinstance(expr, ast.Var):
            self.emit("LOAD_VAR", expr.name)
        elif isinstance(expr, ast.Unary):
            self.compile_expr(expr.operand)
            self.emit("NEG" if expr.op == "-" else "NOT")
        elif isinstance(expr, ast.Binary):
            self.compile_expr(expr.left)
            self.compile_expr(expr.right)
            self.emit(BINARY_OPS[expr.op])
        elif isinstance(expr, ast.Call):
            self.compile_expr(expr.callee)
            for arg in expr.args:
                self.compile_expr(arg)
            self.emit("CALL", len(expr.args))
        else:
            raise ParseError(f"cannot compile {type(expr).__name__}",
                             expr.line, expr.col)


def compile_source(source):
    from .parser import parse
    return Compiler().compile_program(parse(source))
