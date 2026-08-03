"""
Tkinter GUI for the media format converter.
"""

import os
import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox

import av_converter
import image_converter
from file_signature import check_mismatch
from i18n import T

IMAGE_FILETYPES = [("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.tif *.webp *.ico"), ("All files", "*.*")]
AUDIO_FILETYPES = [("Audio files", "*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.aiff *.opus"), ("All files", "*.*")]
VIDEO_FILETYPES = [("Video files", "*.mp4 *.mkv *.mov *.avi *.webm *.flv"), ("All files", "*.*")]
ALL_MEDIA_FILETYPES = [
    (
        "Media files",
        "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.tif *.webp *.ico "
        "*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.aiff *.opus "
        "*.mp4 *.mkv *.mov *.avi *.webm *.flv",
    ),
    ("All files", "*.*"),
]


class ConverterApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.files = {}  # path -> check_mismatch() result dict
        self.output_dir = tk.StringVar(value=str(Path.home() / "converted"))
        self.log_queue = queue.Queue()
        self._converting = False

        self._build_widgets()
        self._poll_log_queue()
        self.root.after(200, self._check_ffmpeg)

    # ------------------------------------------------------------------
    # Widget construction
    # ------------------------------------------------------------------
    def _build_widgets(self):
        self.root.title(T("app_title"))
        self.root.geometry("980x680")
        self.root.minsize(820, 560)

        top = ttk.Frame(self.root, padding=8)
        top.pack(fill="x")

        self.lang_label = ttk.Label(top, text=T("menu_language"))
        self.lang_label.pack(side="left")
        self.lang_var = tk.StringVar(value="EN")
        lang_combo = ttk.Combobox(
            top, textvariable=self.lang_var, values=["EN", "JA"], width=5, state="readonly"
        )
        lang_combo.pack(side="left", padx=(4, 0))
        lang_combo.bind("<<ComboboxSelected>>", self._on_language_change)

        self.title_label = ttk.Label(top, text=T("app_title"), font=("", 13, "bold"))
        self.title_label.pack(side="left", padx=16)

        # --- file list toolbar ---
        toolbar = ttk.Frame(self.root, padding=(8, 0))
        toolbar.pack(fill="x")

        self.btn_add = ttk.Button(toolbar, text=T("add_files"), command=self._add_files)
        self.btn_add.pack(side="left")
        self.btn_remove = ttk.Button(toolbar, text=T("remove_selected"), command=self._remove_selected)
        self.btn_remove.pack(side="left", padx=4)
        self.btn_clear = ttk.Button(toolbar, text=T("clear_all"), command=self._clear_all)
        self.btn_clear.pack(side="left")

        # --- file list ---
        columns = ("file", "ext", "category", "detected", "status")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=10)
        for col in columns:
            self.tree.heading(col, text="")
        self._refresh_tree_headings()
        self.tree.column("file", width=320, anchor="w")
        self.tree.column("ext", width=70, anchor="center")
        self.tree.column("category", width=90, anchor="center")
        self.tree.column("detected", width=110, anchor="center")
        self.tree.column("status", width=130, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=8, pady=(4, 8))
        self.tree.tag_configure("mismatch", background="#fff2cc")
        self.tree.tag_configure("unknown", background="#f0f0f0")

        # --- output folder ---
        out_frame = ttk.Frame(self.root, padding=(8, 0))
        out_frame.pack(fill="x")
        self.output_label = ttk.Label(out_frame, text=T("output_folder"))
        self.output_label.pack(side="left")
        ttk.Entry(out_frame, textvariable=self.output_dir, width=60).pack(side="left", padx=4, fill="x", expand=True)
        self.btn_browse = ttk.Button(out_frame, text=T("browse"), command=self._browse_output)
        self.btn_browse.pack(side="left")

        # --- settings notebook ---
        self.notebook = ttk.Notebook(self.root, padding=8)
        self.notebook.pack(fill="x", padx=8, pady=4)
        self._build_image_tab()
        self._build_audio_tab()
        self._build_video_tab()

        # --- convert button + progress ---
        action = ttk.Frame(self.root, padding=8)
        action.pack(fill="x")
        self.btn_convert = ttk.Button(action, text=T("convert_all"), command=self._on_convert_clicked)
        self.btn_convert.pack(side="left")
        self.progress = ttk.Progressbar(action, mode="determinate")
        self.progress.pack(side="left", fill="x", expand=True, padx=8)

        # --- log ---
        log_frame = ttk.LabelFrame(self.root, text=T("log_title"), padding=4)
        log_frame.pack(fill="both", expand=False, padx=8, pady=(0, 8))
        self.log_text = tk.Text(log_frame, height=8, state="disabled", wrap="word")
        self.log_text.pack(fill="both", expand=True)

        self.status_var = tk.StringVar(value=T("ready"))
        ttk.Label(self.root, textvariable=self.status_var, anchor="w", padding=(8, 2)).pack(fill="x")

    def _build_image_tab(self):
        frame = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(frame, text=T("tab_image"))
        self.image_tab = frame

        self.image_format_var = tk.StringVar(value="PNG")
        self.image_format_label = ttk.Label(frame, text=T("target_format"))
        self.image_format_label.grid(row=0, column=0, sticky="w", pady=2)
        ttk.Combobox(
            frame, textvariable=self.image_format_var,
            values=image_converter.TARGET_FORMATS, state="readonly", width=10,
        ).grid(row=0, column=1, sticky="w")

        self.image_quality_label = ttk.Label(frame, text=T("quality"))
        self.image_quality_label.grid(row=1, column=0, sticky="w", pady=2)
        self.image_quality_var = tk.IntVar(value=90)
        ttk.Scale(frame, from_=1, to=100, variable=self.image_quality_var, orient="horizontal").grid(
            row=1, column=1, sticky="we", padx=4
        )
        ttk.Label(frame, textvariable=self.image_quality_var).grid(row=1, column=2, sticky="w")

        self.png_level_label = ttk.Label(frame, text=T("png_level"))
        self.png_level_label.grid(row=2, column=0, sticky="w", pady=2)
        self.png_level_var = tk.IntVar(value=6)
        ttk.Spinbox(frame, from_=0, to=9, textvariable=self.png_level_var, width=5).grid(
            row=2, column=1, sticky="w"
        )

        self.webp_lossless_var = tk.BooleanVar(value=False)
        self.webp_lossless_check = ttk.Checkbutton(
            frame, text=T("webp_lossless"), variable=self.webp_lossless_var
        )
        self.webp_lossless_check.grid(row=3, column=0, columnspan=2, sticky="w", pady=2)

        frame.columnconfigure(1, weight=1)

    def _build_audio_tab(self):
        frame = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(frame, text=T("tab_audio"))
        self.audio_tab = frame

        self.audio_format_var = tk.StringVar(value="MP3")
        self.audio_format_label = ttk.Label(frame, text=T("target_format"))
        self.audio_format_label.grid(row=0, column=0, sticky="w", pady=2)
        ttk.Combobox(
            frame, textvariable=self.audio_format_var,
            values=av_converter.AUDIO_TARGET_FORMATS, state="readonly", width=10,
        ).grid(row=0, column=1, sticky="w")

        self.audio_bitrate_label = ttk.Label(frame, text=T("bitrate"))
        self.audio_bitrate_label.grid(row=1, column=0, sticky="w", pady=2)
        self.audio_bitrate_var = tk.StringVar(value="192")
        ttk.Combobox(
            frame, textvariable=self.audio_bitrate_var,
            values=["96", "128", "160", "192", "256", "320"], state="readonly", width=10,
        ).grid(row=1, column=1, sticky="w")

        self.flac_level_label = ttk.Label(frame, text=T("flac_level"))
        self.flac_level_label.grid(row=2, column=0, sticky="w", pady=2)
        self.flac_level_var = tk.IntVar(value=5)
        ttk.Spinbox(frame, from_=0, to=8, textvariable=self.flac_level_var, width=5).grid(
            row=2, column=1, sticky="w"
        )

        frame.columnconfigure(1, weight=1)

    def _build_video_tab(self):
        frame = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(frame, text=T("tab_video"))
        self.video_tab = frame

        self.container_var = tk.StringVar(value="MP4")
        self.container_label = ttk.Label(frame, text=T("container"))
        self.container_label.grid(row=0, column=0, sticky="w", pady=2)
        ttk.Combobox(
            frame, textvariable=self.container_var,
            values=av_converter.VIDEO_CONTAINERS, state="readonly", width=10,
        ).grid(row=0, column=1, sticky="w")

        self.video_codec_var = tk.StringVar(value="H264")
        self.video_codec_label = ttk.Label(frame, text=T("video_codec"))
        self.video_codec_label.grid(row=1, column=0, sticky="w", pady=2)
        ttk.Combobox(
            frame, textvariable=self.video_codec_var,
            values=av_converter.VIDEO_CODECS, state="readonly", width=10,
        ).grid(row=1, column=1, sticky="w")

        self.crf_label = ttk.Label(frame, text=T("crf"))
        self.crf_label.grid(row=2, column=0, sticky="w", pady=2)
        self.crf_var = tk.IntVar(value=23)
        ttk.Scale(frame, from_=0, to=51, variable=self.crf_var, orient="horizontal").grid(
            row=2, column=1, sticky="we", padx=4
        )
        ttk.Label(frame, textvariable=self.crf_var).grid(row=2, column=2, sticky="w")

        self.preset_label = ttk.Label(frame, text=T("preset"))
        self.preset_label.grid(row=3, column=0, sticky="w", pady=2)
        self.preset_var = tk.StringVar(value="medium")
        ttk.Combobox(
            frame, textvariable=self.preset_var,
            values=av_converter.PRESETS, state="readonly", width=10,
        ).grid(row=3, column=1, sticky="w")

        self.video_audio_codec_label = ttk.Label(frame, text=T("audio_codec"))
        self.video_audio_codec_label.grid(row=4, column=0, sticky="w", pady=2)
        self.video_audio_codec_var = tk.StringVar(value="AAC")
        ttk.Combobox(
            frame, textvariable=self.video_audio_codec_var,
            values=av_converter.VIDEO_AUDIO_CODECS, state="readonly", width=10,
        ).grid(row=4, column=1, sticky="w")

        self.video_audio_bitrate_label = ttk.Label(frame, text=T("audio_bitrate"))
        self.video_audio_bitrate_label.grid(row=5, column=0, sticky="w", pady=2)
        self.video_audio_bitrate_var = tk.StringVar(value="192")
        ttk.Combobox(
            frame, textvariable=self.video_audio_bitrate_var,
            values=["96", "128", "160", "192", "256", "320"], state="readonly", width=10,
        ).grid(row=5, column=1, sticky="w")

        frame.columnconfigure(1, weight=1)

    # ------------------------------------------------------------------
    # Language switching
    # ------------------------------------------------------------------
    def _on_language_change(self, _event=None):
        T.lang = "ja" if self.lang_var.get() == "JA" else "en"
        self._retranslate()

    def _retranslate(self):
        self.root.title(T("app_title"))
        self.title_label.config(text=T("app_title"))
        self.lang_label.config(text=T("menu_language"))
        self.btn_add.config(text=T("add_files"))
        self.btn_remove.config(text=T("remove_selected"))
        self.btn_clear.config(text=T("clear_all"))
        self.output_label.config(text=T("output_folder"))
        self.btn_browse.config(text=T("browse"))
        self.btn_convert.config(text=T("convert_all"))
        self._refresh_tree_headings()
        self._refresh_tree_rows()

        self.notebook.tab(self.image_tab, text=T("tab_image"))
        self.notebook.tab(self.audio_tab, text=T("tab_audio"))
        self.notebook.tab(self.video_tab, text=T("tab_video"))

        self.image_format_label.config(text=T("target_format"))
        self.image_quality_label.config(text=T("quality"))
        self.png_level_label.config(text=T("png_level"))
        self.webp_lossless_check.config(text=T("webp_lossless"))

        self.audio_format_label.config(text=T("target_format"))
        self.audio_bitrate_label.config(text=T("bitrate"))
        self.flac_level_label.config(text=T("flac_level"))

        self.container_label.config(text=T("container"))
        self.video_codec_label.config(text=T("video_codec"))
        self.crf_label.config(text=T("crf"))
        self.preset_label.config(text=T("preset"))
        self.video_audio_codec_label.config(text=T("audio_codec"))
        self.video_audio_bitrate_label.config(text=T("audio_bitrate"))

        if not self._converting:
            self.status_var.set(T("ready"))

    def _refresh_tree_headings(self):
        self.tree.heading("file", text=T("col_file"))
        self.tree.heading("ext", text=T("col_ext"))
        self.tree.heading("category", text=T("col_category"))
        self.tree.heading("detected", text=T("col_detected"))
        self.tree.heading("status", text=T("col_status"))

    def _refresh_tree_rows(self):
        for path, info in self.files.items():
            status_text, tag = self._status_for(info)
            self.tree.item(
                path,
                values=(
                    Path(path).name,
                    Path(path).suffix.lower(),
                    info["category"] or "-",
                    info["detected"] or "-",
                    status_text,
                ),
                tags=(tag,) if tag else (),
            )

    def _status_for(self, info):
        if info["mismatch"]:
            return T("status_mismatch"), "mismatch"
        if info["detected"] is None:
            return T("status_unknown"), "unknown"
        return T("status_ok"), None

    # ------------------------------------------------------------------
    # File list actions
    # ------------------------------------------------------------------
    def _add_files(self):
        paths = filedialog.askopenfilenames(filetypes=ALL_MEDIA_FILETYPES)
        if not paths:
            return
        mismatched_any = False
        for path in paths:
            if path in self.files:
                continue
            info = check_mismatch(path)
            self.files[path] = info
            status_text, tag = self._status_for(info)
            self.tree.insert(
                "", "end", iid=path,
                values=(
                    Path(path).name,
                    Path(path).suffix.lower(),
                    info["category"] or "-",
                    info["detected"] or "-",
                    status_text,
                ),
                tags=(tag,) if tag else (),
            )
            if info["mismatch"]:
                mismatched_any = True
        if mismatched_any:
            messagebox.showwarning(T("mismatch_warning_title"), T("mismatch_warning_body"))

    def _remove_selected(self):
        for item in self.tree.selection():
            self.tree.delete(item)
            self.files.pop(item, None)

    def _clear_all(self):
        self.tree.delete(*self.tree.get_children())
        self.files.clear()

    def _browse_output(self):
        chosen = filedialog.askdirectory(title=T("select_output_folder"))
        if chosen:
            self.output_dir.set(chosen)

    # ------------------------------------------------------------------
    # ffmpeg availability check
    # ------------------------------------------------------------------
    def _check_ffmpeg(self):
        if not av_converter.check_ffmpeg_available():
            messagebox.showwarning(T("ffmpeg_missing_title"), T("ffmpeg_missing_body"))

    # ------------------------------------------------------------------
    # Conversion
    # ------------------------------------------------------------------
    def _on_convert_clicked(self):
        if self._converting:
            return
        if not self.files:
            messagebox.showinfo(T("app_title"), T("no_files"))
            return

        warnings = self._build_warning_lines()
        message = "\n".join(warnings) + "\n\n" + T("confirm_proceed") if warnings else T("confirm_proceed")
        if not messagebox.askyesno(T("confirm_title"), message):
            return

        os.makedirs(self.output_dir.get(), exist_ok=True)
        self._converting = True
        self.btn_convert.config(state="disabled")
        self.progress.config(value=0, maximum=len(self.files))
        thread = threading.Thread(target=self._convert_worker, daemon=True)
        thread.start()

    def _build_warning_lines(self):
        categories_present = {info["category"] for info in self.files.values() if info["category"]}
        lines = []

        if "image" in categories_present:
            fmt = self.image_format_var.get()
            lossless = image_converter.is_lossless(fmt, self.webp_lossless_var.get())
            key = "confirm_lossless" if lossless else "confirm_lossy"
            lines.append(T(key, fmt=f"Image/{fmt}"))

        if "audio" in categories_present:
            fmt = self.audio_format_var.get()
            lossless = av_converter.audio_is_lossless(fmt)
            key = "confirm_lossless" if lossless else "confirm_lossy"
            lines.append(T(key, fmt=f"Audio/{fmt}"))

        if "video" in categories_present:
            codec = self.video_codec_var.get()
            crf = self.crf_var.get()
            if codec == "COPY":
                pass  # stream copy: no re-encoding, nothing to warn about
            else:
                lossless = av_converter.video_is_lossless(codec, crf)
                key = "confirm_lossless" if lossless else "confirm_lossy"
                lines.append(T(key, fmt=f"Video/{codec}"))

        return lines

    def _convert_worker(self):
        done = 0
        for path, info in list(self.files.items()):
            name = Path(path).name
            self._log(T("converting", name=name))
            try:
                category = info["category"]
                if category == "image":
                    self._convert_one_image(path)
                elif category == "audio":
                    self._convert_one_audio(path)
                elif category == "video":
                    self._convert_one_video(path)
                else:
                    self._log(T("skip_unknown", name=name))
            except Exception as exc:  # noqa: BLE001 - surface all errors to the log
                self._log(T("error_on_file", name=name, error=str(exc)))
            done += 1
            self.log_queue.put(("progress", done))
        self.log_queue.put(("finished", None))

    def _unique_dst(self, src_path, ext):
        base = Path(src_path).stem
        out_dir = Path(self.output_dir.get())
        candidate = out_dir / f"{base}{ext}"
        n = 1
        while candidate.exists():
            candidate = out_dir / f"{base}_{n}{ext}"
            n += 1
        return str(candidate)

    def _convert_one_image(self, path):
        fmt = self.image_format_var.get()
        ext = image_converter.EXT_FOR_FORMAT[fmt]
        dst = self._unique_dst(path, ext)
        image_converter.convert_image(
            path, dst, fmt,
            quality=self.image_quality_var.get(),
            png_compress_level=self.png_level_var.get(),
            webp_lossless=self.webp_lossless_var.get(),
        )

    def _convert_one_audio(self, path):
        fmt = self.audio_format_var.get()
        ext = av_converter.AUDIO_EXT_MAP[fmt]
        dst = self._unique_dst(path, ext)
        cmd = av_converter.build_audio_command(
            path, dst, fmt,
            bitrate_kbps=int(self.audio_bitrate_var.get()),
            flac_level=self.flac_level_var.get(),
        )
        av_converter.run_command(cmd, on_line=lambda line: self.log_queue.put(("log", line)))

    def _convert_one_video(self, path):
        container = self.container_var.get()
        ext = av_converter.CONTAINER_EXT[container]
        dst = self._unique_dst(path, ext)
        cmd = av_converter.build_video_command(
            path, dst,
            video_codec=self.video_codec_var.get(),
            crf=self.crf_var.get(),
            preset=self.preset_var.get(),
            audio_codec=self.video_audio_codec_var.get(),
            audio_bitrate_kbps=int(self.video_audio_bitrate_var.get()),
        )
        av_converter.run_command(cmd, on_line=lambda line: self.log_queue.put(("log", line)))

    def _log(self, text):
        self.log_queue.put(("log", text))

    def _poll_log_queue(self):
        try:
            while True:
                kind, payload = self.log_queue.get_nowait()
                if kind == "log":
                    self.log_text.config(state="normal")
                    self.log_text.insert("end", payload + "\n")
                    self.log_text.see("end")
                    self.log_text.config(state="disabled")
                elif kind == "progress":
                    self.progress.config(value=payload)
                elif kind == "finished":
                    self._converting = False
                    self.btn_convert.config(state="normal")
                    self.status_var.set(T("done"))
        except queue.Empty:
            pass
        self.root.after(100, self._poll_log_queue)


def main():
    root = tk.Tk()
    try:
        style = ttk.Style()
        if "vista" in style.theme_names():
            style.theme_use("vista")
        elif "clam" in style.theme_names():
            style.theme_use("clam")
    except tk.TclError:
        pass
    ConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
