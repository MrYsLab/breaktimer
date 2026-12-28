# BreakTimer

A lightweight, cross-platform desktop break reminder timer built with Python, Tkinter, and Pygame.

## Features

- Simple desktop GUI using standard-library `tkinter`
- Audio break alerts via `pygame`
- Editable package install (`python -m breaktimer`)
- Automated asset integrity tests with `pytest` (icon PNG header and SHA-256 audio consistency)
- GNOME desktop launcher support with proper Dock pinning (`StartupWMClass=breaktimer`)

## Requirements

- Python 3.12+ (tested on Python 3.14)
- `tkinter` (bundled on Windows/macOS; on Ubuntu/Debian install `python3-tk` if missing)
- `pygame`
- `pytest` (optional, for running tests)

## Installation

Clone the repository and enter it before creating your virtual environment:

```bash
git clone [https://github.com/](https://github.com/)<your-username>/breaktimer.git
cd breaktimer
```

Make sure your shell remains inside `breaktimer` (the directory containing `pyproject.toml`) for the steps below so `.venv` and `pip install -e ".[dev]"` target the repository rather than your home folder.

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip setuptools
pip install -e ".[dev]"
```

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools
pip install -e ".[dev]"
```

## Usage

Run the application from anywhere once installed in your virtual environment:

```bash
python -m breaktimer
```

## Linux (GNOME) Desktop Integration

To pin BreakTimer to the GNOME Dock with its own icon, create `~/.local/share/applications/breaktimer.desktop`:

```ini
[Desktop Entry]
Type=Application
Name=BreakTimer
Comment=Break Reminder timer
Exec=/path/to/breaktimer/.venv/bin/python -m breaktimer
Path=/path/to/breaktimer
Icon=/path/to/breaktimer/breaktimer/assets/breaktimer.png
Terminal=false
Categories=Utility;Clock;
StartupWMClass=breaktimer
StartupNotify=true
```

Then validate and refresh your desktop database:

```bash
desktop-file-validate ~/.local/share/applications/breaktimer.desktop
update-desktop-database ~/.local/share/applications
```

## Project Structure

```text
breaktimer/
├── breaktimer/
│   ├── __main__.py          # Entrypoint for `python -m breaktimer`
│   ├── alert.mp3            # Packaged alert sound
│   └── assets/
│       └── breaktimer.png   # Application icon
├── sounds/
│   └── alert.mp3            # Source copy verified against package asset
├── tests/
│   └── test_assets.py       # Asset existence, PNG header, and SHA-256 tests
├── pyproject.toml           # Build metadata, package-data, and pytest config
├── requirements.txt
├── .gitignore
└── README.md
```

## Running Tests

Run the test suite from the project root:

```bash
.venv/bin/pytest
```

On Windows:

```powershell
.\.venv\Scripts\pytest
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
