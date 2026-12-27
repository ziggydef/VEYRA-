#!/usr/bin/env python3
"""VEYRA Control Center: launch real desktop tools from one branded hub."""
from __future__ import annotations
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox

BG = "#111116"
PANEL = "#1c1c24"
FG = "#f2f2f5"
MUTED = "#a0a0ad"
ACCENT = "#ff7626"

APPS = [
    ("VEYRA Settings", "Desktop, display, keyboard and session settings", ["xfce4-settings-manager"]),
    ("VEYRA Store", "Install and remove Debian applications", ["synaptic-pkexec"]),
    ("VEYRA Terminal", "Open a command-line session", ["xfce4-terminal"]),
    ("VEYRA Monitor", "Inspect processes and system load", ["xfce4-taskmanager"]),
    ("VEYRA Files", "Browse files and mounted drives", ["thunar"]),
    ("VEYRA IDE", "Create and run .vy programs", ["veyra-ide"]),
    ("Install VEYRA OS", "Launch the system installer", ["sudo", "-E", "/usr/bin/calamares"]),
]

class ControlCenter(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("VEYRA Control Center")
        self.geometry("760x570")
        self.minsize(620, 480)
        self.configure(bg=BG)
        header = tk.Frame(self, bg=BG, padx=26, pady=22)
        header.pack(fill="x")
        tk.Label(header, text="VEYRA", bg=BG, fg=ACCENT, font=("DejaVu Sans", 24, "bold")).pack(anchor="w")
        tk.Label(header, text="CONTROL CENTER", bg=BG, fg=FG, font=("DejaVu Sans", 11, "bold")).pack(anchor="w")
        tk.Label(header, text="Your system. One place.", bg=BG, fg=MUTED, font=("DejaVu Sans", 10)).pack(anchor="w", pady=(5, 0))
        grid = tk.Frame(self, bg=BG, padx=20, pady=4)
        grid.pack(fill="both", expand=True)
        for index, (name, description, command) in enumerate(APPS):
            card = tk.Frame(grid, bg=PANEL, padx=14, pady=14, highlightthickness=1, highlightbackground="#30303a")
            card.grid(row=index // 2, column=index % 2, sticky="nsew", padx=6, pady=6)
            tk.Label(card, text=name, bg=PANEL, fg=FG, font=("DejaVu Sans", 11, "bold")).pack(anchor="w")
            tk.Label(card, text=description, bg=PANEL, fg=MUTED, font=("DejaVu Sans", 9),
                     wraplength=250, justify="left").pack(anchor="w", pady=(6, 12))
            tk.Button(card, text="OPEN", command=lambda cmd=command: self.launch(cmd),
                      bg=ACCENT, fg="#171717", activebackground="#ff985b", activeforeground="#171717",
                      relief="flat", padx=14, pady=5, font=("DejaVu Sans", 9, "bold")).pack(anchor="w")
        for column in range(2):
            grid.columnconfigure(column, weight=1)
        footer = tk.Label(self, text="VEYRA OS 1.0  •  Debian GNU/Linux", bg=BG, fg="#70707d",
                          font=("DejaVu Sans", 8), pady=12)
        footer.pack(fill="x")

    def launch(self, command):
        if not shutil.which(command[0]):
            messagebox.showerror("Application unavailable", f"Required command not found: {command[0]}")
            return
        try:
            subprocess.Popen(command)
        except OSError as error:
            messagebox.showerror("Could not launch application", str(error))

if __name__ == "__main__":
    ControlCenter().mainloop()
