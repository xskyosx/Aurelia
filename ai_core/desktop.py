"""Tk desktop companion for the AURÉLIA OS live environment.

Hosted credentials are entered per session and are never written to disk.
"""
import queue
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from nexus.command_center import CommandCenter

from ai_core.runtime import (
    AureliaCore, FallbackProvider, LocalModelProvider, LocalProvider,
    OpenAICompatibleProvider,
)


class LunaAssistant:
    def __init__(self, root):
        self.root = root
        self.root.title("LUNA · AURÉLIA Assistant")
        self.root.geometry("760x620")
        self.root.minsize(520, 420)
        self.mode = "Offline rules"
        self.api_key = ""
        self.model = ""
        self.base_url = "https://api.openai.com/v1"
        self.local_url = "http://127.0.0.1:8080/v1"
        self.events = queue.Queue()
        self.busy = False
        self.core = self._make_core()
        self._build_ui()
        self._append("LUNA", "Hello. I'm LUNA, the assistant built into AURÉLIA. "
                     "I'm in offline rules mode right now—not a full language model. "
                     "Open Settings to connect a local model or a hosted AI provider. "
                     "Your chats are not saved by this window.")
        self.root.after(100, self._poll_events)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _make_core(self):
        if self.mode == "Offline rules":
            provider = LocalProvider()
        elif self.mode == "Local model":
            provider = FallbackProvider(
                LocalModelProvider(self.local_url, self.model or "local-model"),
                LocalProvider(), name="local-model-with-offline-fallback")
        else:
            if not self.api_key.strip() or not self.model.strip():
                raise ValueError("Enter an API key and model name in Settings.")
            provider = FallbackProvider(
                OpenAICompatibleProvider(
                    api_key=self.api_key.strip(),
                    model=self.model.strip(),
                    base_url=self.base_url.strip()),
                LocalProvider(), name="hosted-model-with-offline-fallback")
        return AureliaCore(provider=provider, history_limit=12)

    def _build_ui(self):
        self.root.configure(bg="#101827")
        header = tk.Frame(self.root, bg="#17243a", padx=16, pady=12)
        header.pack(fill="x")
        tk.Label(header, text="L U N A", bg="#17243a", fg="#e9efff",
                 font=("DejaVu Sans", 18, "bold")).pack(side="left")
        tk.Label(header, text="AURÉLIA DESKTOP COMPANION", bg="#17243a",
                 fg="#9fb3d9", font=("DejaVu Sans", 9)).pack(side="left", padx=14)
        ttk.Button(header, text="Command Center", command=self.open_command_center).pack(side="right", padx=(0, 8))
        ttk.Button(header, text="Settings", command=self.settings).pack(side="right")
        self.status = tk.Label(self.root, text="● OFFLINE RULES · NO MODEL CONNECTED",
                               anchor="w", bg="#101827", fg="#b8c8e8",
                               padx=14, pady=7, font=("DejaVu Sans", 9))
        self.status.pack(fill="x")
        self.chat = scrolledtext.ScrolledText(
            self.root, wrap="word", state="disabled", padx=14, pady=12,
            bg="#f4f6fb", fg="#17243a", insertbackground="#17243a",
            font=("DejaVu Sans", 10), relief="flat", borderwidth=0)
        self.chat.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        self.chat.tag_config("speaker", foreground="#36558b",
                             font=("DejaVu Sans", 10, "bold"))
        self.chat.tag_config("body", foreground="#17243a")
        compose = tk.Frame(self.root, bg="#101827", padx=12, pady=10)
        compose.pack(fill="x")
        self.entry = tk.Text(compose, height=3, wrap="word", font=("DejaVu Sans", 10),
                             relief="flat", padx=9, pady=8)
        self.entry.pack(side="left", fill="both", expand=True)
        self.entry.bind("<Control-Return>", self._send_event)
        self.send_button = ttk.Button(compose, text="Send", command=self.send)
        self.send_button.pack(side="left", padx=(9, 0), fill="y")
        tk.Label(self.root, text="Enter sends nothing automatically · Ctrl+Enter to send · "
                 "No automatic memory or device access",
                 bg="#101827", fg="#91a2c4", anchor="w", padx=14,
                 pady=5, font=("DejaVu Sans", 8)).pack(fill="x")

    def _append(self, speaker, message):
        self.chat.configure(state="normal")
        self.chat.insert("end", speaker + "\n", "speaker")
        self.chat.insert("end", message + "\n\n", "body")
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def send(self):
        if self.busy:
            return
        prompt = self.entry.get("1.0", "end").strip()
        if not prompt:
            return
        self.entry.delete("1.0", "end")
        self._append("YOU", prompt)
        self.busy = True
        self.send_button.configure(state="disabled")
        self.status.configure(text="● THINKING · " + self.mode.upper())
        threading.Thread(target=self._answer, args=(prompt,), daemon=True).start()

    def _send_event(self, _event):
        self.send()
        return "break"

    def _answer(self, prompt):
        try:
            answer = self.core.ask(prompt)
            provider = getattr(self.core.provider, "last_provider", None)
            self.events.put(("answer", answer, provider))
        except Exception as exc:
            self.events.put(("error", str(exc), None))

    def _poll_events(self):
        try:
            while True:
                kind, value, provider = self.events.get_nowait()
                self.busy = False
                self.send_button.configure(state="normal")
                if kind == "answer":
                    self._append("LUNA", value)
                    engine = provider or self.mode
                    self.status.configure(text="● READY · ENGINE: " + str(engine).upper())
                else:
                    self._append("LUNA · ERROR", value)
                    self.status.configure(text="● READY · REQUEST FAILED")
        except queue.Empty:
            pass
        self.root.after(100, self._poll_events)


    def open_command_center(self):
        """Open the NEXUS read-only observability workspace."""
        window = tk.Toplevel(self.root)
        window.title("AURÉLIA NEXUS · Command Center")
        window.geometry("900x640")
        window.minsize(680, 460)
        window.configure(bg="#101827")

        header = tk.Frame(window, bg="#17243a", padx=18, pady=14)
        header.pack(fill="x")
        tk.Label(header, text="N E X U S", bg="#17243a", fg="#e9efff",
                 font=("DejaVu Sans", 19, "bold")).pack(side="left")
        tk.Label(header, text="COMMAND CENTER  ·  OBSERVE MODE",
                 bg="#17243a", fg="#9fb3d9",
                 font=("DejaVu Sans", 9)).pack(side="left", padx=16)
        summary = tk.Label(window, text="", anchor="w", bg="#101827",
                           fg="#b8c8e8", padx=18, pady=9,
                           font=("DejaVu Sans", 9))
        summary.pack(fill="x")
        notebook = ttk.Notebook(window)
        notebook.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        views = {}
        for key, title in (("projects", "Projects"), ("devices", "Devices"),
                           ("provenance", "Provenance"), ("blueprints", "Blueprints"),
                           ("services", "Services")):
            pane = ttk.Frame(notebook, padding=12)
            notebook.add(pane, text=title)
            text_view = scrolledtext.ScrolledText(
                pane, wrap="word", state="disabled", padx=12, pady=10,
                font=("DejaVu Sans Mono", 9), relief="flat")
            text_view.pack(fill="both", expand=True)
            views[key] = text_view

        def refresh():
            try:
                snapshot = CommandCenter().snapshot()
            except Exception as exc:
                messagebox.showerror("NEXUS Command Center", str(exc), parent=window)
                return
            summary.configure(
                text="MODE: OBSERVE   ·   PHYSICAL I/O: DISABLED   ·   "
                     f"PROJECTS: {len(snapshot['projects'])}   ·   "
                     f"DEVICES: {len(snapshot['devices'])}"
            )
            projects = snapshot["projects"]
            views["projects"].configure(state="normal")
            views["projects"].delete("1.0", "end")
            if projects:
                for item in projects:
                    views["projects"].insert("end",
                        f"{item['name']}  [{item['maturity']}]\n"
                        f"  ID: {item['project_id']}\n  {item['description']}\n"
                        f"  Sources: {', '.join(item['source_repositories']) or 'none listed'}\n\n")
            else:
                views["projects"].insert("end",
                    "No projects registered in the local Project Fabric workspace yet.\n"
                    "This is an empty registry, not evidence that repositories are missing.\n")
            views["projects"].configure(state="disabled")

            devices = snapshot["devices"]
            views["devices"].configure(state="normal")
            views["devices"].delete("1.0", "end")
            if devices:
                for item in devices:
                    views["devices"].insert("end",
                        f"{item['device_id']}  ·  {item['mode']}\n"
                        f"  {item['make']} {item['model']} / {item['protocol']}\n"
                        f"  Safety class: {item['safety_class']}\n"
                        f"  Capabilities: {', '.join(item['capabilities']) or 'none'}\n\n")
            else:
                views["devices"].insert("end",
                    "No adapters registered. Unknown physical devices remain unconnected.\n"
                    "This view does not scan ports or communicate with hardware.\n")
            views["devices"].configure(state="disabled")

            ledger = snapshot["provenance"]
            views["provenance"].configure(state="normal")
            views["provenance"].delete("1.0", "end")
            views["provenance"].insert("end",
                f"Hash-chain integrity: {'VALID' if ledger['valid'] else 'INVALID'}\n"
                f"Entries checked: {ledger['entries']}\n"
                f"Ledger: {ledger['path']}\n\n"
                "A valid hash chain proves integrity of recorded entries, not scientific "
                "correctness or experimental validity.\n")
            views["provenance"].configure(state="disabled")

            views["blueprints"].configure(state="normal")
            views["blueprints"].delete("1.0", "end")
            for item in snapshot["blueprints"]:
                state = "AVAILABLE" if item["exists"] == "true" else "NOT FOUND"
                views["blueprints"].insert("end",
                    f"{state}  ·  {item['file']}\n  {item['description']}\n"
                    f"  {item['path']}\n\n")
            views["blueprints"].insert("end",
                "These are design references, not fabrication releases or certified drawings.\n")
            views["blueprints"].configure(state="disabled")

            views["services"].configure(state="normal")
            views["services"].delete("1.0", "end")
            for item in snapshot["services"]:
                views["services"].insert("end",
                    f"{item['name']}  ·  {item['state']}\n"
                    f"  {item['responsibility']}\n\n")
            views["services"].insert("end",
                "Service labels describe integration maturity; they are not live health checks.\n")
            views["services"].configure(state="disabled")

        controls = ttk.Frame(window, padding=(14, 0, 14, 12))
        controls.pack(fill="x")
        ttk.Button(controls, text="Refresh inventory", command=refresh).pack(side="right")
        refresh()

    def settings(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("LUNA connection settings")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        frame = ttk.Frame(dialog, padding=16)
        frame.pack(fill="both", expand=True)
        mode = tk.StringVar(value=self.mode)
        model = tk.StringVar(value=self.model)
        base = tk.StringVar(value=self.base_url)
        local = tk.StringVar(value=self.local_url)
        key = tk.StringVar(value=self.api_key)
        ttk.Label(frame, text="AI connection").grid(row=0, column=0, sticky="w", pady=5)
        choices = ttk.Combobox(frame, textvariable=mode, state="readonly",
                               values=("Offline rules", "Local model", "Hosted API"),
                               width=35)
        choices.grid(row=0, column=1, sticky="ew", pady=5)
        ttk.Label(frame, text="Model name").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(frame, textvariable=model, width=38).grid(row=1, column=1, sticky="ew", pady=5)
        ttk.Label(frame, text="Hosted API base URL").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(frame, textvariable=base, width=38).grid(row=2, column=1, sticky="ew", pady=5)
        ttk.Label(frame, text="API key (session only)").grid(row=3, column=0, sticky="w", pady=5)
        ttk.Entry(frame, textvariable=key, show="•", width=38).grid(row=3, column=1, sticky="ew", pady=5)
        ttk.Label(frame, text="Local model URL").grid(row=4, column=0, sticky="w", pady=5)
        ttk.Entry(frame, textvariable=local, width=38).grid(row=4, column=1, sticky="ew", pady=5)
        note = ("Hosted mode sends chat text to the provider you choose. "
                "The key stays in this app's memory and is not saved to disk. "
                "Local mode expects a compatible server on this computer.")
        ttk.Label(frame, text=note, wraplength=430).grid(
            row=5, column=0, columnspan=2, sticky="w", pady=(10, 14))

        def apply():
            old = (self.mode, self.model, self.base_url, self.local_url, self.api_key)
            self.mode, self.model = mode.get(), model.get().strip()
            self.base_url, self.local_url, self.api_key = base.get().strip(), local.get().strip(), key.get()
            try:
                self.core = self._make_core()
            except Exception as exc:
                self.mode, self.model, self.base_url, self.local_url, self.api_key = old
                messagebox.showerror("LUNA settings", str(exc), parent=dialog)
                return
            self.status.configure(text="● READY · " + self.mode.upper())
            self._append("LUNA", "Connection mode changed to " + self.mode +
                         ". Previous conversation context was cleared.")
            dialog.destroy()

        buttons = ttk.Frame(frame)
        buttons.grid(row=6, column=0, columnspan=2, sticky="e")
        ttk.Button(buttons, text="Cancel", command=dialog.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(buttons, text="Apply", command=apply).pack(side="right")

    def close(self):
        self.api_key = ""
        self.model = ""
        self.root.destroy()


def main():
    root = tk.Tk()
    LunaAssistant(root)
    root.mainloop()


if __name__ == "__main__":
    main()
