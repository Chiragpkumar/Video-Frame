#!/usr/bin/env python3
"""Simple GUI for extracting video frames."""

from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from video_to_frames import extract_frames


class VideoToFramesApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Video to Frames")
        self.root.minsize(480, 360)

        self.video_path = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.every_nth = tk.IntVar(value=1)
        self.image_format = tk.StringVar(value="png")
        self.prefix = tk.StringVar(value="frame")
        self.status = tk.StringVar(value="Select a video to get started.")

        self._build_ui()

    def _build_ui(self) -> None:
        padding = {"padx": 12, "pady": 6}
        frame = ttk.Frame(self.root, padding=12)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Video file").grid(row=0, column=0, sticky="w", **padding)
        ttk.Entry(frame, textvariable=self.video_path, width=48).grid(
            row=0, column=1, sticky="ew", **padding
        )
        ttk.Button(frame, text="Browse...", command=self._browse_video).grid(
            row=0, column=2, **padding
        )

        ttk.Label(frame, text="Output folder").grid(row=1, column=0, sticky="w", **padding)
        ttk.Entry(frame, textvariable=self.output_dir, width=48).grid(
            row=1, column=1, sticky="ew", **padding
        )
        ttk.Button(frame, text="Browse...", command=self._browse_output).grid(
            row=1, column=2, **padding
        )

        options = ttk.LabelFrame(frame, text="Options", padding=10)
        options.grid(row=2, column=0, columnspan=3, sticky="ew", padx=12, pady=8)

        ttk.Label(options, text="Every Nth frame").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Spinbox(options, from_=1, to=9999, textvariable=self.every_nth, width=8).grid(
            row=0, column=1, sticky="w", padx=8, pady=4
        )

        ttk.Label(options, text="Format").grid(row=0, column=2, sticky="w", padx=(24, 0), pady=4)
        ttk.Combobox(
            options,
            textvariable=self.image_format,
            values=["png", "jpg"],
            state="readonly",
            width=8,
        ).grid(row=0, column=3, sticky="w", padx=8, pady=4)

        ttk.Label(options, text="Filename prefix").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(options, textvariable=self.prefix, width=12).grid(
            row=1, column=1, sticky="w", padx=8, pady=4
        )

        self.extract_btn = ttk.Button(frame, text="Extract Frames", command=self._start_extract)
        self.extract_btn.grid(row=3, column=0, columnspan=3, pady=12)

        self.progress = ttk.Progressbar(frame, mode="indeterminate")
        self.progress.grid(row=4, column=0, columnspan=3, sticky="ew", padx=12)

        ttk.Label(frame, textvariable=self.status, wraplength=440).grid(
            row=5, column=0, columnspan=3, sticky="w", padx=12, pady=8
        )

        frame.columnconfigure(1, weight=1)

    def _browse_video(self) -> None:
        path = filedialog.askopenfilename(
            title="Select video",
            filetypes=[
                ("Video files", "*.mp4 *.avi *.mov *.mkv *.webm *.flv *.wmv *.m4v"),
                ("All files", "*.*"),
            ],
        )
        if path:
            self.video_path.set(path)
            video = Path(path)
            if not self.output_dir.get():
                self.output_dir.set(str(video.parent / f"{video.stem}_frames"))

    def _browse_output(self) -> None:
        path = filedialog.askdirectory(title="Select output folder")
        if path:
            self.output_dir.set(path)

    def _start_extract(self) -> None:
        video = self.video_path.get().strip()
        output = self.output_dir.get().strip()

        if not video:
            messagebox.showwarning("Missing video", "Please select a video file.")
            return
        if not output:
            messagebox.showwarning("Missing output", "Please choose an output folder.")
            return

        self.extract_btn.config(state=tk.DISABLED)
        self.progress.start(12)
        self.status.set("Extracting frames...")

        thread = threading.Thread(
            target=self._run_extract,
            args=(Path(video), Path(output)),
            daemon=True,
        )
        thread.start()

    def _run_extract(self, video: Path, output: Path) -> None:
        try:
            count = extract_frames(
                video,
                output,
                every_nth=max(1, self.every_nth.get()),
                image_format=self.image_format.get(),
                prefix=self.prefix.get() or "frame",
            )
            self.root.after(0, lambda: self._on_success(count, output))
        except Exception as exc:
            self.root.after(0, lambda: self._on_error(str(exc)))

    def _on_success(self, count: int, output: Path) -> None:
        self.progress.stop()
        self.extract_btn.config(state=tk.NORMAL)
        self.status.set(f"Saved {count} frame(s) to {output}")
        messagebox.showinfo("Complete", f"Saved {count} frame(s).\n\n{output}")

    def _on_error(self, message: str) -> None:
        self.progress.stop()
        self.extract_btn.config(state=tk.NORMAL)
        self.status.set(f"Error: {message}")
        messagebox.showerror("Error", message)


def main() -> None:
    root = tk.Tk()
    VideoToFramesApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
