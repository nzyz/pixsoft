"""android/build-release.sh: input checks that run before Docker is touched."""

import os
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "android/build-release.sh"


def run(*args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    # A container tool that doesn't exist, so a test can never start a real build.
    base = {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/tmp"),
            "PIXSOFT_DOCKER": "no-such-container-tool"}
    return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True,
                          env={**base, **(env or {})})


def keys(tmp_path: Path, store_file: str = "pixsoft-release.jks", make_jks: bool = True) -> Path:
    (tmp_path / "keystore.properties").write_text(
        f"storeFile={store_file}\nstorePassword=x\nkeyAlias=pixsoft\nkeyPassword=x\n")
    if make_jks:
        (tmp_path / "pixsoft-release.jks").write_bytes(b"not a real key")
    return tmp_path


def test_script_is_executable():
    assert os.access(SCRIPT, os.X_OK)


def test_help():
    result = run("--help")
    assert result.returncode == 0
    assert "Usage" in result.stdout and "keystore.properties" in result.stdout


def test_missing_key_folder(tmp_path):
    result = run(str(tmp_path / "nope"))
    assert result.returncode == 1
    assert "keystore.properties" in result.stderr


def test_properties_without_store_file(tmp_path):
    (tmp_path / "keystore.properties").write_text("keyAlias=pixsoft\n")
    result = run(str(tmp_path))
    assert result.returncode == 1
    assert "storeFile" in result.stderr


def test_key_file_missing(tmp_path):
    result = run(str(keys(tmp_path, make_jks=False)))
    assert result.returncode == 1
    assert "pixsoft-release.jks" in result.stderr


def test_absolute_store_file_rejected(tmp_path):
    result = run(str(keys(tmp_path, store_file="/home/someone/pixsoft-release.jks")))
    assert result.returncode == 1
    assert "file name" in result.stderr


def test_needs_docker(tmp_path):
    result = run(str(keys(tmp_path)))
    assert result.returncode == 1
    assert "Docker" in result.stderr


def test_key_folder_from_environment(tmp_path):
    result = run(env={"PIXSOFT_KEYS": str(keys(tmp_path))})
    assert result.returncode == 1
    assert "Docker" in result.stderr  # got past every key check
