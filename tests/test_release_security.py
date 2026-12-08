"""Tests for release.py security scanner, version bumping, and dry-run mode."""

import subprocess
import sys
from pathlib import Path

import pytest

import release


def test_determine_version_auto_bump_and_explicit():
    assert release.determine_version(None, "0.1.0") == "0.1.1"
    assert release.determine_version("v1.2.3", "0.1.0") == "1.2.3"

    with pytest.raises(ValueError):
        release.determine_version(None, "invalid")


def test_suspicious_patterns_detect_secrets():
    fake_gh = "ghp_" + "A" * 40
    fake_jwt = "eyJ" + "a" * 24 + "." + "b" * 24 + "." + "c" * 24
    fake_lan = "http://192." + "168.10.20:8123"
    fake_key = "-----BEGIN " + "PRIVATE KEY-----"

    for sample in (fake_gh, fake_jwt, fake_lan, fake_key):
        matched = any(pat.search(sample) for pat, _ in release.SUSPICIOUS_PATTERNS)
        assert matched, f"Expected suspicious pattern to match: {sample[:10]}..."


def test_check_for_credentials_passes_on_clean_repo():
    assert release.check_for_credentials() is True


def test_check_for_credentials_fails_on_secret_file(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(release, "ROOT_DIR", tmp_path)
    secret_file = tmp_path / "leak.txt"
    secret_file.write_text("token = " + "ghp_" + "X" * 40, encoding="utf-8")

    assert release.check_for_credentials() is False


def test_release_dry_run_exits_zero():
    proc = subprocess.run(
        [sys.executable, str(Path(release.__file__)), "--dry-run"],
        cwd=release.ROOT_DIR,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout
    assert "DRY RUN SUCCESSFUL" in proc.stdout
