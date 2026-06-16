#!/usr/bin/env python3
"""Extract frames from a video file."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2


SUPPORTED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv", ".wmv", ".m4v"}


def extract_frames(
    video_path: Path,
    output_dir: Path,
    *,
    every_nth: int = 1,
    image_format: str = "png",
    prefix: str = "frame",
    start_frame: int = 0,
    max_frames: int | None = None,
) -> int:
    """
    Extract frames from a video.

    Returns the number of frames saved.
    """
    if every_nth < 1:
        raise ValueError("every_nth must be at least 1")

    video_path = video_path.resolve()
    if not video_path.is_file():
        raise FileNotFoundError(f"Video not found: {video_path}")

    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    print(f"Video: {video_path.name}")
    print(f"  Resolution: {width}x{height}")
    print(f"  FPS: {fps:.2f}" if fps else "  FPS: unknown")
    print(f"  Total frames: {total_frames}")
    print(f"  Output: {output_dir}")

    ext = image_format.lower().lstrip(".")
    if ext == "jpg":
        ext = "jpeg"

    saved = 0
    frame_index = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_index < start_frame:
            frame_index += 1
            continue

        if (frame_index - start_frame) % every_nth != 0:
            frame_index += 1
            continue

        if max_frames is not None and saved >= max_frames:
            break

        filename = f"{prefix}_{saved:06d}.{image_format.lower().lstrip('.')}"
        out_path = output_dir / filename

        if not cv2.imwrite(str(out_path), frame):
            cap.release()
            raise RuntimeError(f"Failed to write frame: {out_path}")

        saved += 1
        if saved % 50 == 0 or frame_index + 1 == total_frames:
            print(f"  Saved {saved} frame(s)...", end="\r")

        frame_index += 1

    cap.release()
    print(f"\nDone. Saved {saved} frame(s) to {output_dir}")
    return saved


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert a video file into individual image frames.",
    )
    parser.add_argument("video", type=Path, help="Path to the input video file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output directory (default: <video_name>_frames)",
    )
    parser.add_argument(
        "-n",
        "--every-nth",
        type=int,
        default=1,
        help="Save every Nth frame (default: 1 = all frames)",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=["png", "jpg", "jpeg"],
        default="png",
        help="Output image format (default: png)",
    )
    parser.add_argument(
        "-p",
        "--prefix",
        default="frame",
        help="Filename prefix for saved frames (default: frame)",
    )
    parser.add_argument(
        "--start",
        type=int,
        default=0,
        help="Start extracting from this frame index (default: 0)",
    )
    parser.add_argument(
        "--max-frames",
        type=int,
        default=None,
        help="Maximum number of frames to save",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    video_path: Path = args.video
    if video_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        print(
            f"Warning: '{video_path.suffix}' may not be supported. "
            f"Common formats: {', '.join(sorted(SUPPORTED_EXTENSIONS))}",
            file=sys.stderr,
        )

    output_dir = args.output
    if output_dir is None:
        output_dir = video_path.parent / f"{video_path.stem}_frames"

    try:
        extract_frames(
            video_path,
            output_dir,
            every_nth=args.every_nth,
            image_format=args.format,
            prefix=args.prefix,
            start_frame=args.start,
            max_frames=args.max_frames,
        )
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
