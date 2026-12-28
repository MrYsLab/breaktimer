#!/usr/bin/env python3

# break_reminder.py
"""A cross-platform break reminder application.

Runs on Linux, Windows 11, and macOS with Python 3.12+.
Uses Tkinter (bundled with Python) for the GUI and pygame.mixer
for MP3 playback.

Usage:
    python break_reminder.py [--sound PATH_TO_MP3]
"""

from __future__ import annotations

import argparse
from importlib.resources import as_file, files
import sys
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Final

try:
    import pygame
except ImportError:  # pragma: no cover - environment dependent
    pygame = None


MIN_INTERVAL_SECONDS: Final[int] = 60          # 1 minute
MAX_INTERVAL_SECONDS: Final[int] = 4 * 3600    # 4 hours
TICK_MS: Final[int] = 250                      # UI refresh interval
PACKAGE_NAME: Final[str] = "breaktimer"


class SoundPlayer:
    """Cross-platform audio playback backed by ``pygame.mixer``.

    Attributes:
        available: Whether the mixer initialized successfully.
        error_message: Human-readable reason when unavailable.
    """

    def __init__(self) -> None:
        """Initialize the mixer, recording any failure instead of raising."""
        self.available: bool = False
        self.error_message: str = ""
        self._sound_label: str = ""
        if pygame is None:
            self.error_message = "pygame is not installed (pip install pygame)."
            return
        try:
            pygame.mixer.init()
            self.available = True
        except pygame.error as exc:  # pragma: no cover - hardware dependent
            self.error_message = f"Audio device unavailable: {exc}"

    def load(self, path: Path) -> bool:
        """Load an audio file for playback.

        Args:
            path: Filesystem path to the .mp3 (or other supported format).

        Returns:
            ``True`` if the sound was loaded and is ready to play.
        """
        if not self.available or pygame is None:
            return False
        try:
            pygame.mixer.music.load(str(path))
        except pygame.error as exc:
            self.error_message = f"Could not load '{path.name}': {exc}"
            return False
        self._sound_label = path.name
        self.error_message = ""
        return True

    def load_packaged_default(self, resource_name: str = "alert.mp3") -> str | None:
        """Load the default alert sound bundled inside the package.

        Args:
            resource_name: Relative resource name under ``breaktimer``.

        Returns:
            The loaded resource display name on success, or ``None`` if
            unavailable or failed.
        """
        if not self.available or pygame is None:
            return None
        resource = files(PACKAGE_NAME).joinpath(resource_name)
        if not resource.is_file():
            return None
        try:
            with as_file(resource) as sound_path:
                pygame.mixer.music.load(str(sound_path))
        except (OSError, pygame.error) as exc:
            self.error_message = f"Could not load '{resource_name}': {exc}"
            return None
        self._sound_label = resource_name
        self.error_message = ""
        return resource_name

    def play(self) -> None:
        """Play the loaded sound once, without blocking."""
        if not self.available or not self._sound_label or pygame is None:
            return
        try:
            pygame.mixer.music.play()
        except pygame.error:  # pragma: no cover - hardware dependent
            pass


class BreakReminderApp:
    """Tkinter GUI for a configurable break reminder timer.

    States:
        IDLE    -- timer configured but never started (or freshly reset).
        RUNNING -- countdown active; Start button acts as Pause.
        PAUSED  -- countdown frozen; Start button acts as Resume and the
                   interval choosers may be changed to start a fresh timer.
    """

    def __init__(self, root: tk.Tk, sound_player: SoundPlayer) -> None:
        """Build widgets and wire up callbacks.

        Args:
            root: The application's Tk root window.
            sound_player: Shared audio backend for alert playback.
        """
        self._root = root
        self._sound = sound_player
        self._state: str = "IDLE"
        self._remaining_s: float = 60 * 60.0   # default: 15 minutes
        self._deadline: float | None = None     # monotonic expiry while running
        self._after_id: str | None = None
        self._updating_choosers: bool = False
        self._notification: tk.Toplevel | None = None

        root.title("Break Reminder")
        root.resizable(False, False)
        self._build_ui()
        self._refresh_display()

    # ------------------------------------------------------------------ UI

    def _build_ui(self) -> None:
        """Construct all widgets and layout them with grid geometry."""
        pad = {"padx": 8, "pady": 4}

        interval_frame = ttk.LabelFrame(self._root, text="Interval")
        interval_frame.grid(row=0, column=0, sticky="ew", **pad)

        ttk.Label(interval_frame, text="Hours").grid(row=0, column=0, **pad)
        self._hours_var = tk.IntVar(value=1)
        self._hour_spin = ttk.Spinbox(
            interval_frame, from_=0, to=4, width=4,
            textvariable=self._hours_var, command=self._on_interval_changed,
        )
        self._hour_spin.grid(row=0, column=1, **pad)

        ttk.Label(interval_frame, text="Minutes").grid(row=0, column=2, **pad)
        self._minutes_var = tk.IntVar(value=0)
        self._minute_spin = ttk.Spinbox(
            interval_frame, from_=0, to=59, width=4,
            textvariable=self._minutes_var, command=self._on_interval_changed,
        )
        self._minute_spin.grid(row=0, column=3, **pad)

        # Spinboxes also fire on manual typing / arrow keys.
        for spin in (self._hour_spin, self._minute_spin):
            spin.bind("<<Increment>>", lambda _e: self._on_interval_changed())
            spin.bind("<<Decrement>>", lambda _e: self._on_interval_changed())
            spin.bind("<KeyRelease>", lambda _e: self._on_interval_changed())

        sound_frame = ttk.LabelFrame(self._root, text="Alert sound")
        sound_frame.grid(row=1, column=0, sticky="ew", **pad)
        self._sound_label_var = tk.StringVar(value="No sound file selected.")
        ttk.Label(sound_frame, textvariable=self._sound_label_var).grid(
            row=0, column=0, **pad
        )
        ttk.Button(
            sound_frame, text="Choose…", command=self._choose_sound
        ).grid(row=0, column=1, **pad)

        self._display_var = tk.StringVar(value="--:--:--")
        ttk.Label(
            self._root, textvariable=self._display_var,
            font=("TkDefaultFont", 32), anchor="center",
        ).grid(row=2, column=0, sticky="ew", padx=8, pady=12)

        button_row = ttk.Frame(self._root)
        button_row.grid(row=3, column=0, sticky="ew", **pad)
        self._start_button = ttk.Button(
            button_row, text="Start", command=self.on_start_pause_resume
        )
        self._start_button.pack(side="left", expand=True)
        ttk.Button(button_row, text="Exit", command=self.on_exit).pack(
            side="left", expand=True
        )

        if not self._sound.available:
            messagebox.showwarning(
                "Audio unavailable",
                f"{self._sound.error_message}\n\n"
                "The timer will still work, but no alert sound can play.",
            )

    def set_sound_file(self, path: Path) -> None:
        """Load and display an alert sound file.

        Args:
            path: Filesystem path to the audio file (.mp3/.wav/.ogg).
        """
        if self._sound.load(path):
            self._sound_label_var.set(f"Sound: {path.name}")
        else:
            messagebox.showerror("Sound error", self._sound.error_message)

    def use_packaged_default_sound(self, resource_name: str = "alert.mp3") -> bool:
        """Load the default alert sound bundled inside the package.

        Args:
            resource_name: Relative resource name under ``breaktimer``.

        Returns:
            ``True`` if the bundled sound loaded successfully.
        """
        loaded_name = self._sound.load_packaged_default(resource_name)
        if loaded_name is not None:
            self._sound_label_var.set(f"Sound: {loaded_name}")
            return True
        if self._sound.error_message:
            messagebox.showerror("Sound error", self._sound.error_message)
        return False

    # -------------------------------------------------------------- helpers

    def _interval_seconds(self) -> int:
        """Return the currently selected interval in seconds."""
        return (self._hours_var.get() * 3600) + (self._minutes_var.get() * 60)

    def _set_interval_seconds(self, total_s: int) -> None:
        """Write a duration back into the hour/minute choosers.

        Args:
            total_s: Duration in whole minutes' worth of seconds.
        """
        self._updating_choosers = True
        try:
            self._hours_var.set(total_s // 3600)
            self._minutes_var.set((total_s % 3600) // 60)
        finally:
            self._updating_choosers = False

    def _on_interval_changed(self) -> None:
        """Clamp the interval to [1 minute, 4 hours] and apply it.

        While paused (or idle), changing the interval starts a fresh timer
        at the new duration, per the specification.
        """
        if self._updating_choosers or self._state == "RUNNING":
            return
        total = self._interval_seconds()
        if total < MIN_INTERVAL_SECONDS:
            total = MIN_INTERVAL_SECONDS
        elif total > MAX_INTERVAL_SECONDS:
            total = MAX_INTERVAL_SECONDS
        if total != self._interval_seconds():
            self._set_interval_seconds(total)
        self._remaining_s = float(total)
        self._refresh_display()

    def _format(self, seconds: float) -> str:
        """Format a duration as ``HH:MM:SS``.

        Args:
            seconds: Non-negative remaining time in seconds.

        Returns:
            Zero-padded display string.
        """
        whole = int(seconds)
        return f"{whole // 3600:02d}:{(whole % 3600) // 60:02d}:{whole % 60:02d}"

    def _refresh_display(self) -> None:
        """Update the countdown label and window title."""
        text = self._format(max(0.0, self._remaining_s))
        self._display_var.set(text)
        state_label = {"IDLE": "Ready", "RUNNING": "Running", "PAUSED": "Paused"}
        self._root.title(f"Break Reminder — {state_label[self._state]} {text}")

    # ------------------------------------------------------------- controls

    def on_start_pause_resume(self) -> None:
        """Handle the Start / Pause / Resume toggle button."""
        if self._state == "RUNNING":
            self._pause()
        else:
            self._start_or_resume()

    def _start_or_resume(self) -> None:
        """Begin or resume counting down from ``_remaining_s``."""
        self._deadline = time.monotonic() + self._remaining_s
        self._state = "RUNNING"
        self._start_button.config(text="Pause")
        self._hour_spin.state(["disabled"])
        self._minute_spin.state(["disabled"])
        self._schedule_tick()

    def _pause(self) -> None:
        """Freeze the countdown, preserving remaining time."""
        if self._after_id is not None:
            self._root.after_cancel(self._after_id)
            self._after_id = None
        assert self._deadline is not None
        self._remaining_s = max(0.0, self._deadline - time.monotonic())
        self._state = "PAUSED"
        self._start_button.config(text="Resume")
        self._hour_spin.state(["!disabled"])
        self._minute_spin.state(["!disabled"])
        self._refresh_display()

    def _schedule_tick(self) -> None:
        """Queue the next countdown refresh."""
        self._after_id = self._root.after(TICK_MS, self._tick)

    def _tick(self) -> None:
        """Update the display; fire and rearm when the interval expires."""
        assert self._deadline is not None
        self._remaining_s = max(0.0, self._deadline - time.monotonic())
        if self._remaining_s <= 0.0:
            self._fire_and_rearm()
            return
        self._refresh_display()
        self._schedule_tick()

    def _fire_and_rearm(self) -> None:
        """Play the alert sound and automatically restart the countdown."""
        self._sound.play()
        self._show_break_notification()
        total = int(round(self._interval_seconds())) or MIN_INTERVAL_SECONDS
        self._set_interval_seconds(total)
        self._remaining_s = float(total)
        self._start_button.config(text="Pause")
        self._state = "RUNNING"
        self._deadline = time.monotonic() + self._remaining_s
        self._refresh_display()
        self._schedule_tick()

    def _show_break_notification(self) -> None:
        """Pop up a non-blocking 'take a break' window that self-dismisses.

        The window auto-closes after 5 seconds. If a notification is
        already showing, it is replaced rather than duplicated.
        """
        if self._notification is not None:
            try:
                self._notification.destroy()
            except tk.TclError:
                pass  # already closed
            self._notification = None

        win = tk.Toplevel(self._root)
        win.title("Break Time!")
        win.resizable(False, False)
        win.attributes("-topmost", True)

        ttk.Label(
            win,
            text="Time To Take A Break!",
            font=("TkDefaultFont", 16, "bold"),
        ).pack(padx=24, pady=16)

        self._notification = win
        win.after(5000, self._dismiss_notification)

    def _dismiss_notification(self) -> None:
        """Close the break notification window if it is still open."""
        if self._notification is not None:
            try:
                self._notification.destroy()
            except tk.TclError:
                pass
            self._notification = None

    def on_exit(self) -> None:
        """Cancel pending callbacks, release audio, and close the window."""
        if self._after_id is not None:
            self._root.after_cancel(self._after_id)
        if self._sound.available and pygame is not None:
            try:
                pygame.mixer.quit()
            except pygame.error:
                pass
        self._root.destroy()

    def _choose_sound(self) -> None:
        """Open a file picker and load the selected audio file."""
        path_str = filedialog.askopenfilename(
            title="Choose alert sound",
            filetypes=[("Audio files", "*.mp3 *.wav *.ogg"), ("All files", "*.*")],
        )
        if not path_str:
            return
        self.set_sound_file(Path(path_str))


def _apply_packaged_icon(root: tk.Tk) -> None:
    """Attach the bundled PNG window icon if available."""
    icon_resource = files(PACKAGE_NAME).joinpath("assets", "breaktimer.png")
    if not icon_resource.is_file():
        return
    try:
        with as_file(icon_resource) as icon_path:
            icon = tk.PhotoImage(file=str(icon_path))
    except (OSError, tk.TclError):
        return
    root.iconphoto(True, icon)
    root._icon = icon  # type: ignore[attr-defined]


def main() -> int:
    """Entry point: parse arguments, build the GUI, and run the main loop.

    Returns:
        Process exit code (0 on normal termination).
    """
    parser = argparse.ArgumentParser(description="Break Reminder timer.")
    parser.add_argument(
        "--sound", type=Path, default=None,
        help="Path to an .mp3 alert sound file.",
    )
    args = parser.parse_args()

    root = tk.Tk(className="breaktimer")
    _apply_packaged_icon(root)

    player = SoundPlayer()
    app = BreakReminderApp(root, player)

    if args.sound is not None:
        app.set_sound_file(args.sound)
    else:
        app.use_packaged_default_sound()

    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
