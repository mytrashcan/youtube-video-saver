r"""Save a YouTube video as an MP4 in the current folder.

Requires Python 3.10+ and Node.js 22+ on PATH. Install the Python packages with:
    python -m pip install -U "yt-dlp[default]" imageio-ffmpeg

Usage:
    python save_youtube.py "https://www.youtube.com/watch?v=VIDEO_ID"
    python save_youtube.py "https://youtu.be/VIDEO_ID" -o "C:\Videos"
"""

import argparse
import shutil
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Save one YouTube video as an MP4.")
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument("-o", "--output-dir", type=Path, default=Path.cwd())
    args = parser.parse_args()

    if shutil.which("node") is None:
        parser.error("Install Node.js 22 or later and make sure node is on PATH.")

    try:
        import imageio_ffmpeg
    except ImportError:
        parser.error('Install the dependencies with python -m pip install -U "yt-dlp[default]" imageio-ffmpeg')
    if find_spec("yt_dlp") is None:
        parser.error('Install yt-dlp with python -m pip install -U "yt-dlp[default]"')

    output_dir = args.output_dir.expanduser().resolve()
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    except (OSError, RuntimeError) as error:
        parser.exit(1, f"Could not prepare the download: {error}\n")

    command = [
        sys.executable, "-m", "yt_dlp",
        "--ignore-config",
        "--no-playlist",
        "--no-overwrites",
        "--windows-filenames",
        "--abort-on-unavailable-fragments",
        "--retries", "2",
        "--fragment-retries", "2",
        "--js-runtimes", "node",
        "--ffmpeg-location", ffmpeg_path,
        "--format", "bv[height<=1920][width<=1920][vcodec^=avc1]+ba[ext=m4a]/b[ext=mp4]",
        "--merge-output-format", "mp4",
        "--paths", str(output_dir),
        "--output", "%(title).160B [%(id)s].%(ext)s",
        "--print", "after_move:Saved to %(filepath)s",
        "--progress",
        "--",
        args.url,
    ]
    return subprocess.call(command)


if __name__ == "__main__":
    raise SystemExit(main())
