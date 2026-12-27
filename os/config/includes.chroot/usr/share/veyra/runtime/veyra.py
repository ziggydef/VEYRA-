#!/usr/bin/env python3
"""VEYRA: an original, compact language with its own lexer, parser and evaluator."""

from __future__ import annotations

import pathlib
import re
import sys
import time
from dataclasses import dataclass
from typing import Any


class VeyraError(Exception):
    pass


@dataclass
class Token:
    kind: str
    value: Any
    column: int


TOKEN_RE = re.compile(
    r'''(?P<SPACE>\s+)
      |(?P<STRING>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')
      |(?P<NUMBER>\d+(?:\.\d+)?)
      |(?P<NAME>[^\W\d]\w*)
      |(?P<OP>==|!=|<=|>=|//|\*\*|[+\-*/%<>=(),\[\]])
    ''',
    re.VERBOSE | re.UNICODE,
)

KEYWORDS = {
    "let", "say", "when", "then", "else", "end",
    "repeat", "times", "while", "each", "in", "fn", "return",
    "true", "false", "nil", "and", "or", "not",
}


def lex(source: str, line_number: int = 1) -> list[Token]:
    tokens: list[Token] = []
    pos = 0
    while pos < len(source):
        if source[pos] == "#":
            break
        match = TOKEN_RE.match(source, pos)
        if not match:
            raise VeyraError(f"строка {line_number}, столбец {pos + 1}: неизвестный символ {source[pos]!r}")
        kind = match.lastgroup
        raw = match.group()
        if kind != "SPACE":
            if kind == "STRING":
                quote = raw[0]
                body = raw[1:-1]
                value = (body.replace(r"\n", "\n").replace(r"\t", "\t")
                          .replace(r"\r", "\r").replace(r"\"", '"')
                          .replace(r"\'", "'").replace(r"\\", "\\"))
                tokens.append(Token("STRING", value, pos + 1))
            elif kind == "NUMBER":
                value = float(raw) if "." in raw else int(raw)
                tokens.append(Token("NUMBER", value, pos + 1))
            elif kind == "NAME":
                tokens.append(Token("NAME", raw, pos + 1))
            else:
                tokens.append(Token("OP", raw, pos + 1))
        pos = match.end()
    tokens.append(Token("EOF", None, len(source) + 1))
    return tokens


class ExprParser:
    PRECEDENCE = {
        "or": 1, "and": 2,
        "==": 3, "!=": 3, "<": 3, "<=": 3, ">": 3, ">=": 3,
        "+": 4, "-": 4,
        "*": 5, "/": 5, "//": 5, "%": 5,
        "**": 6,
    }

    def __init__(self, tokens: list[Token], env: dict[str, Any], interpreter: "Interpreter", line: int):
        self.tokens = tokens
        self.env = env
        self.interpreter = interpreter
        self.line = line
        self.index = 0

    @property
    def current(self) -> Token:
        return self.tokens[self.index]

    def take(self) -> Token:
        token = self.current
        self.index += 1
        return token

    def expect(self, value: str) -> Token:
        if self.current.value != value:
            raise VeyraError(f"строка {self.line}, столбец {self.current.column}: ожидалось {value!r}")
        return self.take()

    def parse(self) -> Any:
        value = self.expression(0)
        if self.current.kind != "EOF":
            raise VeyraError(f"строка {self.line}, столбец {self.current.column}: лишний фрагмент {self.current.value!r}")
        return value

    def expression(self, minimum: int) -> Any:
        token = self.take()
        if token.kind == "NUMBER" or token.kind == "STRING":
            left = token.value
        elif token.kind == "NAME":
            word = token.value
            if word == "true":
                left = True
            elif word == "false":
                left = False
            elif word == "nil":
                left = None
            elif word == "not":
                left = not self.expression(6)
            else:
                if word not in self.env:
                    raise VeyraError(f"строка {self.line}: имя «{word}» не найдено. Объяви его через «let».")
                left = self.env[word]
        elif token.value == "-":
            left = -self.expression(6)
        elif token.value == "+":
            left = +self.expression(6)
        elif token.value == "(":
            left = self.expression(0)
            self.expect(")")
        elif token.value == "[":
            values = []
            if self.current.value != "]":
                while True:
                    values.append(self.expression(0))
                    if self.current.value != ",":
                        break
                    self.take()
            self.expect("]")
            left = values
        else:
            raise VeyraError(f"строка {self.line}, столбец {token.column}: ожидалось значение")

        while True:
            # Function call and indexing bind tighter than arithmetic.
            if self.current.value == "(":
                if not callable(left):
                    raise VeyraError(f"строка {self.line}: это значение нельзя вызвать")
                self.take()
                args = []
                if self.current.value != ")":
                    while True:
                        args.append(self.expression(0))
                        if self.current.value != ",":
                            break
                        self.take()
                self.expect(")")
                left = left(*args)
                continue
            if self.current.value == "[":
                self.take()
                index = self.expression(0)
                self.expect("]")
                try:
                    left = left[index]
                except (IndexError, KeyError, TypeError):
                    raise VeyraError(f"строка {self.line}: индекс не подходит этому значению") from None
                continue

            operator = self.current.value
            precedence = self.PRECEDENCE.get(operator, -1)
            if precedence < minimum:
                break
            self.take()
            right = self.expression(precedence + (0 if operator == "**" else 1))
            try:
                if operator == "+":
                    left = left + right
                elif operator == "-":
                    left = left - right
                elif operator == "*":
                    left = left * right
                elif operator == "/":
                    left = left / right
                elif operator == "//":
                    left = left // right
                elif operator == "%":
                    left = left % right
                elif operator == "**":
                    left = left ** right
                elif operator == "==":
                    left = left == right
                elif operator == "!=":
                    left = left != right
                elif operator == "<":
                    left = left < right
                elif operator == "<=":
                    left = left <= right
                elif operator == ">":
                    left = left > right
                elif operator == ">=":
                    left = left >= right
                elif operator == "and":
                    left = bool(left) and bool(right)
                elif operator == "or":
                    left = bool(left) or bool(right)
            except (TypeError, ValueError, ZeroDivisionError, OverflowError) as exc:
                raise VeyraError(f"строка {self.line}: {exc}") from None
        return left


@dataclass
class ReturnValue:
    value: Any


@dataclass
class Function:
    name: str
    parameters: list[str]
    body: list[tuple[int, str]]
    closure: dict[str, Any]
    interpreter: "Interpreter"

    def __call__(self, *args: Any) -> Any:
        if len(args) != len(self.parameters):
            raise VeyraError(f"fn «{self.name}» ждёт {len(self.parameters)} аргументов, получено {len(args)}")
        local = self.closure.copy()
        local.update(zip(self.parameters, args))
        result = self.interpreter.execute_block(self.body, local)
        return result.value if isinstance(result, ReturnValue) else None


class Interpreter:
    def __init__(self) -> None:
        self.globals: dict[str, Any] = {
            "size": len,
            "string": str,
            "number": self.to_number,
            "span": self.make_range,
            "top": max,
            "bottom": min,
            "absolute": abs,
            "near": round,
            "say": print,
            "sleep": self.safe_sleep,
            "input": input,
        }

    @staticmethod
    def safe_sleep(seconds: int | float) -> None:
        try:
            delay = float(seconds)
        except (TypeError, ValueError):
            raise VeyraError("sleep() ждёт число секунд") from None
        if delay < 0 or delay > 3600:
            raise VeyraError("sleep() допускает задержку от 0 до 3600 секунд")
        time.sleep(delay)

    @staticmethod
    def to_number(value: Any) -> int | float:
        try:
            return float(value) if "." in str(value) else int(value)
        except (ValueError, TypeError):
            raise VeyraError(f"не могу превратить {value!r} в число") from None

    @staticmethod
    def make_range(*args: int) -> range:
        if len(args) == 1:
            return range(args[0])
        if len(args) == 2:
            return range(args[0], args[1])
        if len(args) == 3:
            return range(args[0], args[1], args[2])
        raise VeyraError("«span» принимает 1, 2 или 3 числа")

    def parse_expression(self, source: str, env: dict[str, Any], line: int) -> Any:
        return ExprParser(lex(source, line), env, self, line).parse()

    @staticmethod
    def split_assignment(source: str) -> tuple[str, str] | None:
        quote = None
        escaped = False
        depth = 0
        for index, char in enumerate(source):
            if quote:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == quote:
                    quote = None
                continue
            if char in ("'", '"'):
                quote = char
            elif char in "([": 
                depth += 1
            elif char in ")]":
                depth -= 1
            elif char == "=" and depth == 0:
                before = source[index - 1] if index else ""
                after = source[index + 1] if index + 1 < len(source) else ""
                if before in "=!<>":
                    continue
                if after == "=":
                    continue
                return source[:index].strip(), source[index + 1:].strip()
        return None

    def run(self, source: str, filename: str = "<memory>") -> Any:
        lines = [(number, raw.strip()) for number, raw in enumerate(source.splitlines(), 1)
                 if raw.strip() and not raw.lstrip().startswith("#")]
        try:
            result = self.execute_block(lines, self.globals)
            return result
        except VeyraError as exc:
            if filename != "<memory>":
                raise VeyraError(f"{filename}: {exc}") from None
            raise

    def execute_block(self, lines: list[tuple[int, str]], env: dict[str, Any]) -> Any:
        index = 0
        while index < len(lines):
            line_number, statement = lines[index]
            if statement == "else" or statement == "end":
                return index
            if statement.startswith("let "):
                assignment = self.split_assignment(statement[4:].strip())
                if not assignment:
                    raise VeyraError(f"строка {line_number}: напиши «let name = value»")
                name, expression = assignment
                if not re.fullmatch(r"[^\W\d]\w*", name, re.UNICODE):
                    raise VeyraError(f"строка {line_number}: «{name}» не похоже на имя переменной")
                env[name] = self.parse_expression(expression, env, line_number)
                index += 1
                continue
            if statement.startswith("say "):
                expression = statement[4:].strip()
                print(self.parse_expression(expression, env, line_number))
                index += 1
                continue
            if statement.startswith("return"):
                expression = statement[6:].strip()
                value = self.parse_expression(expression, env, line_number) if expression else None
                return ReturnValue(value)

            if statement.startswith("when ") and statement.endswith(" then"):
                condition = statement[5:-5].strip()
                body, next_index = self.take_block(lines, index + 1, line_number)
                truth = bool(self.parse_expression(condition, env, line_number))
                if truth:
                    result = self.execute_block(body, env)
                else:
                    else_body, next_index = self.take_else(lines, next_index, line_number)
                    result = self.execute_block(else_body, env) if else_body else None
                if isinstance(result, ReturnValue):
                    return result
                index = next_index
                continue

            if statement.startswith("repeat ") and statement.endswith(" times"):
                count = self.parse_expression(statement[7:-6].strip(), env, line_number)
                body, next_index = self.take_block(lines, index + 1, line_number)
                for _ in range(max(0, int(count))):
                    result = self.execute_block(body, env)
                    if isinstance(result, ReturnValue):
                        return result
                index = next_index
                continue

            if statement.startswith("while "):
                condition = statement[6:].strip()
                body, next_index = self.take_block(lines, index + 1, line_number)
                steps = 0
                while self.parse_expression(condition, env, line_number):
                    steps += 1
                    if steps > 100000:
                        raise VeyraError(f"строка {line_number}: цикл остановлен после 100000 шагов")
                    result = self.execute_block(body, env)
                    if isinstance(result, ReturnValue):
                        return result
                index = next_index
                continue

            if statement.startswith("for "):
                match = re.fullmatch(r"for\s+([^\W\d]\w*)\s+in\s+(.+?)\.\.(.+)", statement, re.UNICODE)
                if not match:
                    raise VeyraError(f"строка {line_number}: используй «for name in start..end»")
                name, first_expr, last_expr = match.groups()
                first = self.parse_expression(first_expr.strip(), env, line_number)
                last = self.parse_expression(last_expr.strip(), env, line_number)
                if not isinstance(first, int) or not isinstance(last, int):
                    raise VeyraError(f"строка {line_number}: границы for должны быть целыми числами")
                if abs(last - first) > 100000:
                    raise VeyraError(f"строка {line_number}: цикл ограничен 100001 итерацией")
                body, next_index = self.take_block(lines, index + 1, line_number)
                step = 1 if last >= first else -1
                for item in range(first, last + step, step):
                    env[name] = item
                    result = self.execute_block(body, env)
                    if isinstance(result, ReturnValue):
                        return result
                index = next_index
                continue

            if statement.startswith("each ") and " in " in statement:
                header = statement[4:]
                name, expression = header.split(" in ", 1)
                name = name.strip()
                iterable = self.parse_expression(expression.strip(), env, line_number)
                body, next_index = self.take_block(lines, index + 1, line_number)
                for item in iterable:
                    env[name] = item
                    result = self.execute_block(body, env)
                    if isinstance(result, ReturnValue):
                        return result
                index = next_index
                continue

            if statement.startswith("fn ") and statement.endswith(")"):
                header = statement[3:].strip()
                match = re.fullmatch(r"([^\W\d]\w*)\s*\((.*?)\)", header, re.UNICODE)
                if not match:
                    raise VeyraError(f"строка {line_number}: объяви fn как «fn имя(параметры)»")
                name = match.group(1)
                params = [part.strip() for part in match.group(2).split(",") if part.strip()]
                body, next_index = self.take_block(lines, index + 1, line_number)
                env[name] = Function(name, params, body, env.copy(), self)
                index = next_index
                continue

            if re.match(r"^[A-Za-z_]\w*\s*\(", statement):
                self.parse_expression(statement, env, line_number)
                index += 1
                continue

            raise VeyraError(f"строка {line_number}: не понимаю «{statement}». Проверь команду.")
        return None

    def take_block(self, lines: list[tuple[int, str]], start: int, parent_line: int) -> tuple[list[tuple[int, str]], int]:
        depth = 0
        for index in range(start, len(lines)):
            text = lines[index][1]
            if (text.startswith("when ") and text.endswith(" then")) or text.startswith("repeat ") or text.startswith("while ") or text.startswith("each ") or text.startswith("for ") or text.startswith("fn "):
                depth += 1
            elif text == "end":
                if depth == 0:
                    return lines[start:index], index + 1
                depth -= 1
            elif text == "else" and depth == 0:
                return lines[start:index], index
        raise VeyraError(f"строка {parent_line}: блок не закрыт командой «end»")

    def take_else(self, lines: list[tuple[int, str]], start: int, parent_line: int) -> tuple[list[tuple[int, str]], int]:
        if start >= len(lines) or lines[start][1] != "else":
            return [], start
        body, next_index = self.take_block(lines, start + 1, parent_line)
        return body, next_index


def run_file(path: pathlib.Path) -> int:
    try:
        Interpreter().run(path.read_text(encoding="utf-8"), str(path))
        return 0
    except VeyraError as exc:
        print(f"Ошибка VEYRA: {exc}", file=sys.stderr)
        return 1


def repl() -> int:
    interpreter = Interpreter()
    print("VEYRA — консоль языка. Напиши :помощь or :выход")
    while True:
        try:
            line = input("вейра> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if line.strip() in (":выход", ":quit"):
            return 0
        if line.strip() in (":помощь", ":help"):
            print("Команды: let, say(...), when ... then, for name in 1..5, repeat ... times, fn ...(...), sleep(seconds), end")
            continue
        if not line.strip():
            continue
        try:
            interpreter.run(line, "<консоль>")
        except VeyraError as exc:
            print(f"Ошибка: {exc}")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-i", "--interactive"):
        return repl()
    if args[0] in ("-h", "--help"):
        print("Использование: python runtime/veyra.py [файл.vy]")
        return 0
    path = pathlib.Path(args[0])
    if not path.is_file():
        print(f"Файл не найден: {path}", file=sys.stderr)
        return 2
    return run_file(path)


if __name__ == "__main__":
    raise SystemExit(main())
