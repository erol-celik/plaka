# Plaka Tanima (License Plate Recognition)

A real-time Turkish license plate recognition system built with Flask, OpenCV, and EasyOCR. It captures a live camera feed, detects license plates using a two-stage (plate area -> character area) computer vision pipeline, tracks the detected plate across frames, and reads the plate text with OCR. Results are streamed to a simple web UI as an MJPEG video feed with a live status indicator.

## Features

- Live camera capture with a dedicated reader thread
- Two-stage plate detection: outer plate bounding box, then an isolated character region for higher OCR accuracy
- Lightweight object tracking (MOSSE/KCF) to avoid re-running detection on every frame
- OCR via EasyOCR with a Turkish plate format validator (`^\d{2}[A-Z]{1,3}\d{2,4}$`)
- MJPEG video stream and a JSON status endpoint, rendered in a minimal browser UI
- Optional CPU core affinity pinning to separate camera, detection, and OCR workloads

## Requirements

- Python 3.10+
- A connected camera (webcam or USB camera)
- The following Python packages (no lock file is currently provided in this repo):
  - `opencv-python` (or `opencv-contrib-python` for extra tracker support)
  - `easyocr`
  - `torch`
  - `flask`
  - `numpy`

Install them, for example:

```bash
pip install opencv-python easyocr torch flask numpy
```

> Note: this repository does not yet include a `requirements.txt` or `pyproject.toml`. Consider adding one to pin exact versions.

## Usage

1. Make sure a camera is connected and its index matches `KAMERA_INDEX` in `config.py` (default `0`).
2. Start the application:

   ```bash
   python app.py
   ```

3. Open a browser at `http://localhost:5000` (or the host/port configured in `config.py`).
4. The page shows the live camera feed with detection overlays, a status indicator, and the last recognized plate.

## Configuration

All tunable parameters live in `config.py`, including:

- Camera settings (index, resolution, FPS)
- CPU core affinity assignments
- OCR frequency and confidence threshold
- Plate detection thresholds (size, aspect ratio, area, brightness, solidity)
- Tracker loss threshold
- Flask host/port
- Overlay box colors

## Project Structure

```
app.py        # Flask app, video streaming, and the detection/OCR worker threads
camera.py     # Camera capture thread
detector.py   # Plate detection, perspective correction, character isolation, tracking
ocr.py        # OCR preprocessing and text recognition/validation
config.py     # All configuration constants
templates/    # Web UI (index.html)
```

## License

No license file is currently included in this repository. Until a license is added, all rights are reserved by the author and the code should not be reused or redistributed without permission. Consider adding a `LICENSE` file (e.g. MIT, Apache-2.0) if you intend to share or open-source this project.
