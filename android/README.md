# VEYRA Studio for Android

Native Android editor prototype built with Kotlin and Jetpack Compose. It uses the repository's Python reference interpreter through Chaquopy, so editor execution calls the same runtime source as the CLI.

## Features in this first prototype

- VEYRA source editor with basic syntax coloring
- Run button
- Output/diagnostics panel
- Small interactive VEYRA console
- Runtime source shared from ../../runtime

## Build

Open this folder in Android Studio and sync Gradle. Use JDK 17 and Android SDK 36. Run the app on a device or emulator.

The first version is a foundation, not a finished production IDE. File open/save, line numbers, diagnostics underlining, tabbed projects and a full terminal emulator are tracked in docs/ROADMAP.md.
