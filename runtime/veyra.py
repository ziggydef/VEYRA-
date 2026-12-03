#!/usr/bin/env python3
"""VEYRA reference interpreter — small, readable, intentionally restricted."""

from __future__ import annotations

import ast
import pathlib
import re
import sys
import traceback
from dataclasses import dataclass
from typing import Any


class VeyraError(Exception):
    """A user-facing language error."""


@dataclass
class ReturnSignal:
    value: Any


class VeyraFunction:
    def __init__(self, node: ast.FunctionDef, closure: dict[str, Any], interpreter: "Interpreter"):
        self.node = node
        self.closure = closure.copy()
        self.interpreter = interpreter

    def call(self, args: list[Any]) -> Any:
        names = [arg.arg for arg in self.node.args.args]
        if len(args) != len(names):
            raise VeyraError(f"{self.node.name} expects {len(names)} argument(s), got {len(args)}")
        local = self.closure.copy()
        local.update(zip(names, args))
        result = self.interpreter.execute_block(self.node.body, local)
        return result.value if isinstance(result, ReturnSignal) else None


def normalize_source(source: str) -> str:
    """Translate VEYRA literals outside strings and comments."""
    lines = source.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    result = []
    literals = {"true": "True", "false": "False", "null": "None"}
    for line in lines:
        out = []
        i = 0
        quote = None
        escaped = False
        while i < len(line):
            ch = line[i]
            if quote:
                out.append(ch)
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == quote:
                    quote = None
                i += 1
                continue
            if ch in ("'", '"'):
                quote = ch
                out.append(ch)
                i += 1
                continue
            if ch == "#":
                out.append(line[i:])
                break
            if ch.isalpha() or ch == "_":
                j = i + 1
                while j < len(line) and (line[j].isalnum() or line[j] == "_"):
                    j += 1
                word = line[i:j]
                out.append(literals.get(word, word))
                i = j
                continue
            out.append(ch)
            i += 1
        result.append("".join(out))
    return "\n".join(result)


class Interpreter:
    def __init__(self) -> None:
        self.globals: dict[str, Any] = {
            "true": True,
            "false": False,
            "null": None,
        }
        self.safe_builtins = {
            "print": print,
            "len": len,
            "str": str,
            "number": self.to_number,
            "range": range,
            "min": min,
            "max": max,
            "abs": abs,
            "round": round,
        }

    @staticmethod
    def to_number(value: Any) -> float | int:
        try:
            return float(value) if "." in str(value) else int(value)
        except (ValueError, TypeError):
            raise VeyraError(f"Cannot convert {value!r} to a number") from None

    def run(self, source: str, filename: str = "<memory>") -> Any:
        # Keep the first language version easy to learn: Python-shaped blocks,
        # but with VEYRA words and a restricted evaluator.
        normalized = normalize_source(source)
        normalized = re.sub(r"(?m)^(\s*)fn\s+", r"\1def ", normalized)
        try:
            tree = ast.parse(normalized, filename=filename, mode="exec")
        except SyntaxError as exc:
            line = exc.lineno or 1
            raise VeyraError(f"{filename}:{line}: {exc.msg}") from None
        return self.execute_block(tree.body, self.globals)

    def execute_block(self, statements: list[ast.stmt], env: dict[str, Any]) -> Any:
        for statement in statements:
            result = self.execute_statement(statement, env)
            if isinstance(result, ReturnSignal):
                return result
        return None

    def execute_statement(self, node: ast.stmt, env: dict[str, Any]) -> Any:
        if isinstance(node, ast.Assign):
            value = self.evaluate(node.value, env)
            for target in node.targets:
                if not isinstance(target, ast.Name):
                    raise VeyraError("Assignment target must be a variable name")
                env[target.id] = value
            return None
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            env[node.target.id] = self.evaluate(node.value, env) if node.value else None
            return None
        if isinstance(node, ast.Expr):
            return self.evaluate(node.value, env)
        if isinstance(node, ast.If):
            branch = node.body if self.evaluate(node.test, env) else node.orelse
            return self.execute_block(branch, env)
        if isinstance(node, ast.While):
            steps = 0
            while self.evaluate(node.test, env):
                steps += 1
                if steps > 100000:
                    raise VeyraError("Loop stopped after 100000 steps (possible infinite loop)")
                result = self.execute_block(node.body, env)
                if isinstance(result, ReturnSignal):
                    return result
            return None
        if isinstance(node, ast.For):
            iterable = self.evaluate(node.iter, env)
            if not isinstance(node.target, ast.Name):
                raise VeyraError("Loop variable must be a name")
            for item in iterable:
                env[node.target.id] = item
                result = self.execute_block(node.body, env)
                if isinstance(result, ReturnSignal):
                    return result
            return None
        if isinstance(node, ast.FunctionDef):
            env[node.name] = VeyraFunction(node, env, self)
            return None
        if isinstance(node, ast.Return):
            return ReturnSignal(self.evaluate(node.value, env) if node.value else None)
        if isinstance(node, ast.Pass):
            return None
        raise VeyraError(f"Unsupported statement: {type(node).__name__}")

    def evaluate(self, node: ast.expr, env: dict[str, Any]) -> Any:
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            if node.id in env:
                return env[node.id]
            if node.id in self.safe_builtins:
                return self.safe_builtins[node.id]
            raise VeyraError(f"I don't know a name called '{node.id}'. Create it first or check the spelling.")
        if isinstance(node, ast.List):
            return [self.evaluate(item, env) for item in node.elts]
        if isinstance(node, ast.Tuple):
            return tuple(self.evaluate(item, env) for item in node.elts)
        if isinstance(node, ast.UnaryOp):
            value = self.evaluate(node.operand, env)
            if isinstance(node.op, ast.USub):
                return -value
            if isinstance(node.op, ast.UAdd):
                return +value
            if isinstance(node.op, ast.Not):
                return not value
        if isinstance(node, ast.BinOp):
            left, right = self.evaluate(node.left, env), self.evaluate(node.right, env)
            operations = {
                ast.Add: lambda: left + right,
                ast.Sub: lambda: left - right,
                ast.Mult: lambda: left * right,
                ast.Div: lambda: left / right,
                ast.FloorDiv: lambda: left // right,
                ast.Mod: lambda: left % right,
                ast.Pow: lambda: left ** right,
            }
            for op_type, action in operations.items():
                if isinstance(node.op, op_type):
                    try:
                        return action()
                    except (TypeError, ValueError, ZeroDivisionError, OverflowError) as exc:
                        raise VeyraError(str(exc)) from None
        if isinstance(node, ast.Compare):
            left = self.evaluate(node.left, env)
            for op, comparator in zip(node.ops, node.comparators):
                right = self.evaluate(comparator, env)
                checks = {
                    ast.Eq: lambda: left == right,
                    ast.NotEq: lambda: left != right,
                    ast.Lt: lambda: left < right,
                    ast.LtE: lambda: left <= right,
                    ast.Gt: lambda: left > right,
                    ast.GtE: lambda: left >= right,
                    ast.In: lambda: left in right,
                    ast.NotIn: lambda: left not in right,
                }
                check = next((fn for typ, fn in checks.items() if isinstance(op, typ)), None)
                if check is None or not check():
                    return False
                left = right
            return True
        if isinstance(node, ast.BoolOp):
            values = [self.evaluate(item, env) for item in node.values]
            return all(values) if isinstance(node.op, ast.And) else any(values)
        if isinstance(node, ast.Call):
            function = self.evaluate(node.func, env)
            args = [self.evaluate(arg, env) for arg in node.args]
            if isinstance(function, VeyraFunction):
                return function.call(args)
            if function in self.safe_builtins.values():
                return function(*args)
            raise VeyraError("Only VEYRA functions and approved built-ins can be called")
        if isinstance(node, ast.Subscript):
            value = self.evaluate(node.value, env)
            index = self.evaluate(node.slice, env)
            try:
                return value[index]
            except (IndexError, KeyError, TypeError) as exc:
                raise VeyraError(str(exc)) from None
        if isinstance(node, ast.IfExp):
            return self.evaluate(node.body if self.evaluate(node.test, env) else node.orelse, env)
        raise VeyraError(f"Unsupported expression: {type(node).__name__}")


def run_file(path: pathlib.Path) -> int:
    try:
        source = path.read_text(encoding="utf-8")
        Interpreter().run(source, str(path))
        return 0
    except VeyraError as exc:
        print(f"VEYRA error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"VEYRA runtime error: {exc}", file=sys.stderr)
        return 1


def repl() -> int:
    interpreter = Interpreter()
    print("VEYRA interactive console — type :help or :quit")
    while True:
        try:
            line = input("vy> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if line.strip() in (":quit", ":exit"):
            return 0
        if line.strip() == ":help":
            print("Enter a VEYRA statement or expression. Commands: :help, :quit")
            continue
        if not line.strip():
            continue
        try:
            interpreter.run(line, "<console>")
        except VeyraError as exc:
            print(f"Error: {exc}")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        return repl()
    if args[0] in ("-h", "--help"):
        print("Usage: python runtime/veyra.py [file.vy]")
        return 0
    path = pathlib.Path(args[0])
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        return 2
    return run_file(path)


if __name__ == "__main__":
    raise SystemExit(main())
