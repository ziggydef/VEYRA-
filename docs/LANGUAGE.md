# VEYRA language reference

This document records the language contract. The reference interpreter currently supports a growing subset; see the README and roadmap for implementation status.

## Lexical rules

- UTF-8 source files use the .vy extension.
- Newlines separate statements.
- Indentation uses spaces; four spaces are recommended.
- A hash starts a comment through the end of the line.
- Identifiers start with a letter or underscore and may contain digits.
- Strings use double quotes.
- Numbers are integers or decimal numbers.

## Values

| Value | Example |
|---|---|
| Number | 42, 3.14 |
| Text | "hello" |
| Boolean | true, false |
| Empty | null |
| List | [1, 2, 3] |

## Operators

Arithmetic: +, -, *, /, //, %, **

Comparison: ==, !=, <, <=, >, >=, in, not in

Boolean: and, or, not

Indexing: values[index]

## Statements

Assignment: name = expression

Output: print(expression)

Conditional:

    if condition:
        statement
    else:
        statement

Loop:

    while condition:
        statement

Iteration:

    for item in collection:
        statement

Function:

    fn name(parameter):
        return expression

## Built-in functions

- print(value, ...): write values to the console.
- len(value): return the number of items.
- str(value): convert a value to text.
- number(value): convert text or a value to a number.
- range(start, stop): create a range for iteration.
- min(values): smallest value.
- max(values): largest value.
- abs(value): absolute value.
- round(value): round a number.

## Errors

The runtime should report source filename and line whenever possible. Unknown names should include a suggestion to define the variable or check spelling. Runtime implementation details should not be exposed as the primary diagnostic.

## Compatibility

This is a living specification. A syntax change must update this document, tests and examples in the same change.
