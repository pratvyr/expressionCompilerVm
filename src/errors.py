"""Errors carry a source position so messages point at the problem."""


class LangError(Exception):
    def __init__(self, message, line=None, col=None):
        self.line = line
        self.col = col
        where = f" (line {line}, col {col})" if line is not None else ""
        super().__init__(message + where)


class LexError(LangError):
    pass


class ParseError(LangError):
    pass


class VMError(LangError):
    pass
