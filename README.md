# fetch_metadata

Small utility to rename image and video files placed in the `base/` folder to timestamp-based filenames (using embedded metadata) and move them into `photos/`.

## Features
- Rename files to `YYYY-MM-DD_HH-MM-SS.ext` using metadata timestamps.
- Works with JPEG/JPG (EXIF `DateTime`), PNG (XMP `DateCreated`), and MP4/MOV (MediaInfo `encoded_date`).
- Appends a counter when a filename collision occurs (e.g. `(1)`).

## Requirements
- Python 3.8+
- System dependency: `MediaInfo` (required by `pymediainfo`)
  - macOS: `brew install mediainfo`
  - Debian/Ubuntu: `sudo apt install mediainfo`
  - Windows: download and install from https://mediaarea.net/en/MediaInfo

Python packages (see `requirements.txt`):

```
pip install -r requirements.txt
```

## Install
1. (Optional) Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install Python dependencies:

```bash
pip install -r requirements.txt
```

## Usage
1. Place files to process into the `base/` folder.
2. Ensure a `photos/` folder exists (the script moves files there).
3. Run the script:

```bash
python main.py
```

After running, processed files are moved into `photos/` and renamed. The script prints renamed files and any errors encountered per file.

## Behavior & Notes
- Supported formats: `.jpeg`, `.jpg`, `.png`, `.mp4`, `.mov`.
- JPEG/JPG: reads EXIF `DateTime` tag.
- PNG: expects XMP `DateCreated` inside the Adobe XMP block.
- MP4/MOV: uses `pymediainfo` to read the `encoded_date`.
- If metadata is missing or in an unexpected format, the file will raise an exception and be skipped (the script prints the error).
- The script uses `os.rename` to move files; running across different filesystems may require copy+unlink adjustments.

## Troubleshooting
- If you get errors about `MediaInfo` not found, install the system `mediainfo` package (see Requirements).
- If PNG files don't contain `XML:com.adobe.xmp` in `Pillow`'s `img.info`, XMP metadata might be absent or stored differently.

## Next steps (optional)
- Add automatic creation of `photos/` if missing and a dry-run option.
- Improve video timestamp parsing to be robust against different `pymediainfo` JSON formats.

## Files
- `main.py` — main script that performs parsing and renaming.
- `requirements.txt` — Python package dependencies.
- `README.md` — this file.

## License
MIT-style (no license file included). Back up your files before running.
