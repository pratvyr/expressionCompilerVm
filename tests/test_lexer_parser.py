import unittest
from src import ast_nodes as ast
from src.errors import LexError, ParseError
from src.lexer import tokenize
from src.parser import parse


class TestLexer(unittest.TestCase):
    def test_tokens_and_positions(self):
        toks = tokenize("let x = 12.5;\n x + 1;")
        self.assertEqual([t.kind for t in toks],
                         ["let", "ident", "=", "num", ";", "ident", "+", "num", ";", "eof"])
        self.assertEqual(toks[3].value, 12.5)
        self.assertEqual(toks[5].line, 2)

    def test_comments_and_two_char_ops(self):
        toks = tokenize("a ** 2 == 4; # check")
        self.assertEqual([t.kind for t in toks],
                         ["ident", "**", "num", "==", "num", ";", "eof"])

    def test_bad_character_reports_position(self):
        with self.assertRaises(LexError) as ctx:
            tokenize("1 + @;")
        self.assertIn("col 5", str(ctx.exception))


class TestParser(unittest.TestCase):
    def test_precedence_shape(self):
        stmt = parse("1 + 2 * 3;")[0]
        self.assertIsInstance(stmt, ast.ExprStmt)
        self.assertEqual(stmt.expr.op, "+")
        self.assertEqual(stmt.expr.right.op, "*")

    def test_power_is_right_associative(self):
        stmt = parse("2 ** 3 ** 2;")[0]
        self.assertEqual(stmt.expr.right.op, "**")

    def test_missing_semicolon_is_parse_error_with_position(self):
        with self.assertRaises(ParseError) as ctx:
            parse("let x = 1\nlet y = 2;")
        self.assertIsNotNone(ctx.exception.line)

    def test_duplicate_params_rejected(self):
        with self.assertRaises(ParseError):
            parse("fn f(a, a) { return a; }")


if __name__ == "__main__":
    unittest.main()
