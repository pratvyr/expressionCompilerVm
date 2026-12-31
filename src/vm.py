"""Stack VM. Each call frame has its own stack + locals; globals are
shared so functions can recurse and call each other."""
from dataclasses import dataclass, field

from .compiler import Code, compile_source
from .errors import VMError

BUILTINS = {
    "abs": abs,
    "min": min,
    "max": max,
    "print": lambda *a: print(*a),
}


@dataclass
class Function:
    code: Code


@dataclass
class Frame:
    code: Code
    ip: int = 0
    stack: list = field(default_factory=list)
    locals: dict = field(default_factory=dict)


class VM:
    def __init__(self, max_steps=1_000_000):
        self.globals = dict(BUILTINS)
        self.max_steps = max_steps
        self.last_value = None

    def run_source(self, source):
        return self.run(compile_source(source))

    def run(self, code):
        frames = [Frame(code)]
        steps = 0
        while frames:
            frame = frames[-1]
            if frame.ip >= len(frame.code.instructions):
                frames.pop()
                self._push_result(frames, None)
                continue
            op, arg = frame.code.instructions[frame.ip]
            frame.ip += 1
            steps += 1
            if steps > self.max_steps:
                raise VMError("step limit exceeded (infinite loop?)")
            stack = frame.stack
            if op == "LOAD_CONST":
                stack.append(arg)
            elif op == "LOAD_VAR":
                if arg in frame.locals:
                    stack.append(frame.locals[arg])
                elif arg in self.globals:
                    stack.append(self.globals[arg])
                else:
                    raise VMError(f"undefined variable {arg!r}")
            elif op == "STORE_VAR":
                value = stack.pop()
                # At top level everything is global; inside a function,
                # assignment goes to locals (params already live there).
                if len(frames) == 1:
                    self.globals[arg] = value
                else:
                    frame.locals[arg] = value
                self.last_value = value
            elif op == "POP":
                self.last_value = stack.pop()
            elif op in ("ADD", "SUB", "MUL", "DIV", "MOD", "POW",
                        "EQ", "NE", "LT", "LE", "GT", "GE"):
                right, left = stack.pop(), stack.pop()
                stack.append(self._binary(op, left, right))
            elif op == "NEG":
                stack.append(-self._number(stack.pop(), "unary -"))
            elif op == "NOT":
                stack.append(not stack.pop())
            elif op == "JUMP":
                frame.ip = arg
            elif op == "JUMP_IF_FALSE":
                if not stack.pop():
                    frame.ip = arg
            elif op == "MAKE_FUNCTION":
                stack.append(Function(arg))
            elif op == "CALL":
                args = [stack.pop() for _ in range(arg)][::-1]
                callee = stack.pop()
                if isinstance(callee, Function):
                    params = callee.code.params
                    if len(args) != len(params):
                        raise VMError(
                            f"{callee.code.name} expects {len(params)} "
                            f"argument(s), got {len(args)}")
                    frames.append(Frame(callee.code,
                                        locals=dict(zip(params, args))))
                elif callable(callee):
                    stack.append(callee(*args))
                else:
                    raise VMError(f"{callee!r} is not callable")
            elif op == "RETURN":
                value = stack.pop() if stack else None
                frames.pop()
                if frames:
                    frames[-1].stack.append(value)
                else:
                    return value
            else:
                raise VMError(f"unknown opcode {op}")
        return None

    def _push_result(self, frames, value):
        if frames:
            frames[-1].stack.append(value)

    @staticmethod
    def _number(value, what):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise VMError(f"{what} needs a number, got {value!r}")
        return value

    def _binary(self, op, left, right):
        if op == "EQ":
            return left == right
        if op == "NE":
            return left != right
        left = self._number(left, "arithmetic")
        right = self._number(right, "arithmetic")
        try:
            return {
                "ADD": lambda: left + right, "SUB": lambda: left - right,
                "MUL": lambda: left * right, "DIV": lambda: left / right,
                "MOD": lambda: left % right, "POW": lambda: left ** right,
                "LT": lambda: left < right, "LE": lambda: left <= right,
                "GT": lambda: left > right, "GE": lambda: left >= right,
            }[op]()
        except ZeroDivisionError:
            raise VMError("division by zero") from None


def evaluate(source):
    """Run source, return the last expression/assignment value.

    Bare expressions end with POP, which records last_value, so
    evaluate("1 + 2;") == 3. Handy for the REPL and tests.
    """
    vm = VM()
    vm.run_source(source)
    return vm.last_value
