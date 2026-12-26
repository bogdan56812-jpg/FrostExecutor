import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import re

BG = "#10131b"
PANEL = "#171c28"
PANEL2 = "#202738"
TEXT = "#e7ecf5"
MUTED = "#8994a8"
ACCENT = "#62d6e8"
PURPLE = "#9b8cff"

class FrostApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Frost Executor — Lua Workbench")
        self.root.geometry("1100x720")
        self.root.minsize(820, 560)
        self.root.configure(bg=BG)
        self.files = {}
        self.tab_count = 0
        self._style()
        self._build()
        self.new_tab()

    def _style(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("TNotebook", background=BG, borderwidth=0)
        s.configure("TNotebook.Tab", background=PANEL2, foreground=TEXT,
                    padding=(14, 8), borderwidth=0)
        s.map("TNotebook.Tab", background=[("selected", "#29364b")],
              foreground=[("selected", ACCENT)])
        s.configure("TButton", background=PANEL2, foreground=TEXT,
                    padding=(11, 7), borderwidth=0)
        s.map("TButton", background=[("active", "#34445d")])
        s.configure("TLabel", background=BG, foreground=TEXT)
        s.configure("TFrame", background=BG)

    def _build(self):
        top = tk.Frame(self.root, bg=BG, height=58)
        top.pack(fill="x", padx=16, pady=(12, 8))
        tk.Label(top, text="FROST", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 18, "bold")).pack(side="left")
        tk.Label(top, text="  LUA WORKBENCH", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(side="left", pady=(7, 0))
        tk.Label(top, text="LOCAL EDITOR • SAFE MODE", bg=BG, fg=PURPLE,
                 font=("Segoe UI", 9, "bold")).pack(side="right", pady=(8, 0))

        bar = tk.Frame(self.root, bg=BG)
        bar.pack(fill="x", padx=16, pady=(0, 8))
        for label, cmd in [
            ("New tab", self.new_tab), ("Open", self.open_file),
            ("Save", self.save_file), ("Save as", self.save_as),
            ("Clear", self.clear_editor), ("About", self.about)
        ]:
            ttk.Button(bar, text=label, command=cmd).pack(side="left", padx=(0, 7))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        self.notebook.bind("<<NotebookTabChanged>>", self._tab_changed)

        bottom = tk.Frame(self.root, bg=PANEL, height=150)
        bottom.pack(fill="x", padx=16, pady=(0, 14))
        head = tk.Frame(bottom, bg=PANEL)
        head.pack(fill="x", padx=12, pady=(8, 3))
        tk.Label(head, text="OUTPUT / CONSOLE", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        tk.Label(head, text="Roblox injection and execution are not included",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(side="right")
        self.console = tk.Text(bottom, height=5, bg="#0c0f16", fg="#b9c6d8",
                               insertbackground=TEXT, relief="flat",
                               font=("Consolas", 9), padx=10, pady=7,
                               state="disabled", wrap="word")
        self.console.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.log("Frost started. Create or open a Lua file to begin.")
        self.log("Safe mode: editor and file management only; no game injection.")

    def _make_editor(self, frame):
        outer = tk.Frame(frame, bg="#0c0f16")
        outer.pack(fill="both", expand=True)
        text = tk.Text(outer, bg="#0c0f16", fg=TEXT, insertbackground=ACCENT,
                       selectbackground="#33445e", relief="flat",
                       font=("Consolas", 11), undo=True, wrap="none",
                       padx=12, pady=12, tabs=("4c",))
        y = ttk.Scrollbar(outer, orient="vertical", command=text.yview)
        x = ttk.Scrollbar(outer, orient="horizontal", command=text.xview)
        text.configure(yscrollcommand=y.set, xscrollcommand=x.set)
        text.grid(row=0, column=0, sticky="nsew")
        y.grid(row=0, column=1, sticky="ns")
        x.grid(row=1, column=0, sticky="ew")
        outer.grid_rowconfigure(0, weight=1)
        outer.grid_columnconfigure(0, weight=1)
        for tag, color in [("keyword", "#c6a0f6"), ("string", "#a6da95"),
                           ("comment", "#718096"), ("number", "#f5a97f")]:
            text.tag_configure(tag, foreground=color)
        text.bind("<KeyRelease>", lambda e, w=text: self.highlight(w))
        return text

    def new_tab(self, title="Untitled", content=""):
        frame = tk.Frame(self.notebook, bg="#0c0f16")
        editor = self._make_editor(frame)
        editor.insert("1.0", content)
        self.tab_count += 1
        self.notebook.add(frame, text=title)
        self.notebook.select(frame)
        self.files[str(frame)] = {"editor": editor, "path": None}
        self.highlight(editor)
        editor.focus_set()

    def current(self):
        selected = self.notebook.select()
        if not selected:
            return None
        return self.files.get(selected)

    def _tab_changed(self, _event=None):
        pass

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("Lua files", "*.lua"), ("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        try:
            content = Path(path).read_text(encoding="utf-8")
            self.new_tab(Path(path).name, content)
            self.current()["path"] = path
            self.log(f"Opened: {path}")
        except Exception as e:
            messagebox.showerror("Open failed", str(e))

    def save_file(self):
        item = self.current()
        if not item:
            return
        if not item["path"]:
            return self.save_as()
        self._write(item["path"], item["editor"].get("1.0", "end-1c"))

    def save_as(self):
        item = self.current()
        if not item:
            return
        path = filedialog.asksaveasfilename(defaultextension=".lua",
                 filetypes=[("Lua files", "*.lua"), ("Text files", "*.txt")])
        if path:
            item["path"] = path
            self._write(path, item["editor"].get("1.0", "end-1c"))
            self.notebook.tab(self.notebook.select(), text=Path(path).name)

    def _write(self, path, content):
        try:
            Path(path).write_text(content, encoding="utf-8")
            self.log(f"Saved: {path}")
        except Exception as e:
            messagebox.showerror("Save failed", str(e))

    def clear_editor(self):
        item = self.current()
        if item and messagebox.askyesno("Clear editor", "Clear the current tab?"):
            item["editor"].delete("1.0", "end")
            self.log("Current editor cleared.")

    def highlight(self, widget):
        source = widget.get("1.0", "end-1c")
        for tag in ("keyword", "string", "comment", "number"):
            widget.tag_remove(tag, "1.0", "end")
        patterns = [
            ("keyword", r"\b(local|function|end|if|then|else|elseif|for|while|do|repeat|until|return|and|or|not|nil|true|false|break|in)\b"),
            ("string", r"'[^'\\]*(?:\\.[^'\\]*)*'|\"[^\"\\]*(?:\\.[^\"\\]*)*\""),
            ("comment", r"--[^\n]*"),
            ("number", r"\b\d+(?:\.\d+)?\b")
        ]
        for tag, pattern in patterns:
            for match in re.finditer(pattern, source):
                start = f"1.0+{match.start()}c"
                end = f"1.0+{match.end()}c"
                widget.tag_add(tag, start, end)

    def log(self, message):
        self.console.configure(state="normal")
        self.console.insert("end", f"> {message}\n")
        self.console.see("end")
        self.console.configure(state="disabled")

    def about(self):
        messagebox.showinfo("About Frost", "Frost Lua Workbench\n\nA standalone Lua text editor with tabs, syntax highlighting, and file management.\n\nIt does not inject code into Roblox or execute code inside Roblox.")

if __name__ == "__main__":
    root = tk.Tk()
    app = FrostApp(root)
    root.mainloop()
