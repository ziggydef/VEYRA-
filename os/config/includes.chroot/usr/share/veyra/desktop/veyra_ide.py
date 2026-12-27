#!/usr/bin/env python3
"""Small cross-platform VEYRA desktop editor (Tkinter, Linux and Windows)."""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

ROOT = pathlib.Path(getattr(sys, "_MEIPASS", pathlib.Path(__file__).resolve().parents[1]))
RUNTIME = ROOT / "runtime" / "veyra.py"
KEYWORDS = {"let", "say", "when", "then", "else", "end", "repeat", "times", "while", "each", "in", "fn", "return", "true", "false", "nil", "and", "or", "not"}


class VeyraIDE(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("VEYRA IDE")
        self.geometry("1000x700")
        self.configure(bg="#17171d")
        self.current_file = None
        self._build_ui()
        self.editor.insert("1.0", 'let name = "world"\nsay "Hello, " + name + "!"\n')
        self.highlight()

    def _build_ui(self):
        bar = tk.Frame(self, bg="#22222b", padx=8, pady=8)
        bar.pack(fill="x")
        for label, action in (("New", self.new_file), ("Open", self.open_file), ("Save", self.save_file), ("Run ▶", self.run_file)):
            tk.Button(bar, text=label, command=action, bg="#343441", fg="#f4f4f7", relief="flat", padx=12).pack(side="left", padx=3)

        body = tk.PanedWindow(self, orient="vertical", bg="#17171d", sashwidth=6)
        body.pack(fill="both", expand=True, padx=8, pady=8)
        editor_frame = tk.Frame(body, bg="#17171d")
        self.gutter = tk.Text(editor_frame, width=4, wrap="none", bg="#20202a", fg="#777786",
                              font=("Consolas", 13), padx=8, pady=12, borderwidth=0,
                              state="disabled", takefocus=0)
        self.gutter.pack(side="left", fill="y")
        self.editor = tk.Text(editor_frame, wrap="none", undo=True, bg="#17171d", fg="#e7e7ef",
                              insertbackground="#ffffff", font=("Consolas", 13), padx=12, pady=12,
                              borderwidth=0, tabs=("4c",))
        self.editor.pack(side="right", fill="both", expand=True)
        self.editor.bind("<KeyRelease>", lambda event: self.highlight())
        body.add(editor_frame, stretch="always")

        console_frame = tk.Frame(body, bg="#111116")
        tk.Label(console_frame, text="OUTPUT / VEYRA CONSOLE", anchor="w", bg="#111116", fg="#a6a6b7", padx=10).pack(fill="x")
        self.console = tk.Text(console_frame, height=9, bg="#111116", fg="#c9f5d2", font=("Consolas", 11), state="disabled", borderwidth=0, padx=10, pady=8)
        self.console.pack(fill="both", expand=True)
        body.add(console_frame, minsize=140)

        self.status = tk.Label(self, text="Ready • .vy", anchor="w", bg="#22222b", fg="#b7b7c5", padx=10, pady=5)
        self.status.pack(fill="x")

        self.editor.tag_configure("keyword", foreground="#c792ea")
        self.editor.tag_configure("string", foreground="#c3e88d")
        self.editor.tag_configure("number", foreground="#f78c6c")
        self.editor.tag_configure("comment", foreground="#676778")

    def update_line_numbers(self):
        count = int(self.editor.index("end-1c").split(".")[0])
        numbers = "\\n".join(str(number) for number in range(1, count + 1))
        self.gutter.configure(state="normal")
        self.gutter.delete("1.0", "end")
        self.gutter.insert("1.0", numbers)
        self.gutter.configure(state="disabled")

    def highlight(self):
        self.update_line_numbers()
        source = self.editor.get("1.0", "end-1c")
        for tag in ("keyword", "string", "number", "comment"):
            self.editor.tag_remove(tag, "1.0", "end")
        patterns = [
            ("comment", r"#[^\n]*"),
            ("string", r'"(?:\\.|[^"\\])*"'),
            ("number", r"\b\d+(?:\.\d+)?\b"),
            ("keyword", r"\b(?:" + "|".join(sorted(KEYWORDS)) + r")\b"),
        ]
        for tag, pattern in patterns:
            for match in re.finditer(pattern, source):
                start = f"1.0+{match.start()}c"
                end = f"1.0+{match.end()}c"
                self.editor.tag_add(tag, start, end)

    def set_console(self, text):
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.insert("end", text)
        self.console.configure(state="disabled")

    def new_file(self):
        self.current_file = None
        self.editor.delete("1.0", "end")
        self.status.configure(text="New file • unsaved")

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("VEYRA source", "*.vy"), ("All files", "*.*")])
        if not path:
            return
        self.current_file = pathlib.Path(path)
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", self.current_file.read_text(encoding="utf-8"))
        self.status.configure(text=str(self.current_file))
        self.highlight()

    def save_file(self):
        if self.current_file is None:
            path = filedialog.asksaveasfilename(defaultextension=".vy", filetypes=[("VEYRA source", "*.vy")])
            if not path:
                return
            self.current_file = pathlib.Path(path)
        self.current_file.write_text(self.editor.get("1.0", "end-1c"), encoding="utf-8")
        self.status.configure(text=f"Saved • {self.current_file}")

    def run_file(self):
        if self.current_file is None:
            self.save_file()
            if self.current_file is None:
                return
        else:
            self.save_file()
        result = subprocess.run([sys.executable, str(RUNTIME), str(self.current_file)], cwd=str(ROOT),
                                capture_output=True, text=True, encoding="utf-8")
        self.set_console(result.stdout + result.stderr)
        self.status.configure(text="Finished" if result.returncode == 0 else "Finished with errors")


if __name__ == "__main__":
    VeyraIDE().mainloop()
