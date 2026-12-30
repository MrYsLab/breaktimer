# breaktimer

A lightweight, cross-platform break reminder timer built with Python's bundled Tkinter GUI and zero external Python audio dependencies.

This is an experiment using the qwen4-35b-a3b:ud-iq3-xxs AI model.

## Features

- **Cross-platform GUI:** Runs on Linux, Windows 11, and macOS with Python 3.12+ and Tkinter.
- **No-hassle installation:** Uses OS-native audio playback via `subprocess`—no `pygame`, `pygame-ce`, SDL, or compiler toolchains required during `pip install`.
- **Configurable intervals:** Set break intervals from 1 minute up to 4 hours.
- **Non-blocking alerts:** Plays the bundled `alert.mp3` (or a custom `.mp3`, `.wav`, or `.ogg` file) and pops up a self-dismissing "Time To Take A Break!" notification window.
- **Auto-rearming countdown:** Automatically restarts the timer after each alert, with Start / Pause / Resume controls.

## Requirements

- **Python:** 3.12 or newer (with Tkinter installed)
- **OS Audio Backend** (no extra Python packages needed):
  - **macOS:** `afplay` (built in; real-hardware macOS testing is best-effort)
  - **Windows 11:** PowerShell + `System.Windows.Media.MediaPlayer` (built in)
  - **Linux:** Install `mpg123` (or `ffplay` from `ffmpeg`) for `.mp3` playback, and `python3-tk` if Tkinter is not already installed.
- **Ubuntu Prerequisites:**

```bash
sudo apt-get update && sudo apt-get install -y mpg123 python3-tk
```

## Tested Environments

Verified on desktop Linux, Windows 11, and macOS, including a QEMU guest running Ubuntu 26.04 LTS after installing `mpg123` for `.mp3` alert playback. Other distributions and VM setups may work as well, provided an MP3-capable player (`mpg123` or `ffplay`) is available.

## Installation

Clone the repository and enter it before creating your virtual environment:

```bash
git clone [https://github.com/MrYsLab/breaktimer.git](https://github.com/MrYsLab/breaktimer.git)
cd breaktimer
```

Make sure your shell remains inside `breaktimer` (the directory containing `pyproject.toml`) for the steps below so `.venv` and `pip install -e ".[dev]"` target the repository rather than your home folder.

### Linux & macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools
python -m pip install -e ".[dev]"
```

### Windows 11 (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools
python -m pip install -e ".[dev]"
```

> **Note:** If pasting all lines at once leaves the last command waiting, press **Enter** to run it (or paste one line at a time).

## Usage

Run the application as a module:

```bash
python -m breaktimer
```

Or pass a custom alert sound:

```bash
python -m breaktimer --sound /path/to/alert.mp3
```

## Desktop Launchers

`pip install` installs the Python package and entry points, but does not automatically create Desktop, Start Menu, or Dock shortcuts.

### Linux

From within the `breaktimer` repository directory:

1. Copy the icon and desktop launcher template into your user directories:

```bash
mkdir -p ~/.local/share/applications ~/.local/share/icons/hicolor/256x256/apps
cp breaktimer/assets/breaktimer.png ~/.local/share/icons/hicolor/256x256/apps/breaktimer.png
cp packaging/breaktimer.desktop ~/.local/share/applications/breaktimer.desktop
```

2. Edit `~/.local/share/applications/breaktimer.desktop` so these lines match your environment:

- **`Exec=`**: Set this to the full path of your virtual environment's `python -m breaktimer` (or an installed `breaktimer` entry point), because graphical docks often do not inherit shell `PATH` edits.
- **`Path=`**: Set this to your `breaktimer` repository directory (for example, `/home/<user>/breaktimer`).
- **`Icon=`**: Set this to `breaktimer` (which resolves from `~/.local/share/icons/hicolor/256x256/apps/breaktimer.png`) or the full path to `breaktimer/assets/breaktimer.png`.

3. Refresh the desktop and icon caches:

```bash
gtk-update-icon-cache -f -t ~/.local/share/icons/hicolor 2>/dev/null || true
update-desktop-database ~/.local/share/applications 2>/dev/null || true
```

Now you should be able to launch **BreakTimer** from the Ubuntu App Grid (**Show Apps** button at the lower left of the screen). It may take a moment for the icon to appear in the dock, where you can pin it for quick access after each reboot.

### Windows 11

From the `breaktimer` repository root in PowerShell, create a Desktop shortcut pointing to `pythonw.exe` (to avoid a console window):

```powershell
$root = (Get-Location).Path
$pythonw = Join-Path $root ".venv\Scripts\pythonw.exe"
$icon = Join-Path $root "packaging\breaktimer.ico"
$desktop = [Environment]::GetFolderPath("Desktop")
$lnkPath = Join-Path $desktop "Break Reminder.lnk"

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($lnkPath)
$shortcut.TargetPath = $pythonw
$shortcut.Arguments = "-m breaktimer"
$shortcut.WorkingDirectory = $root
if (Test-Path $icon) { $shortcut.IconLocation = $icon }
$shortcut.Description = "Cross-platform Tkinter break reminder timer"
$shortcut.Save()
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
├── packaging/
│   ├── breaktimer.desktop
│   └── breaktimer.ico
├── prompts/
│   └── opening_prompt.md
├── system_spec/
│   └── spec.md
├── tests/
│   ├── test_assets.py
│   └── test_sound_player.py
├── pyproject.toml
├── README.md
└── LICENSE
```

## Troubleshooting

- **"No audio player found" on Linux:** Install an MP3-capable CLI player such as `mpg123` (`sudo apt install mpg123`) or `ffplay` (`sudo apt install ffmpeg`).
- **Windows PowerShell blocks `Activate.ps1`:** Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then re-run `.\.venv\Scripts\Activate.ps1`.
- **Linux missing Tkinter:** On Debian/Ubuntu, install `python3-tk` via `sudo apt install python3-tk`.
