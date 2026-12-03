# VEYRA language reference

VEYRA is a language with its own lexer, expression parser and evaluator. Source files use `.vy`. Its native syntax stays compact; optional Python interoperability connects programs to the Python runtime available on the current platform.

## Core syntax

```veyra
let title = "VEYRA"
say title

when title == "VEYRA" then
    say "Matched"
else
    say "No match"
end
```

Blocks close with `end`. Indentation is visual; explicit block markers determine nesting.

## Statements

- `let name = expression` — create or update a variable
- `say expression` — output a value
- `when condition then` / `else` / `end` — conditional
- `repeat count times` — counted loop
- `while condition` — condition loop
- `each item in values` — iterate over values
- `for item in range(start, stop, step)` — familiar alias for `each`
- `fn name(parameters)` — define a function
- `return expression` — return a value

## Updating variables

```veyra
let score = 10
score += 5
score -= 2
score *= 3
score /= 2
score++
```

## Values and standard library

Numbers, quoted strings, booleans, `nil`, and lists are supported.

Operators: `+ - * / // % ** == != < <= > >= and or not`.

The built-in library includes collection helpers (`append`, `remove`, `pop`, `sorted`, `reversed`, `join`, `split`, `enumerate`, `zip`, `map`, `filter`), aggregates (`sum`, `all`, `any`, `min`, `max`), numeric helpers (`abs`, `round`, `pow`, `divmod`, `sqrt`, `sin`, `cos`, `tan`, `floor`, `ceil`, `log`, `log10`), random helpers, time helpers, and file operations.

## Python interoperability

Use `use` to import a module into the shared runtime namespace. A `python` block runs multiline Python code, and `python_eval` evaluates a Python expression. VEYRA variables declared at top level are visible inside Python blocks, and Python values created there can be read with `python_eval`.

```veyra
use math
use json

let radius = 5
python
    area = math.pi * radius ** 2
    data = json.dumps({"area": area})
end

say python_eval("round(area, 2)")
say python_eval("data")
```

This provides access to Python's standard library and third-party packages installed in the current runtime. Desktop and Android do not automatically have identical package sets: Android packages must be included in the app build, while desktop packages are installed in the desktop Python environment. Python interoperability is powerful and executes real Python code; only run trusted source files.

## Files

`read_file`, `write_file`, `file_exists`, `make_dir`, and `list_files` use the permissions available to VEYRA. Android access is limited by the app sandbox and Android storage permissions.

## Example: sum 1 through 5

```veyra
let total = 0
for i in range(1, 6)
    total += i
end
say total
```

Output: `15`.

## Parsing

VEYRA's native statements and expressions are handled by its own lexer, parser, and evaluator. Python blocks are an explicit interoperability feature, not the parser for ordinary VEYRA code.
