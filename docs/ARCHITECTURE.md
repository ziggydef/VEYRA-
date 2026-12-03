# VEYRA architecture

## Language core

VEYRA has its own tokenizer, expression parser and evaluator in \`runtime/veyra.py\`. User programs are written in VEYRA syntax, not Python syntax.

The current implementation:
1. Reads UTF-8 source and preserves source line numbers.
2. Tokenizes VEYRA literals, names and operators.
3. Parses expressions with VEYRA-specific precedence.
4. Executes commands such as \`пусть\`, \`скажи\`, \`если\`, \`повтори\` and \`дело\`.
5. Produces friendly diagnostics in Russian.

## Host applications

- CLI: file runner and interactive console.
- Desktop: editor, file operations, syntax highlighting, run action and output.
- Android: editor, highlighting, run action and console panel.

All hosts call the same interpreter source. The UI must not implement separate language semantics.

## Design direction

The language should stay short, readable and distinct. Prefer clear native keywords over borrowed syntax. Changes to commands must update the README, language reference, examples, syntax highlighting and conformance tests together.

## Limitations

This is an early interpreter, not a security sandbox. Programs should only be run from trusted sources. The current runtime does not yet include modules, package management, debugger, formatter or a complete terminal emulator.
