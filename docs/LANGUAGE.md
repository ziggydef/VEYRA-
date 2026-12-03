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

Blocks are closed with `end`. Indentation is visual; explicit block markers determine nesting.

## Statements

- `let name = expression` — create or update a variable
- `say expression` — output a value
- `when condition then` / `else` / `end` — conditional
- `repeat count times` — counted loop
- `while condition` — condition loop
- `each item in values` — iterate over values
- `fn name(parameters)` — define a function
- `return expression` — return from a function

## Values and operators

Numbers, quoted strings, `true`, `false`, `nil`, and lists are supported.

Arithmetic: `+ - * / // % **`.

Comparison: `== != < <= > >=`.

Logic: `and`, `or`, `not`.

## Built-ins

`size`, `string`, `number`, `span`, `top`, `bottom`, `absolute`, `near`.

## Parsing

VEYRA tokenizes its source, parses expressions with its own precedence parser, and evaluates statements in its own runtime. Python AST is not used to parse VEYRA programs.