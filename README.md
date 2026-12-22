# Plaka Tanıma (License Plate Recognition)

**English** · [Türkçe](README.tr.md)

A real-time Turkish license plate recognition system built with Flask, OpenCV and EasyOCR. It reads a live camera, finds the plate in two steps (plate area, then character area), tracks it across frames and reads the text with OCR. It was built to run on a Raspberry Pi. The result shows up on a simple web page with live video and a status indicator.

![A made-up plate on a drawn car, with the plate and its characters framed](docs/detect.png)

## Features

- Live camera capture in its own thread
- Two-step detection: the outer plate box first, then an isolated character area that OCR reads more accurately
- Light object tracking (MOSSE/KCF), so detection does not run on every frame
- EasyOCR with a check for the Turkish plate format (`^\d{2}[A-Z]{1,3}\d{2,4}$`)
- MJPEG video stream and a JSON status endpoint in the browser
- Optional CPU core pinning (Linux only) to keep camera, detection and OCR on separate cores

## Setup

You need Python 3.10+ and a connected camera.

```bash
git clone https://github.com/erol-celik/plaka.git
cd plaka
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

1. Make sure the camera number matches `KAMERA_INDEX` in `config.py` (default `0`).
2. Start the app:

   ```bash
   python app.py
   ```

3. Open `http://localhost:5000` (host and port are set in `config.py`).

## Configuration

Everything is in `config.py`: camera (index, resolution, FPS), CPU cores, OCR frequency and confidence threshold, plate detection thresholds, tracker loss threshold, Flask host and port, box colours.

## Project structure

```
app.py        # Flask app, video stream, detection and OCR threads
camera.py     # Camera thread
detector.py   # Plate detection, perspective correction, character area, tracking
ocr.py        # OCR preprocessing, reading and validation
config.py     # All settings
templates/    # Web page (index.html)
```

## License

All rights reserved.
