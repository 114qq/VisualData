"""Local-first VDCode Prompt desktop MVP (plain mode only).

Run: python vdcode_prompt_app.py
The editor is a convenience view; untouched imported/decoded payload bytes are
kept separately so Save Exact Bytes does not depend on Tk's newline handling.
"""
import hashlib
import tkinter as tk
import cv2
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from decoder import decode_image
from make_vdcode import make_card

MAX_BYTES = 3313


class VDCodePromptApp:
    def __init__(self, root):
        self.root = root
        self.root.title("VDCode Prompt — Local")
        self.root.geometry("900x680")
        self.source_bytes = None
        self.dirty = True
        self._programmatic_edit = False
        self.decoded_bytes = None
        self._decode_generation = 0
        self._build()

    def _build(self):
        outer = ttk.Frame(self.root, padding=12)
        outer.pack(fill="both", expand=True)
        header = ttk.Frame(outer)
        header.pack(fill="x")
        ttk.Label(header, text="VDCode Prompt", font=("TkDefaultFont", 18, "bold")).pack(side="left")
        ttk.Label(header, text="Local only · Plain mode · M001").pack(side="right")

        self.tabs = ttk.Notebook(outer)
        self.create_tab = ttk.Frame(self.tabs, padding=10)
        self.decode_tab = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(self.create_tab, text="Create")
        self.tabs.add(self.decode_tab, text="Decode")
        self.tabs.pack(fill="both", expand=True)

        actions = ttk.Frame(self.create_tab)
        actions.pack(fill="x", pady=(0, 8))
        ttk.Button(actions, text="Import UTF-8 text…", command=self.import_text).pack(side="left")
        ttk.Button(actions, text="Generate VDCode PNG…", command=self.generate).pack(side="left", padx=8)
        self.editor = tk.Text(self.create_tab, wrap="word", undo=True, height=20)
        self.editor.pack(fill="both", expand=True)
        self.editor.bind("<<Modified>>", self._on_modified)
        self.create_status = tk.StringVar(value="Paste a prompt or import a UTF-8 text file.")
        ttk.Label(self.create_tab, textvariable=self.create_status).pack(anchor="w", pady=(8, 0))

        decode_actions = ttk.Frame(self.decode_tab)
        decode_actions.pack(fill="x", pady=(0, 8))
        ttk.Button(decode_actions, text="Open VDCode PNG…", command=self.decode).pack(side="left")
        self.copy_button = ttk.Button(decode_actions, text="Copy displayed text", command=self.copy_text, state="disabled")
        self.copy_button.pack(side="left", padx=8)
        self.save_button = ttk.Button(decode_actions, text="Save exact recovered bytes…", command=self.save_exact, state="disabled")
        self.save_button.pack(side="left")
        self.preview = tk.Text(self.decode_tab, wrap="word", height=20)
        self.preview.pack(fill="both", expand=True)
        self.preview.configure(state="disabled")
        self.decode_status = tk.StringVar(value="Decoded content is displayed as inert text.")
        ttk.Label(self.decode_tab, textvariable=self.decode_status).pack(anchor="w", pady=(8, 0))

    def _set_editor(self, text, raw=None):
        self._programmatic_edit = True
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", text)
        self.editor.edit_modified(False)
        self._programmatic_edit = False
        self.source_bytes = raw
        self.dirty = raw is None

    def _on_modified(self, _event=None):
        if self._programmatic_edit or not self.editor.edit_modified():
            return
        self.dirty = True
        self.source_bytes = None
        self.editor.edit_modified(False)
        self._update_create_status()

    def _current_bytes(self):
        if self.source_bytes is not None and not self.dirty:
            return self.source_bytes
        return self.editor.get("1.0", "end-1c").encode("utf-8", errors="strict")

    def _update_create_status(self):
        try:
            size = len(self._current_bytes())
            self.create_status.set(f"{size} UTF-8 bytes · {'fits' if size <= MAX_BYTES else 'too large'} for current single-image source limit ({MAX_BYTES} bytes).")
        except UnicodeEncodeError:
            self.create_status.set("Text cannot be encoded as UTF-8.")

    def import_text(self):
        name = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not name:
            return
        try:
            raw = Path(name).read_bytes()
            text = raw.decode("utf-8", errors="strict")
        except (OSError, UnicodeDecodeError) as exc:
            messagebox.showerror("Import failed", f"Expected a valid UTF-8 text file. {exc}")
            return
        self._set_editor(text, raw=raw)
        self._update_create_status()

    def generate(self):
        try:
            payload = self._current_bytes()
            if len(payload) > MAX_BYTES:
                raise ValueError(f"Prompt is {len(payload)} bytes; current single-image source limit is {MAX_BYTES} bytes. Nothing was truncated.")
            target = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG image", "*.png")])
            if not target:
                return
            if Path(target).exists():
                raise FileExistsError(f"{target} already exists. Choose a new filename; existing files are never overwritten.")
            make_card(payload, target)
            self.create_status.set(f"Created {target} · {len(payload)} bytes · SHA-256 {hashlib.sha256(payload).hexdigest()}")
            messagebox.showinfo("VDCode created", "PNG generated locally. No prompt content was uploaded.")
        except (OSError, ValueError, UnicodeEncodeError) as exc:
            messagebox.showerror("Generation failed", str(exc))

    def _clear_decoded_result(self):
        self._decode_generation += 1
        self.decoded_bytes = None
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.configure(state="disabled")
        self.copy_button.state(["disabled"])
        self.save_button.state(["disabled"])
        self.decode_status.set("Decoding image…")

    def decode(self):
        name = filedialog.askopenfilename(filetypes=[("PNG images", "*.png"), ("Images", "*.png;*.jpg;*.jpeg;*.bmp")])
        if not name:
            return
        self._clear_decoded_result()
        try:
            raw = decode_image(name)
        except (OSError, ValueError, cv2.error) as exc:
            self.decode_status.set("Decode failed. No current payload to copy or save.")
            messagebox.showerror("Decode failed", str(exc))
            return
        self.decoded_bytes = raw
        try:
            display = raw.decode("utf-8", errors="strict")
            self.copy_button.state(["!disabled"])
            status = f"Verified · {len(raw)} bytes · SHA-256 {hashlib.sha256(raw).hexdigest()} · UTF-8"
        except UnicodeDecodeError:
            display = "[Payload is not valid UTF-8. Save exact bytes to preserve it.]"
            status = f"Verified binary payload · {len(raw)} bytes · SHA-256 {hashlib.sha256(raw).hexdigest()}"
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", display)
        self.preview.configure(state="disabled")
        self.save_button.state(["!disabled"])
        self.decode_status.set(status)

    def copy_text(self):
        if self.decoded_bytes is None:
            messagebox.showwarning("Nothing to copy", "Decode a VDCode image first.")
            return
        try:
            text = self.decoded_bytes.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            messagebox.showerror("Copy unavailable", "Payload is not valid UTF-8. Use Save exact recovered bytes instead.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.decode_status.set("Text copied. Clipboard behavior may be platform-dependent; use exact-byte export for byte fidelity.")

    def save_exact(self):
        if self.decoded_bytes is None:
            messagebox.showwarning("Nothing to save", "Decode a VDCode image first.")
            return
        generation = self._decode_generation
        name = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("All files", "*.*")])
        if not name:
            return
        if generation != self._decode_generation or self.decoded_bytes is None:
            messagebox.showwarning("Save canceled", "The decoded result changed. Start a new save for the current result.")
            return
        try:
            with open(name, "xb") as stream:
                stream.write(self.decoded_bytes)
        except FileExistsError:
            messagebox.showerror("Save failed", "File already exists. Choose a new filename; existing files are never overwritten.")
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc))
        else:
            self.decode_status.set(f"Exact recovered bytes saved to {name}")


def main():
    root = tk.Tk()
    VDCodePromptApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
