import json
import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

try:
    import imageio_ffmpeg
except ImportError:
    imageio_ffmpeg = None

# True Black + Darker Menus + Brighter Text palette
BG_BLACK = "#000000"
CARD_BG = "#050505"
CARD_BORDER = "#1a1a1a"
INPUT_BG = "#080808"
MENU_BTN_BG = "#111111"
MENU_BTN_HOVER = "#1d1d1d"
BUTTON_SECONDARY = "#0d0d0d"
BUTTON_SECONDARY_HOVER = "#1b1b1b"

TEXT_PRIMARY = "#ffffff"
TEXT_MUTED = "#cfcfcf"
TEXT_PLACEHOLDER = "#808080"

# Appearance settings
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


def get_app_dir():
    """Return the folder containing the .exe (when bundled) or the .py script."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


class SettingsDialog(ctk.CTkToplevel):
    """True-black Settings popup containing metadata options and the Help button."""

    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent

        self.title("LinkPipe — Settings")
        self.geometry("420x270")
        self.resizable(False, False)
        self.configure(fg_color=BG_BLACK)
        self.transient(parent)
        self.grab_set()

        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text="Settings",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, padx=22, pady=(20, 12), sticky="w")

        card = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=CARD_BG,
            border_width=1,
            border_color=CARD_BORDER,
        )
        card.grid(row=1, column=0, padx=22, pady=(0, 16), sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="Spotify / Tags",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, padx=16, pady=(14, 8), sticky="w")

        ctk.CTkCheckBox(
            card,
            text="Embed Metadata (Title, Artist, Album)",
            variable=self.parent.embed_metadata_var,
            text_color=TEXT_PRIMARY,
            border_color="#404040",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            command=self.parent._save_settings,
        ).grid(row=1, column=0, padx=16, pady=(0, 10), sticky="w")

        ctk.CTkCheckBox(
            card,
            text="Embed Cover Art (JPEG)",
            variable=self.parent.embed_art_var,
            text_color=TEXT_PRIMARY,
            border_color="#404040",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            command=self.parent._save_settings,
        ).grid(row=2, column=0, padx=16, pady=(0, 16), sticky="w")

        bottom_row = ctk.CTkFrame(self, fg_color="transparent")
        bottom_row.grid(row=2, column=0, padx=22, pady=(0, 18), sticky="ew")
        bottom_row.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(
            bottom_row,
            text="Open Help File",
            width=120,
            height=32,
            corner_radius=8,
            fg_color=BUTTON_SECONDARY,
            hover_color=BUTTON_SECONDARY_HOVER,
            border_width=1,
            border_color=CARD_BORDER,
            text_color=TEXT_PRIMARY,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            command=self.parent._open_help,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            bottom_row,
            text="Done",
            width=80,
            height=32,
            corner_radius=8,
            text_color=TEXT_PRIMARY,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            command=self.destroy,
        ).grid(row=0, column=1, sticky="e")


class LinkPipeApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("LinkPipe")
        self.geometry("760x580")
        self.minsize(640, 480)
        self.configure(fg_color=BG_BLACK)

        app_dir = get_app_dir()
        self.help_file = os.path.join(app_dir, "help.txt")
        self.settings_file = os.path.join(app_dir, "settings.json")
        self.process = None
        self.settings_window = None

        # Load saved settings or use defaults
        settings = self._load_settings()
        default_downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        saved_dir = settings.get("download_dir", default_downloads)
        self.download_dir = saved_dir if os.path.isdir(saved_dir) else default_downloads
        self.initial_format = settings.get("format", "Best Quality (MP4)")
        self.embed_metadata_var = ctk.BooleanVar(value=bool(settings.get("embed_metadata", True)))
        self.embed_art_var = ctk.BooleanVar(value=bool(settings.get("embed_art", True)))

        self._ensure_help_file()
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_settings(self):
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (OSError, json.JSONDecodeError):
                pass
        return {}

    def _save_settings(self):
        data = {
            "download_dir": self.download_dir,
            "format": self.format_var.get(),
            "embed_metadata": self.embed_metadata_var.get(),
            "embed_art": self.embed_art_var.get(),
        }
        try:
            with open(self.settings_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except OSError:
            pass

    def _on_close(self):
        self._save_settings()
        self.destroy()

    def _ensure_help_file(self):
        """Create a starter help.txt next to the app if one doesn't exist yet."""
        if not os.path.exists(self.help_file):
            default_text = (
                "LinkPipe — Help & Notes\n"
                "=======================\n\n"
                "Feel free to edit this file! Open it anytime from Settings -> Open Help File.\n\n"
                "Quick Tips:\n"
                "- Paste any video or playlist URL into the box at the top.\n"
                "- Choose 'Audio Only (MP3)' with both Metadata & Cover Art checked in Settings for Spotify Local Files.\n"
                "- Click Browse to change where files are saved.\n"
                "- Settings are saved automatically in settings.json.\n"
            )
            try:
                with open(self.help_file, "w", encoding="utf-8") as f:
                    f.write(default_text)
            except OSError:
                pass

    def _open_help(self):
        """Open help.txt in the default Windows text editor (Notepad)."""
        self._ensure_help_file()
        try:
            if os.name == "nt":
                os.startfile(self.help_file)
            else:
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", self.help_file])
        except Exception as e:
            messagebox.showerror("Cannot Open Help File", f"Could not open help.txt:\n{e}")

    def _open_settings(self):
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.settings_window.focus()
            return
        self.settings_window = SettingsDialog(self)

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # --- Header Bar ---
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=24, pady=(20, 12), sticky="ew")

        ctk.CTkLabel(
            header,
            text="LinkPipe",
            font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
            text_color=TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Paste a video or playlist link to download",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=TEXT_MUTED,
        ).pack(anchor="w")

        # --- Main Controls Card ---
        card = ctk.CTkFrame(
            self,
            corner_radius=14,
            fg_color=CARD_BG,
            border_width=1,
            border_color=CARD_BORDER,
        )
        card.grid(row=1, column=0, padx=24, pady=(0, 14), sticky="ew")
        card.grid_columnconfigure(1, weight=1)

        # URL row
        ctk.CTkLabel(
            card,
            text="URL",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, padx=(20, 14), pady=(20, 12), sticky="w")

        self.url_entry = ctk.CTkEntry(
            card,
            height=40,
            corner_radius=8,
            fg_color=INPUT_BG,
            border_color=CARD_BORDER,
            text_color=TEXT_PRIMARY,
            placeholder_text="https://www.youtube.com/watch?v=...",
            placeholder_text_color=TEXT_PLACEHOLDER,
            font=ctk.CTkFont(family="Segoe UI", size=13),
        )
        self.url_entry.grid(row=0, column=1, padx=(0, 20), pady=(20, 12), sticky="ew")

        # Format row
        ctk.CTkLabel(
            card,
            text="Format",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=1, column=0, padx=(20, 14), pady=(0, 12), sticky="w")

        valid_formats = [
            "Best Quality (MP4)",
            "1080p (MP4)",
            "720p (MP4)",
            "Audio Only (MP3)",
        ]
        if self.initial_format not in valid_formats:
            self.initial_format = valid_formats[0]

        self.format_var = ctk.StringVar(value=self.initial_format)
        self.format_menu = ctk.CTkOptionMenu(
            card,
            variable=self.format_var,
            height=36,
            corner_radius=8,
            fg_color=INPUT_BG,
            button_color=MENU_BTN_BG,
            button_hover_color=MENU_BTN_HOVER,
            text_color=TEXT_PRIMARY,
            dropdown_fg_color=BG_BLACK,
            dropdown_hover_color=MENU_BTN_HOVER,
            dropdown_text_color=TEXT_PRIMARY,
            font=ctk.CTkFont(family="Segoe UI", size=13),
            values=valid_formats,
            command=lambda _: self._save_settings(),
        )
        self.format_menu.grid(row=1, column=1, padx=(0, 20), pady=(0, 12), sticky="w")

        # Save To row
        ctk.CTkLabel(
            card,
            text="Save To",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=2, column=0, padx=(20, 14), pady=(0, 20), sticky="w")

        folder_row = ctk.CTkFrame(card, fg_color="transparent")
        folder_row.grid(row=2, column=1, padx=(0, 20), pady=(0, 20), sticky="ew")
        folder_row.grid_columnconfigure(0, weight=1)

        self.folder_label = ctk.CTkEntry(
            folder_row,
            height=36,
            corner_radius=8,
            fg_color=INPUT_BG,
            border_color=CARD_BORDER,
            text_color=TEXT_PRIMARY,
            font=ctk.CTkFont(family="Segoe UI", size=12),
        )
        self.folder_label.insert(0, self.download_dir)
        self.folder_label.configure(state="readonly")
        self.folder_label.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.browse_btn = ctk.CTkButton(
            folder_row,
            text="Browse...",
            width=96,
            height=36,
            corner_radius=8,
            fg_color=BUTTON_SECONDARY,
            hover_color=BUTTON_SECONDARY_HOVER,
            border_width=1,
            border_color=CARD_BORDER,
            text_color=TEXT_PRIMARY,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            command=self._choose_folder,
        )
        self.browse_btn.grid(row=0, column=1)

        # --- Action Bar (compact Download / Cancel buttons) ---
        action_bar = ctk.CTkFrame(self, fg_color="transparent")
        action_bar.grid(row=2, column=0, padx=24, pady=(0, 12), sticky="ew")
        action_bar.grid_columnconfigure(2, weight=1)

        self.download_btn = ctk.CTkButton(
            action_bar,
            text="Download",
            width=104,
            height=32,
            corner_radius=8,
            text_color=TEXT_PRIMARY,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            command=self._start_download,
        )
        self.download_btn.grid(row=0, column=0, padx=(0, 8))

        self.cancel_btn = ctk.CTkButton(
            action_bar,
            text="Cancel",
            width=76,
            height=32,
            corner_radius=8,
            fg_color="#a93226",
            hover_color="#7b241c",
            text_color=TEXT_PRIMARY,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            state="disabled",
            command=self._cancel_download,
        )
        self.cancel_btn.grid(row=0, column=1)

        self.status_label = ctk.CTkLabel(
            action_bar,
            text="Ready",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=TEXT_MUTED,
        )
        self.status_label.grid(row=0, column=2, sticky="e")

        # --- Output Log Card ---
        log_card = ctk.CTkFrame(
            self,
            corner_radius=14,
            fg_color=CARD_BG,
            border_width=1,
            border_color=CARD_BORDER,
        )
        log_card.grid(row=3, column=0, padx=24, pady=(0, 10), sticky="nsew")
        log_card.grid_columnconfigure(0, weight=1)
        log_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            log_card,
            text="Output Log",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, padx=16, pady=(12, 6), sticky="w")

        self.log_box = ctk.CTkTextbox(
            log_card,
            corner_radius=8,
            font=ctk.CTkFont(family="Consolas", size=11),
            fg_color=BG_BLACK,
            text_color=TEXT_PRIMARY,
            border_width=1,
            border_color=CARD_BORDER,
        )
        self.log_box.grid(row=1, column=0, padx=14, pady=(0, 14), sticky="nsew")
        self.log_box.configure(state="disabled")

        # --- Footer Bar (Settings Cog on Bottom Right) ---
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=4, column=0, padx=24, pady=(0, 14), sticky="ew")
        footer.grid_columnconfigure(0, weight=1)

        self.settings_btn = ctk.CTkButton(
            footer,
            text="⚙",
            width=34,
            height=34,
            corner_radius=8,
            fg_color=BUTTON_SECONDARY,
            hover_color=BUTTON_SECONDARY_HOVER,
            border_width=1,
            border_color=CARD_BORDER,
            text_color=TEXT_PRIMARY,
            font=ctk.CTkFont(family="Segoe UI Symbol", size=16),
            command=self._open_settings,
        )
        self.settings_btn.grid(row=0, column=1, sticky="e")

    def _choose_folder(self):
        selected = filedialog.askdirectory(initialdir=self.download_dir)
        if selected:
            self.download_dir = selected
            self.folder_label.configure(state="normal")
            self.folder_label.delete(0, "end")
            self.folder_label.insert(0, selected)
            self.folder_label.configure(state="readonly")
            self._save_settings()

    def _log(self, text):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", text + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _set_status(self, text):
        self.status_label.configure(text=text)

    def _build_command(self, url, fmt):
        output_template = os.path.join(self.download_dir, "%(title)s.%(ext)s")
        cmd = ["yt-dlp", "--newline", "-o", output_template]
        if imageio_ffmpeg is not None:
            cmd += ["--ffmpeg-location", imageio_ffmpeg.get_ffmpeg_exe()]

        if fmt == "Best Quality (MP4)":
            cmd += ["-f", "bv*+ba/b", "--merge-output-format", "mp4"]
        elif fmt == "1080p (MP4)":
            cmd += ["-f", "bv*[height<=1080]+ba/b[height<=1080]", "--merge-output-format", "mp4"]
        elif fmt == "720p (MP4)":
            cmd += ["-f", "bv*[height<=720]+ba/b[height<=720]", "--merge-output-format", "mp4"]
        elif fmt == "Audio Only (MP3)":
            cmd += ["-x", "--audio-format", "mp3", "--audio-quality", "0"]

        if self.embed_metadata_var.get():
            cmd.append("--embed-metadata")

        if self.embed_art_var.get():
            cmd += ["--embed-thumbnail", "--convert-thumbnails", "jpg"]

        cmd.append(url)
        return cmd

    def _start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Missing URL", "Please enter a video or playlist URL.")
            return

        self._save_settings()
        self.download_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self._set_status("Downloading...")

        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

        cmd = self._build_command(url, self.format_var.get())
        self._log(f"Running: {' '.join(cmd)}\n")

        thread = threading.Thread(target=self._run_process, args=(cmd,), daemon=True)
        thread.start()

    def _run_process(self, cmd):
        startupinfo = None
        if os.name == "nt":
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

        try:
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                startupinfo=startupinfo,
            )

            for line in self.process.stdout:
                self.after(0, self._log, line.rstrip())

            self.process.wait()
            if self.process.returncode == 0:
                self.after(0, self._log, "\n[Done] Download finished successfully.")
                self.after(0, self._set_status, "Finished")
            elif self.process.returncode is not None:
                self.after(0, self._log, f"\n[Stopped] Exit code: {self.process.returncode}")
                self.after(0, self._set_status, "Stopped")
        except FileNotFoundError:
            self.after(0, self._log, "[Error] yt-dlp not found. Make sure it is installed and on your PATH.")
            self.after(0, self._set_status, "Error: yt-dlp not found")
        except Exception as e:
            self.after(0, self._log, f"[Error] {e}")
            self.after(0, self._set_status, "Error")
        finally:
            self.process = None
            self.after(0, self._reset_buttons)

    def _cancel_download(self):
        if self.process:
            self.process.terminate()
            self._log("\n[Cancelling] Terminating download...")
            self._set_status("Cancelling...")

    def _reset_buttons(self):
        self.download_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")


if __name__ == "__main__":
    app = LinkPipeApp()
    app.mainloop()
