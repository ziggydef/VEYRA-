# VEYRA language reference

VEYRA is an English-keyword language with its own lexer, expression parser and evaluator. Source files use `.vy`.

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
- `return expression` — return from a function

## Updating variables

Compound assignment and increment are supported:

```veyra
let score = 10
score += 5
score -= 2
score *= 3
score /= 2
score++
```

These are shorthand for assigning the result back to the same variable.

## Values and operators

Numbers, quoted strings, `true`, `false`, `nil`, and lists are supported.

Arithmetic: `+ - * / // % **`.
Comparison: `== != < <= > >=`.
Logic: `and`, `or`, `not`.

## Standard library

Basic: `size`, `string`, `number`, `span`, `range`, `top`, `bottom`, `absolute`, `near`.
Lists and strings: `append`, `remove`, `pop`, `sorted`, `reversed`, `join`, `split`, `contains`, `index_of`.
Math and utilities: `sqrt`, `sin`, `cos`, `tan`, `floor`, `ceil`, `random`, `random_int`, `clock`.
Files: `read_file`, `write_file`, `file_exists`, `make_dir`, `list_files`. File functions use the permissions available to VEYRA; on Android this is limited by the app sandbox.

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

VEYRA tokenizes its source, parses expressions with its own precedence parser, and evaluates statements in its own runtime. Python AST is not used to parse VEYRA programs.