"""Extended standard library and Python interoperability for VEYRA.

VEYRA keeps its own syntax and evaluator. Python blocks provide an explicit
interop escape hatch to the Python runtime and any modules installed there.
"""
from __future__ import annotations

import ast
import math
import pathlib
import random
import re
import textwrap
import time
from typing import Any

from veyra import Interpreter, VeyraError

_COMPOUND = re.compile(r"^(\\s*)(?:let\\s+)?([A-Za-z_][A-Za-z0-9_]*)\\s*(\\+=|-=|\\*=|/=|%=)\\s*(.+?)\\s*$")
_INCREMENT = re.compile(r"^(\\s*)(?:let\\s+)?([A-Za-z_][A-Za-z0-9_]*)\\s*(\\+\\+|--)\\s*$")
_FOR = re.compile(r"^(\\s*)for\\s+([A-Za-z_][A-Za-z0-9_]*)\\s+in\\s+(.+?)\\s*$")
_CALL = re.compile(r"^(\\s*)([A-Za-z_][A-Za-z0-9_]*\\s*\\(.*\\))\\s*$")
_USE = re.compile(r"^\\s*use\\s+([A-Za-z_][A-Za-z0-9_.]*)(?:\\s+as\\s+([A-Za-z_][A-Za-z0-9_]*))?\\s*$")
_FROM = re.compile(r"^\\s*from\\s+([A-Za-z_][A-Za-z0-9_.]*)\\s+import\\s+([A-Za-z_][A-Za-z0-9_]*(?:\\s*,\\s*[A-Za-z_][A-Za-z0-9_]*)*)\\s*$")


def _python_exec(source: str, namespace: dict[str, Any]) -> None:
    """Execute a Python interop block in the VEYRA global namespace."""
    try:
        exec(compile(str(source), "<veyra-python>", "exec"), namespace, namespace)
    except Exception as exc:
        raise VeyraError(f"Python interop: {type(exc).__name__}: {exc}") from None


def _python_eval(source: str, namespace: dict[str, Any]) -> Any:
    try:
        return eval(compile(str(source), "<veyra-python-expression>", "eval"), namespace, namespace)
    except Exception as exc:
        raise VeyraError(f"Python expression: {type(exc).__name__}: {exc}") from None


def _append(items: list, value: Any) -> list:
    items.append(value)
    return items


def _remove(items: list, value: Any) -> list:
    try:
        items.remove(value)
    except ValueError:
        raise VeyraError(f"value {value!r} is not in list") from None
    return items


def _pop(items: list, index: int = -1) -> Any:
    try:
        return items.pop(index)
    except (IndexError, TypeError):
        raise VeyraError("pop index is outside the list") from None


def _safe_sorted(items: Any, reverse: bool = False) -> list:
    try:
        return sorted(items, reverse=reverse)
    except TypeError as exc:
        raise VeyraError(str(exc)) from None


def _reversed(items: Any) -> list:
    try:
        return list(reversed(items))
    except TypeError:
        raise VeyraError("reverse expects an iterable") from None


def _join(separator: str, items: Any) -> str:
    return str(separator).join(str(item) for item in items)


def _split(value: str, separator: str | None = None) -> list[str]:
    return str(value).split(separator)


def _write_file(path: str, content: Any) -> str:
    try:
        target = pathlib.Path(str(path))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(str(content), encoding="utf-8")
        return str(target)
    except OSError as exc:
        raise VeyraError(f"write_file: {exc}") from None


def _read_file(path: str) -> str:
    try:
        return pathlib.Path(str(path)).read_text(encoding="utf-8")
    except OSError as exc:
        raise VeyraError(f"read_file: {exc}") from None


def _list_files(path: str = ".") -> list[str]:
    try:
        return sorted(item.name for item in pathlib.Path(str(path)).iterdir())
    except OSError as exc:
        raise VeyraError(f"list_files: {exc}") from None


class VeyraPlusInterpreter(Interpreter):
    """Interpreter used by VEYRA Studio and the extended command-line runtime."""

    def __init__(self) -> None:
        super().__init__()
        self.globals.update({
            "range": self.make_range,
            "append": _append,
            "remove": _remove,
            "pop": _pop,
            "sorted": _safe_sorted,
            "reversed": _reversed,
            "join": _join,
            "split": _split,
            "contains": lambda container, value: value in container,
            "index_of": lambda container, value: container.index(value),
            "enumerate": enumerate,
            "zip": zip,
            "map": map,
            "filter": filter,
            "sum": sum,
            "all": all,
            "any": any,
            "min": min,
            "max": max,
            "abs": abs,
            "round": round,
            "pow": pow,
            "divmod": divmod,
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "floor": math.floor,
            "ceil": math.ceil,
            "log": math.log,
            "log10": math.log10,
            "pi": math.pi,
            "e": math.e,
            "random": random.random,
            "random_int": random.randint,
            "choice": random.choice,
            "shuffle": random.shuffle,
            "clock": time.time,
            "sleep": time.sleep,
            "read_file": _read_file,
            "write_file": _write_file,
            "file_exists": lambda path: pathlib.Path(str(path)).exists(),
            "make_dir": lambda path: pathlib.Path(str(path)).mkdir(parents=True, exist_ok=True),
            "list_files": _list_files,
            "type_of": lambda value: type(value).__name__,
            "repr": repr,
            "ord": ord,
            "chr": chr,
            "hex": hex,
            "binary": bin,
            "python_eval": lambda source: _python_eval(source, self.globals),
        })
        self.globals["python_exec"] = lambda source: _python_exec(source, self.globals)

    @staticmethod
    def _normalize(source: str) -> str:
        lines = source.splitlines()
        normalized: list[str] = []
        index = 0
        while index < len(lines):
            line = lines[index]
            stripped = line.strip()
            indent = line[:len(line) - len(line.lstrip())]

            # Explicit Python blocks let VEYRA use the installed Python runtime
            # and packages without changing the syntax of ordinary VEYRA code.
            if stripped in ("python", "py"):
                block: list[str] = []
                index += 1
                while index < len(lines) and lines[index].strip() != "end":
                    block.append(lines[index])
                    index += 1
                if index >= len(lines):
                    raise VeyraError("Python block is not closed with 'end'")
                code = textwrap.dedent("\\n".join(block))
                literal = repr(code)
                normalized.append(f"{indent}let __veyra_python_{index} = python_exec({literal})")
                index += 1
                continue

            use_match = _USE.match(line)
            if use_match:
                module, alias = use_match.groups()
                statement = f"import {module}" + (f" as {alias}" if alias else "")
                normalized.append(f"{indent}let __veyra_import_{index} = python_exec({repr(statement)})")
                index += 1
                continue

            from_match = _FROM.match(line)
            if from_match:
                module, names = from_match.groups()
                statement = f"from {module} import {names}"
                normalized.append(f"{indent}let __veyra_import_{index} = python_exec({repr(statement)})")
                index += 1
                continue

            match = _FOR.match(line)
            if match:
                indent, name, iterable = match.groups()
                line = f"{indent}each {name} in {iterable}"
            match = _COMPOUND.match(line)
            if match:
                indent, name, operator, expression = match.groups()
                line = f"{indent}let {name} = {name} {operator[0]} ({expression})"
            match = _INCREMENT.match(line)
            if match:
                indent, name, operator = match.groups()
                line = f"{indent}let {name} = {name} {'+ 1' if operator == '++' else '- 1'}"
            match = _CALL.match(line)
            if match:
                indent, expression = match.groups()
                line = f"{indent}let __veyra_expr_{index + 1} = {expression}"
            normalized.append(line)
            index += 1
        return "\\n".join(normalized)

    def run(self, source: str, filename: str = "<memory>") -> Any:
        return super().run(self._normalize(source), filename)
