import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import re
import threading
import queue

try:
    from lupa import LuaRuntime
except ImportError:
    LuaRuntime = None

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
        self.root.title("Frost Executor — Lua Workbench v0.2")
        self.root.geometry("1100x720")
        self.root.minsize(820, 560)
        self.root.configure(bg=BG)
        self.files = {}
        self.result_queue = queue.Queue()
        self._style()
        self._build()
        self.new_tab()
        self.root.after(100, self._poll_results)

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

    def _build(self):
        top = tk.Frame(self.root, bg=BG)
        top.pack(fill="x", padx=16, pady=(12, 8))
        tk.Label(top, text="FROST", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 18, "bold")).pack(side="left")
        tk.Label(top, text="  LUA WORKBENCH v0.2", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(side="left", pady=(7, 0))
        tk.Label(top, text="LOCAL LUA SANDBOX", bg=BG, fg=PURPLE,
                 font=("Segoe UI", 9, "bold")).pack(side="right", pady=(8, 0))

        bar = tk.Frame(self.root, bg=BG)
        bar.pack(fill="x", padx=16, pady=(0, 8))
        actions = [
            ("New tab", self.new_tab), ("Open", self.open_file),
            ("Save", self.save_file), ("Save as", self.save_as),
            ("Execute", self.execute_code), ("Clear", self.clear_editor),
            ("About", self.about)
        ]
        for label, cmd in actions:
            ttk.Button(bar, text=label, command=cmd).pack(side="left", padx=(0, 7))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(0, 10))

        bottom = tk.Frame(self.root, bg=PANEL)
        bottom.pack(fill="x", padx=16, pady=(0, 14))
        head = tk.Frame(bottom, bg=PANEL)
        head.pack(fill="x", padx=12, pady=(8, 3))
        tk.Label(head, text="OUTPUT / CONSOLE", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        tk.Label(head, text="Standard Lua sandbox • not Roblox Luau",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(side="right")
        self.console = tk.Text(bottom, height=7, bg="#0c0f16", fg="#b9c6d8",
                               insertbackground=TEXT, relief="flat",
                               font=("Consolas", 9), padx=10, pady=7,
                               state="disabled", wrap="word")
        self.console.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.log("Frost v0.2 ready.")
        self.log("Execute runs standard Lua in a restricted local sandbox.")
        self.log("Roblox APIs (game/workspace/Players) and executor injection are not provided.")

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
        self.notebook.add(frame, text=title)
        self.notebook.select(frame)
        self.files[str(frame)] = {"editor": editor, "path": None}
        self.highlight(editor)
        editor.focus_set()

    def current(self):
        selected = self.notebook.select()
        return self.files.get(selected) if selected else None

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[
            ("Lua files", "*.lua"), ("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        try:
            self.new_tab(Path(path).name, Path(path).read_text(encoding="utf-8"))
            self.current()["path"] = path
            self.log(f"Opened: {path}")
        except Exception as e:
            messagebox.showerror("Open failed", str(e))

    def save_file(self):
        item = self.current()
        if not item:
            return
        if not item["path"]:
            self.save_as()
        else:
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

    def execute_code(self):
        if LuaRuntime is None:
            self.log("ERROR: Lua runtime is missing. Rebuild using the updated GitHub workflow.")
            return
        item = self.current()
        if not item:
            return
        source = item["editor"].get("1.0", "end-1c")
        self.log("---- Execute started ----")
        threading.Thread(target=self._run_lua, args=(source,), daemon=True).start()

    def _run_lua(self, source):
        output = []
        def lua_print(*args):
            output.append("\t".join(str(x) for x in args))
        try:
            lua = LuaRuntime(unpack_returned_tuples=True, register_eval=False,
                             register_builtins=False)
            lua.globals()["print"] = lua_print
            # Limit instruction count so accidental infinite loops stop.
            lua.execute("""
                debug.sethook(function()
                    error("Execution stopped: instruction limit reached")
                end, "", 200000)
                os = nil
                io = nil
                package = nil
                debug = nil
                dofile = nil
                loadfile = nil
                require = nil
                collectgarbage = nil
            """)
            lua.execute(source)
            self.result_queue.put(("success", output or ["Script finished successfully."]))
        except Exception as exc:
            self.result_queue.put(("error", output + [str(exc)]))

    def _poll_results(self):
        try:
            while True:
                status, lines = self.result_queue.get_nowait()
                for line in lines:
                    self.log(line)
                self.log("---- Execute finished ----" if status == "success" else "---- Execute failed ----")
        except queue.Empty:
            pass
        self.root.after(100, self._poll_results)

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
                widget.tag_add(tag, f"1.0+{match.start()}c", f"1.0+{match.end()}c")

    def log(self, message):
        self.console.configure(state="normal")
        self.console.insert("end", f"> {message}\n")
        self.console.see("end")
        self.console.configure(state="disabled")

    def about(self):
        messagebox.showinfo("About Frost",
            "Frost Lua Workbench v0.2\n\nRuns standard Lua locally in a restricted sandbox.\n"
            "It is not Roblox Luau and does not provide Roblox APIs or game injection.")

if __name__ == "__main__":
    root = tk.Tk()
    app = FrostApp(root)
    root.mainloop()
