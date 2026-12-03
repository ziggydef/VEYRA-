# VEYRA architecture

## Source of truth

The language specification defines behavior. The interpreter, editor and CLI must conform to it. Editors may provide diagnostics and convenience features, but must not silently change program meaning.

## Runtime pipeline

1. Read UTF-8 source.
2. Lex source into tokens with filename, line and column.
3. Parse tokens into an abstract syntax tree.
4. Validate names and syntax.
5. Execute the tree in a controlled environment.
6. Send output and diagnostics to the host interface.

The initial reference runtime is a Python prototype. It is intentionally restricted and is not a security sandbox for hostile programs. A production runtime should use VEYRA's own lexer/parser and explicit standard-library permissions.

## Host applications

- CLI: file runner and interactive console.
- Desktop: editor, file operations, diagnostics and REPL.
- Android: editor, diagnostics, run action and console.

The host applications should call the same language engine or pass conformance tests against it. Platform UI code must not contain language semantics.

## Error model

Every diagnostic should include a stable code, severity, message and source range. A user-facing message should explain the problem and, when practical, give a repair hint.

## Current prototype limitation

The first runtime uses Python's parser for a Python-shaped subset. This accelerates early experiments, but it is a temporary implementation detail. VEYRA syntax and behavior must not be defined as "whatever Python accepts."
