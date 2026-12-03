"""Extended standard library and ergonomic syntax for VEYRA.

This layer keeps VEYRA's own parser/evaluator and adds common compound
assignment, Python-like for/in spelling, and practical built-in utilities.
"""
from __future__ import annotations

import math
import pathlib
import random
import re
import time
from typing import Any

from veyra import Interpreter, VeyraError

_COMPOUND = re.compile(r"^(\s*)(?:let\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*(\+=|-=|\*=|/=|%=)\s*(.+?)\s*$")
_INCREMENT = re.compile(r"^(\s*)(?:let\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*(\+\+|--)\s*$")
_FOR = re.compile(r"^(\s*)for\s+([A-Za-z_][A-Za-z0-9_]*)\s+in\s+(.+?)\s*$")
_CALL = re.compile(r"^(\s*)([A-Za-z_][A-Za-z0-9_]*\s*\(.*\))\s*$")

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

def _sorted(items: Any) -> list:
    try:
        return sorted(items)
    except TypeError as exc:
        raise VeyraError(str(exc)) from None

def _reversed(items: Any) -> list:
    try:
        return list(reversed(items))
    except TypeError:
        raise VeyraError("reverse expects an iterable") from None

def _join(separator: str, items: Any) -> str:
    return str(separator).join(str(item) for item in items)

def _split(value: str, separator: str = " ") -> list[str]:
    return str(value).split(str(separator))

def _read_file(path: str) -> str:
    try:
        return pathlib.Path(str(path)).read_text(encoding="utf-8")
    except OSError as exc:
        raise VeyraError(f"read_file: {exc}") from None

def _write_file(path: str, content: Any) -> str:
    try:
        target = pathlib.Path(str(path))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(str(content), encoding="utf-8")
        return str(target)
    except OSError as exc:
        raise VeyraError(f"write_file: {exc}") from None

def _exists(path: str) -> bool:
    return pathlib.Path(str(path)).exists()

def _make_dir(path: str) -> str:
    try:
        target = pathlib.Path(str(path))
        target.mkdir(parents=True, exist_ok=True)
        return str(target)
    except OSError as exc:
        raise VeyraError(f"make_dir: {exc}") from None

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
            "sorted": _sorted,
            "reversed": _reversed,
            "join": _join,
            "split": _split,
            "contains": lambda container, value: value in container,
            "index_of": lambda container, value: container.index(value),
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "floor": math.floor,
            "ceil": math.ceil,
            "random": random.random,
            "random_int": random.randint,
            "clock": time.time,
            "read_file": _read_file,
            "write_file": _write_file,
            "file_exists": _exists,
            "make_dir": _make_dir,
            "list_files": _list_files,
        })

    @staticmethod
    def _normalize(source: str) -> str:
        normalized = []
        for line_number, line in enumerate(source.splitlines(), 1):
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
                line = f"{indent}let __veyra_expr_{line_number} = {expression}"
            normalized.append(line)
        return "\n".join(normalized)

    def run(self, source: str, filename: str = "<memory>") -> Any:
        return super().run(self._normalize(source), filename)
