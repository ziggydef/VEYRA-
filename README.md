# VEYRA — a programming language for humans

> Small syntax. Clear errors. One language, many platforms.

VEYRA is an interpreted, beginner-friendly programming language. It aims to make code read almost like plain language while staying useful for real programs.

**Status:** early development; not a stable 1.0 release.

## Principles

- Readable by default; avoid punctuation-heavy syntax.
- Short without being cryptic.
- Helpful errors with line numbers and suggestions.
- Portable across Android, Linux and Windows.
- Friendly to beginners.

Source files use the .vy extension.

## Your first program

```veyra
name = "world"
print("Hello, " + name + "!")
```

Save as hello.vy. Run it with:

```sh
python runtime/veyra.py hello.vy
```

Expected output:

```text
Hello, world!
```

## Language preview

The syntax below describes the intended language. Features marked planned may not yet be implemented by the initial runtime.

### Values and variables

```veyra
name = "Mira"
age = 18
active = true
nothing = null
print(name)
print(age)
```

Assignment creates a variable. Names may contain letters, digits and underscores, and cannot begin with a digit. Boolean values are true and false; the empty value is null.

### Numbers and expressions

```veyra
width = 12
height = 8
area = width * height
print(area)
print(10 + 2 * 3)
print((10 + 2) * 3)
```

Usual arithmetic order applies: parentheses, multiplication/division, then addition/subtraction.

### Text

```veyra
first = "Ada"
last = "Lovelace"
print(first + " " + last)
```

Strings use double quotes. Plus joins text.

### Conditions (planned)

```veyra
temperature = 22
if temperature > 25:
    print("It's warm")
else:
    print("It's comfortable")
```

### Loops (planned)

```veyra
for number in 1..5:
    print(number)

while count < 3:
    print(count)
    count = count + 1
```

### Functions (planned)

```veyra
fn add(a, b):
    return a + b

answer = add(20, 22)
print(answer)
```

### Lists (planned)

```veyra
colors = ["red", "green", "blue"]
print(colors[0])
```

### Comments

```veyra
# A comment explains code.
print("Comments are ignored by the interpreter.")
```

A hash begins a comment to the end of the line. Semicolons are not required. Newlines separate statements. Indentation is intended to define blocks, like Python.

## Syntax choices

| Feature | VEYRA |
|---|---|
| Extension | .vy |
| Strings | Double quotes |
| Comments | # comment |
| Assignment | name = value |
| Function declaration | fn name(...): |
| Boolean values | true, false |
| Empty value | null |
| Blocks | Indentation |
| Output | print(...) |

## Project layout

```text
.
├── README.md
├── docs/
│   ├── LANGUAGE.md
│   ├── ROADMAP.md
│   └── ARCHITECTURE.md
├── runtime/
│   ├── veyra.py
│   └── tests/
├── desktop/
│   └── veyra_ide.py
├── android/
└── .github/workflows/
```

## Getting started

Requirements: Python 3.10+ for the reference runtime and desktop prototype. Android Studio and an Android SDK are needed to build the Android app.

Run a file:

```sh
python runtime/veyra.py examples/hello.vy
```

Start the interactive prompt:

```sh
python runtime/veyra.py
```

At the prompt, type a statement or expression. Use :help for help and :quit to exit.

Run tests:

```sh
python -m unittest discover -s runtime/tests -v
```

Launch the desktop IDE:

```sh
python desktop/veyra_ide.py
```

The desktop prototype includes an editor, run action and output/diagnostics panel. It is a lightweight learning IDE, not a full shell terminal.

## IDE goals

- Editor with line numbers and syntax highlighting.
- Error markers and readable diagnostics.
- Open and save .vy files.
- Run the current file.
- VEYRA REPL/terminal panel.
- Examples and an offline language guide.
- Android, Linux and Windows builds.

The runtime is the source of truth for program behavior. The editor and terminal are interfaces to that runtime.

## Helpful errors

Errors should identify the file, line, mistake and a practical suggestion. For example:

```text
hello.vy:3:7
NameError: I don't know a name called 'total'.
Tip: create 'total' before using it, or check the spelling.
```

## Roadmap

See docs/ROADMAP.md. The foundation phase covers the language specification, reference interpreter, tests and first editor prototypes.

## Contributing

Issues and pull requests are welcome. When changing syntax, update the language reference and tests together.

## License

A license will be selected before the first public release. Check the repository license notice before redistribution.
