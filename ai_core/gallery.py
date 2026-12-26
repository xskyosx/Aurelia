"""AURÉLIA image gallery and XFCE wallpaper selector."""
import os
import subprocess
import tkinter as tk
from pathlib import Path
from io import BytesIO
import cairosvg
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".svg"}


class AureliaGallery:
    def __init__(self, root):
        self.root = root
        self.root.title("AURÉLIA Gallery")
        self.root.geometry("860x640")
        self.root.minsize(560, 420)
        self.user_dir = Path.home() / "Pictures" / "AURELIA-Gallery"
        self.system_dir = Path("/usr/share/backgrounds/aurelia")
        self.user_dir.mkdir(parents=True, exist_ok=True)
        self.photos = []
        self.selected = None
        self._ui()
        self.refresh()

    def _ui(self):
        top = ttk.Frame(self.root, padding=12)
        top.pack(fill="x")
        ttk.Label(top, text="AURÉLIA GALLERY", font=("DejaVu Sans", 16, "bold")).pack(side="left")
        ttk.Button(top, text="Refresh", command=self.refresh).pack(side="right")
        ttk.Label(self.root, text="Choose an image to preview, open, or set as your XFCE wallpaper.",
                  padding=(14, 0, 14, 10)).pack(anchor="w")
        body = ttk.Frame(self.root, padding=(12, 0, 12, 12))
        body.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(body, highlightthickness=0)
        scroll = ttk.Scrollbar(body, orient="vertical", command=self.canvas.yview)
        self.grid = ttk.Frame(self.canvas)
        self.grid.bind("<Configure>", lambda _e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.grid, anchor="nw")
        self.canvas.configure(yscrollcommand=scroll.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        bottom = ttk.Frame(self.root, padding=12)
        bottom.pack(fill="x")
        self.selection_label = ttk.Label(bottom, text="No image selected")
        self.selection_label.pack(side="left", fill="x", expand=True)
        ttk.Button(bottom, text="Open image", command=self.open_selected).pack(side="right", padx=4)
        ttk.Button(bottom, text="Set as wallpaper", command=self.set_wallpaper).pack(side="right", padx=4)

    def _images(self):
        found = []
        for folder in (self.system_dir, self.user_dir):
            if folder.is_dir():
                found.extend(p for p in folder.iterdir()
                             if p.is_file() and p.suffix.lower() in EXTENSIONS)
        return sorted(set(found), key=lambda p: p.name.lower())

    def refresh(self):
        for child in self.grid.winfo_children():
            child.destroy()
        self.photos.clear()
        self.selected = None
        self.selection_label.configure(text="No image selected")
        files = self._images()
        if not files:
            ttk.Label(self.grid, text=(
                "Your gallery is ready. Add JPG, PNG, or WEBP images to:\n" +
                str(self.user_dir)), padding=24, justify="left").grid(row=0, column=0, sticky="w")
            return
        for index, path in enumerate(files):
            try:
                if path.suffix.lower() == ".svg":
                    png = cairosvg.svg2png(url=str(path), output_width=380, output_height=260)
                    image = Image.open(BytesIO(png)).convert("RGB")
                else:
                    image = Image.open(path).convert("RGB")
                image.thumbnail((190, 130))
                photo = ImageTk.PhotoImage(image)
            except Exception:
                continue
            self.photos.append(photo)
            card = ttk.Frame(self.grid, padding=8, relief="ridge")
            card.grid(row=index // 3, column=index % 3, padx=6, pady=6, sticky="n")
            button = ttk.Button(card, image=photo, command=lambda p=path: self.select(p))
            button.pack()
            ttk.Label(card, text=path.name[:28], wraplength=190).pack(pady=(5, 0))
        if not self.photos:
            ttk.Label(self.grid, text="No supported image files could be opened.").grid(row=0, column=0)

    def select(self, path):
        self.selected = path
        self.selection_label.configure(text=path.name)

    def open_selected(self):
        if not self.selected:
            messagebox.showinfo("AURÉLIA Gallery", "Select an image first.")
            return
        try:
            subprocess.Popen(["xdg-open", str(self.selected)])
        except OSError as exc:
            messagebox.showerror("Open image", str(exc))

    def set_wallpaper(self):
        if not self.selected:
            messagebox.showinfo("AURÉLIA Gallery", "Select an image first.")
            return
        try:
            result = subprocess.run(
                ["xfconf-query", "-c", "xfce4-desktop", "-l"],
                capture_output=True, text=True, timeout=5, check=False)
            paths = [line.strip() for line in result.stdout.splitlines()
                     if "last-image" in line or "image-path" in line]
            if not paths:
                default = "/backdrop/screen0/monitorVirtual-1/workspace0/last-image"
                subprocess.run(["xfconf-query", "-c", "xfce4-desktop",
                                "--create", "-p", default, "-t", "string",
                                "-s", str(self.selected)], check=True, timeout=5)
            else:
                for prop in paths:
                    subprocess.run(["xfconf-query", "-c", "xfce4-desktop",
                                    "-p", prop, "-s", str(self.selected)],
                                   check=True, timeout=5)
            messagebox.showinfo("AURÉLIA Gallery", "Wallpaper selection sent to XFCE.")
        except (OSError, subprocess.SubprocessError) as exc:
            messagebox.showerror("Wallpaper", "Could not update XFCE wallpaper: " + str(exc))


def main():
    root = tk.Tk()
    AureliaGallery(root)
    root.mainloop()


if __name__ == "__main__":
    main()
