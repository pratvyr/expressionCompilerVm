"""Lexer: source text -> tokens with line/col positions."""
from dataclasses import dataclass

from .errors import LexError

KEYWORDS = {"let", "fn", "return", "if", "else", "while", "true", "false"}
TWO_CHAR = {"==", "!=", "<=", ">=", "**"}
ONE_CHAR = set("+-*/%(){};,=<>!")


@dataclass
class Token:
    kind: str      # "num", "ident", keyword itself, operator/punct, "eof"
    value: object
    line: int
    col: int

    def __repr__(self):
        return f"Token({self.kind!r}, {self.value!r}, {self.line}:{self.col})"


def tokenize(source):
    tokens = []
    i, line, col = 0, 1, 1
    n = len(source)
    while i < n:
        ch = source[i]
        if ch in " \t\r":
            i += 1; col += 1; continue
        if ch == "\n":
            i += 1; line += 1; col = 1; continue
        if ch == "#":  # comment to end of line
            while i < n and source[i] != "\n":
                i += 1; col += 1
            continue
        start_col = col
        if ch.isdigit() or (ch == "." and i + 1 < n and source[i + 1].isdigit()):
            j = i
            seen_dot = False
            while j < n and (source[j].isdigit() or source[j] == "."):
                if source[j] == ".":
                    if seen_dot:
                        break
                    seen_dot = True
                j += 1
            text = source[i:j]
            value = float(text) if seen_dot else int(text)
            tokens.append(Token("num", value, line, start_col))
            col += j - i; i = j; continue
        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (source[j].isalnum() or source[j] == "_"):
                j += 1
            word = source[i:j]
            kind = word if word in KEYWORDS else "ident"
            tokens.append(Token(kind, word, line, start_col))
            col += j - i; i = j; continue
        two = source[i:i + 2]
        if two in TWO_CHAR:
            tokens.append(Token(two, two, line, start_col))
            i += 2; col += 2; continue
        if ch in ONE_CHAR:
            tokens.append(Token(ch, ch, line, start_col))
            i += 1; col += 1; continue
        raise LexError(f"unexpected character {ch!r}", line, col)
    tokens.append(Token("eof", None, line, col))
    return tokens
