# Video to Frames

Extract individual image frames from a video file. Includes a command-line tool and a simple desktop GUI.

## Setup

```bash
cd Videotoframe
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## GUI (easiest)

```bash
python gui.py
```

1. Choose your video file
2. Pick an output folder (auto-filled by default)
3. Set options (every Nth frame, PNG/JPG, filename prefix)
4. Click **Extract Frames**

## Command line

```bash
# Extract all frames as PNG
python video_to_frames.py path/to/video.mp4

# Custom output folder
python video_to_frames.py video.mp4 -o ./my_frames

# Save every 10th frame as JPG
python video_to_frames.py video.mp4 -n 10 -f jpg

# Limit how many frames to save
python video_to_frames.py video.mp4 --max-frames 100
```

### Options

| Flag | Description |
|------|-------------|
| `-o`, `--output` | Output directory |
| `-n`, `--every-nth` | Save every Nth frame (default: 1) |
| `-f`, `--format` | `png`, `jpg`, or `jpeg` |
| `-p`, `--prefix` | Filename prefix (default: `frame`) |
| `--start` | Start at frame index |
| `--max-frames` | Max frames to save |

Frames are saved as `frame_000000.png`, `frame_000001.png`, etc.

## Supported formats

MP4, AVI, MOV, MKV, WebM, FLV, WMV, M4V (depends on OpenCV codecs on your system).
