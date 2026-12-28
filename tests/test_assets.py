import hashlib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGE_DIR = REPO_ROOT / "breaktimer"


def _sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def test_breaktimer_icon_exists_and_is_non_empty() -> None:
    icon_path = PACKAGE_DIR / "assets" / "breaktimer.png"

    assert icon_path.is_file(), f"Missing icon asset: {icon_path}"
    assert icon_path.stat().st_size > 0, f"Icon asset is empty: {icon_path}"
    with icon_path.open("rb") as fh:
        assert fh.read(8) == b"\x89PNG\r\n\x1a\n", f"Invalid PNG header: {icon_path}"


def test_breaktimer_alert_sound_exists_and_is_non_empty() -> None:
    sound_path = PACKAGE_DIR / "alert.mp3"

    assert sound_path.is_file(), f"Missing alert sound: {sound_path}"
    assert sound_path.stat().st_size > 0, f"Alert sound is empty: {sound_path}"


def test_alert_mp3_matches_sounds_copy() -> None:
    package_sound = PACKAGE_DIR / "alert.mp3"
    repo_sound = REPO_ROOT / "sounds" / "alert.mp3"

    assert package_sound.is_file(), f"Missing alert sound: {package_sound}"
    assert repo_sound.is_file(), f"Missing sounds copy: {repo_sound}"
    assert _sha256(package_sound) == _sha256(repo_sound), (
        "breaktimer/alert.mp3 and sounds/alert.mp3 differ"
    )
