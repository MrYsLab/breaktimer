from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from breaktimer import breaktimer as bt


class FakePopen:
    """Minimal stand-in for subprocess.Popen used in unit tests."""

    instances: list[FakePopen] = []

    def __init__(self, cmd, **kwargs):
        self.cmd = cmd
        self.kwargs = kwargs
        self.terminated = False
        self._poll_result = None
        FakePopen.instances.append(self)

    def poll(self):
        return self._poll_result

    def terminate(self):
        self.terminated = True
        self._poll_result = -15


@pytest.fixture(autouse=True)
def reset_fake_popen():
    FakePopen.instances.clear()
    yield
    FakePopen.instances.clear()


def test_darwin_detection_and_playback(monkeypatch, tmp_path: Path):
    sound_file = tmp_path / "alert.mp3"
    sound_file.write_bytes(b"fake-mp3")

    monkeypatch.setattr(bt.sys, "platform", "darwin")
    monkeypatch.setattr(
        bt.shutil, "which", lambda exe: "/usr/bin/afplay" if exe == "afplay" else None
    )
    monkeypatch.setattr(bt.subprocess, "Popen", FakePopen)

    player = bt.SoundPlayer()
    assert player.available is True
    assert player.error_message == ""

    assert player.load(sound_file) is True
    player.play()

    assert len(FakePopen.instances) == 1
    assert FakePopen.instances[0].cmd == ["afplay", str(sound_file)]

    player.close()
    assert FakePopen.instances[0].terminated is True


def test_darwin_missing_afplay(monkeypatch):
    monkeypatch.setattr(bt.sys, "platform", "darwin")
    monkeypatch.setattr(bt.shutil, "which", lambda _exe: None)

    player = bt.SoundPlayer()
    assert player.available is False
    assert "afplay" in player.error_message


def test_windows_detection_and_playback(monkeypatch, tmp_path: Path):
    sound_file = tmp_path / "alert's.mp3"
    sound_file.write_bytes(b"fake-mp3")

    monkeypatch.setattr(bt.sys, "platform", "win32")
    monkeypatch.setattr(
        bt.shutil,
        "which",
        lambda exe: "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe"
        if exe == "powershell"
        else None,
    )
    monkeypatch.setattr(bt.subprocess, "Popen", FakePopen)

    player = bt.SoundPlayer()
    assert player.available is True
    assert player.load(sound_file) is True
    player.play()

    assert len(FakePopen.instances) == 1
    cmd = FakePopen.instances[0].cmd
    assert cmd[0].endswith("powershell.exe")
    assert "MediaPlayer" in cmd[-1]
    assert "alert''s.mp3" in cmd[-1]


def test_linux_prefers_mp3_capable_player(monkeypatch, tmp_path: Path):
    sound_file = tmp_path / "alert.mp3"
    sound_file.write_bytes(b"fake-mp3")

    available = {"paplay", "mpg123"}
    monkeypatch.setattr(bt.sys, "platform", "linux")
    monkeypatch.setattr(
        bt.shutil, "which", lambda exe: f"/usr/bin/{exe}" if exe in available else None
    )
    monkeypatch.setattr(bt.subprocess, "Popen", FakePopen)

    player = bt.SoundPlayer()
    assert player.available is True
    assert player.load(sound_file) is True
    player.play()

    assert len(FakePopen.instances) == 1
    assert FakePopen.instances[0].cmd == ["mpg123", "-q", str(sound_file)]


def test_linux_no_players_available(monkeypatch):
    monkeypatch.setattr(bt.sys, "platform", "linux")
    monkeypatch.setattr(bt.shutil, "which", lambda _exe: None)

    player = bt.SoundPlayer()
    assert player.available is False
    assert "No audio player found" in player.error_message


def test_load_missing_file_returns_false(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(bt.sys, "platform", "darwin")
    monkeypatch.setattr(bt.shutil, "which", lambda _exe: "/usr/bin/afplay")

    player = bt.SoundPlayer()
    missing = tmp_path / "does_not_exist.mp3"
    assert player.load(missing) is False
    assert "file not found" in player.error_message


def test_load_packaged_default_creates_and_cleans_temp_file(monkeypatch, tmp_path: Path):
    packaged_sound = tmp_path / "alert.mp3"
    packaged_sound.write_bytes(b"ID3-test-audio")

    fake_resource = MagicMock()
    fake_resource.is_file.return_value = True

    class DummyContext:
        def __enter__(self):
            return packaged_sound

        def __exit__(self, exc_type, exc, tb):
            return False

    fake_package_root = MagicMock()
    fake_package_root.joinpath.return_value = fake_resource

    monkeypatch.setattr(bt.sys, "platform", "darwin")
    monkeypatch.setattr(bt.shutil, "which", lambda _exe: "/usr/bin/afplay")
    monkeypatch.setattr(bt, "files", lambda _pkg: fake_package_root)
    monkeypatch.setattr(bt, "as_file", lambda _res: DummyContext())

    player = bt.SoundPlayer()
    loaded = player.load_packaged_default("alert.mp3")
    assert loaded == "alert.mp3"
    assert player._temp_sound_path is not None
    assert player._temp_sound_path.exists()
    assert player._temp_sound_path.read_bytes() == b"ID3-test-audio"

    temp_path = player._temp_sound_path
    player.close()
    assert not temp_path.exists()


def test_play_terminates_previous_running_process(monkeypatch, tmp_path: Path):
    sound_file = tmp_path / "alert.mp3"
    sound_file.write_bytes(b"fake-mp3")

    monkeypatch.setattr(bt.sys, "platform", "darwin")
    monkeypatch.setattr(bt.shutil, "which", lambda _exe: "/usr/bin/afplay")
    monkeypatch.setattr(bt.subprocess, "Popen", FakePopen)

    player = bt.SoundPlayer()
    assert player.load(sound_file) is True

    player.play()
    first = FakePopen.instances[-1]
    player.play()
    second = FakePopen.instances[-1]

    assert first is not second
    assert first.terminated is True
    assert second.terminated is False


def test_popen_oserror_records_message(monkeypatch, tmp_path: Path):
    sound_file = tmp_path / "alert.mp3"
    sound_file.write_bytes(b"fake-mp3")

    def boom(*_args, **_kwargs):
        raise OSError("device busy")

    monkeypatch.setattr(bt.sys, "platform", "darwin")
    monkeypatch.setattr(bt.shutil, "which", lambda _exe: "/usr/bin/afplay")
    monkeypatch.setattr(bt.subprocess, "Popen", boom)

    player = bt.SoundPlayer()
    assert player.load(sound_file) is True
    player.play()
    assert "Playback failed" in player.error_message
