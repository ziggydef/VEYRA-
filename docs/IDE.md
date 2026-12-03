# VEYRA Studio IDE

## Android editor

The Android Studio editor uses a lightweight, single-pass syntax highlighter. It recognizes tokens without recoloring keywords inside comments or quoted strings.

Highlight categories:
- VEYRA control-flow and declaration keywords
- boolean/null-like constants
- standard-library built-ins
- user-defined function calls
- quoted strings with escaped characters
- integer, decimal, and hexadecimal-style numeric tokens
- operators and comments

The startup screen displays the VEYRA V mark with a softly pulsing orange glow, breathing scale animation, and a slowly rotating outline ring.

The Contact action opens the Telegram profile at https://t.me/l_am_ziggy.

## Existing editor actions

New, Open, Save, Run, Console, and Shell remain available. Source files use the .vy extension. The shell is Android `sh` in the app workspace, not a root shell.

## Desktop editor

The Tkinter desktop editor remains a separate desktop target. Android Compose changes do not replace or remove the desktop editor.
