# breaktimer

A lightweight, cross-platform break reminder timer built with Python's bundled Tkinter GUI and zero external Python audio dependencies.

## Features

- **Cross-platform GUI:** Runs on Linux, Windows 11, and macOS with Python 3.12+ and Tkinter.
- **No-hassle installation:** Uses OS-native audio playback via `subprocess`—no `pygame`, `pygame-ce`, SDL, or compiler toolchains required during `pip install`.
- **Configurable intervals:** Set break intervals from 1 minute up to 4 hours.
- **Non-blocking alerts:** Plays the bundled `alert.mp3` (or a custom `.mp3`, `.wav`, or `.ogg` file) and pops up a self-dismissing "Time To Take A Break!" notification window.
- **Auto-rearming countdown:** Automatically restarts the timer after each alert, with Start / Pause / Resume controls.

## Requirements

- **Python:** 3.12 or newer (with Tkinter installed)
- **OS Audio Backend** (no extra Python packages needed):
  - **macOS:** `afplay` (built in)
  - **Windows 11:** PowerShell + `System.Windows.Media.MediaPlayer` (built in)
  - **Linux:** One of `ffplay`, `mpg123`, `cvlc`, `paplay`, or `aplay` on `PATH`
    - *Tip:* For `.mp3` playback on Linux, install `ffmpeg` (for `ffplay`), `mpg123`, or `vlc` (for `cvlc`).

## Installation

### Standard install

```bash
pip install breaktimer
```

### Editable / development install

#### Linux & macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools
python -m pip install -e ".[dev]"
```

#### Windows 11 (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools
python -m pip install -e ".[dev]"
```

> **Windows 11 copy-paste note:** When pasting multi-line blocks into PowerShell or Windows Terminal, the last line sometimes waits without executing until you press **Enter**. If the final command appears to hang, press **Enter** once or run the commands one line at a time.

## Usage

Run the application as a module:

```bash
python -m breaktimer
```

Or pass a custom alert sound:

```bash
python -m breaktimer --sound /path/to/alert.mp3
```

## Running Tests

The unit test suite mocks platform detection, `shutil.which`, and `subprocess.Popen`, so it runs quickly without requiring audio hardware:

```bash
pytest -q
```

## Project Layout

```text
breaktimer/
├── breaktimer/
│   ├── __init__.py
│   ├── __main__.py
│   ├── alert.mp3
│   ├── assets/
│   │   └── breaktimer.png
│   └── breaktimer.py
├── tests/
│   ├── test_assets.py
│   └── test_sound_player.py
├── pyproject.toml
├── README.md
└── LICENSE
```

## Troubleshooting

- **"No audio player found" on Linux:** Install an MP3-capable CLI player such as `mpg123` (`sudo apt install mpg123`) or `ffmpeg` (`sudo apt install ffmpeg`).
- **Windows PowerShell blocks `Activate.ps1`:** Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then re-run `.\.venv\Scripts\Activate.ps1`.
- **Linux missing Tkinter:** On Debian/Ubuntu, install `python3-tk` via `sudo apt install python3-tk`.
