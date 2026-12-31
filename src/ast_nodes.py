"""AST nodes. Plain dataclasses; line/col kept for error messages."""
from dataclasses import dataclass, field


@dataclass
class Node:
    line: int = 0
    col: int = 0


@dataclass
class Number(Node):
    value: float | int = 0


@dataclass
class Bool(Node):
    value: bool = False


@dataclass
class Var(Node):
    name: str = ""


@dataclass
class Unary(Node):
    op: str = ""
    operand: object = None


@dataclass
class Binary(Node):
    op: str = ""
    left: object = None
    right: object = None


@dataclass
class Call(Node):
    callee: object = None
    args: list = field(default_factory=list)


@dataclass
class Let(Node):
    name: str = ""
    value: object = None


@dataclass
class Assign(Node):
    name: str = ""
    value: object = None


@dataclass
class ExprStmt(Node):
    expr: object = None


@dataclass
class If(Node):
    condition: object = None
    then_branch: list = field(default_factory=list)
    else_branch: list = field(default_factory=list)


@dataclass
class While(Node):
    condition: object = None
    body: list = field(default_factory=list)


@dataclass
class FuncDef(Node):
    name: str = ""
    params: list = field(default_factory=list)
    body: list = field(default_factory=list)


@dataclass
class Return(Node):
    value: object = None
