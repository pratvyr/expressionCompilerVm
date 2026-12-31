"""Recursive-descent parser.

Precedence, loosest to tightest:
  comparison (== != < <= > >=)  -- non-associative-ish, left assoc here
  term       (+ -)
  factor     (* / %)
  power      (**)               -- right associative
  unary      (-x, !x)
  call / primary
"""
from . import ast_nodes as ast
from .errors import ParseError
from .lexer import tokenize


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    @property
    def current(self):
        return self.tokens[self.pos]

    def advance(self):
        tok = self.current
        if tok.kind != "eof":
            self.pos += 1
        return tok

    def match(self, *kinds):
        if self.current.kind in kinds:
            return self.advance()
        return None

    def expect(self, kind, what=None):
        if self.current.kind != kind:
            tok = self.current
            raise ParseError(
                f"expected {what or repr(kind)}, got {tok.kind!r} ({tok.value!r})",
                tok.line, tok.col)
        return self.advance()

    # -- statements ----------------------------------------------------
    def parse_program(self):
        stmts = []
        while self.current.kind != "eof":
            stmts.append(self.parse_statement())
        return stmts

    def parse_block(self):
        self.expect("{")
        stmts = []
        while self.current.kind not in ("}", "eof"):
            stmts.append(self.parse_statement())
        self.expect("}")
        return stmts

    def parse_statement(self):
        tok = self.current
        if tok.kind == "let":
            self.advance()
            name = self.expect("ident", "variable name")
            self.expect("=")
            value = self.parse_expression()
            self.expect(";", "';' after let statement")
            return ast.Let(tok.line, tok.col, name.value, value)
        if tok.kind == "fn":
            return self.parse_func_def()
        if tok.kind == "return":
            self.advance()
            value = None
            if self.current.kind != ";":
                value = self.parse_expression()
            self.expect(";", "';' after return")
            return ast.Return(tok.line, tok.col, value)
        if tok.kind == "if":
            self.advance()
            self.expect("(")
            cond = self.parse_expression()
            self.expect(")")
            then = self.parse_block()
            otherwise = []
            if self.match("else"):
                otherwise = self.parse_block()
            return ast.If(tok.line, tok.col, cond, then, otherwise)
        if tok.kind == "while":
            self.advance()
            self.expect("(")
            cond = self.parse_expression()
            self.expect(")")
            body = self.parse_block()
            return ast.While(tok.line, tok.col, cond, body)
        if tok.kind == "ident" and self.tokens[self.pos + 1].kind == "=":
            name = self.advance()
            self.advance()  # =
            value = self.parse_expression()
            self.expect(";", "';' after assignment")
            return ast.Assign(name.line, name.col, name.value, value)
        expr = self.parse_expression()
        self.expect(";", "';' after expression")
        return ast.ExprStmt(expr.line, expr.col, expr)

    def parse_func_def(self):
        tok = self.expect("fn")
        name = self.expect("ident", "function name")
        self.expect("(")
        params = []
        if self.current.kind != ")":
            params.append(self.expect("ident", "parameter name").value)
            while self.match(","):
                params.append(self.expect("ident", "parameter name").value)
        self.expect(")")
        if len(set(params)) != len(params):
            raise ParseError(f"duplicate parameter in fn {name.value}", tok.line, tok.col)
        body = self.parse_block()
        return ast.FuncDef(tok.line, tok.col, name.value, params, body)

    # -- expressions ---------------------------------------------------
    def parse_expression(self):
        return self.parse_comparison()

    def _binary_level(self, parse_operand, ops):
        left = parse_operand()
        while self.current.kind in ops:
            op = self.advance()
            right = parse_operand()
            left = ast.Binary(op.line, op.col, op.kind, left, right)
        return left

    def parse_comparison(self):
        return self._binary_level(self.parse_term, ("==", "!=", "<", "<=", ">", ">="))

    def parse_term(self):
        return self._binary_level(self.parse_factor, ("+", "-"))

    def parse_factor(self):
        return self._binary_level(self.parse_power, ("*", "/", "%"))

    def parse_power(self):
        left = self.parse_unary()
        if self.current.kind == "**":
            op = self.advance()
            right = self.parse_power()  # right associative
            return ast.Binary(op.line, op.col, "**", left, right)
        return left

    def parse_unary(self):
        tok = self.current
        if tok.kind in ("-", "!"):
            self.advance()
            return ast.Unary(tok.line, tok.col, tok.kind, self.parse_unary())
        return self.parse_call()

    def parse_call(self):
        expr = self.parse_primary()
        while self.current.kind == "(":
            tok = self.advance()
            args = []
            if self.current.kind != ")":
                args.append(self.parse_expression())
                while self.match(","):
                    args.append(self.parse_expression())
            self.expect(")")
            expr = ast.Call(tok.line, tok.col, expr, args)
        return expr

    def parse_primary(self):
        tok = self.current
        if tok.kind == "num":
            self.advance()
            return ast.Number(tok.line, tok.col, tok.value)
        if tok.kind in ("true", "false"):
            self.advance()
            return ast.Bool(tok.line, tok.col, tok.kind == "true")
        if tok.kind == "ident":
            self.advance()
            return ast.Var(tok.line, tok.col, tok.value)
        if tok.kind == "(":
            self.advance()
            expr = self.parse_expression()
            self.expect(")", "')' after expression")
            return expr
        raise ParseError(f"expected an expression, got {tok.kind!r}", tok.line, tok.col)


def parse(source):
    return Parser(tokenize(source)).parse_program()
