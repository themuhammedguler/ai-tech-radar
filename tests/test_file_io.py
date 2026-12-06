"""
Unit tests for atomic file I/O and corrupt JSON protection (v6.0 Crash Armor).
"""

import pytest
from src.utils.file_io import (
    CorruptStateError,
    read_json_safe,
    write_json_atomic,
    write_text_atomic
)


def test_write_and_read_json_atomic(tmp_path):
    target = tmp_path / "nested" / "state.json"
    payload = {"concepts": [{"slug": "ebm", "title": "Energy-Based Models"}]}
    write_json_atomic(target, payload)

    assert target.exists()
    loaded = read_json_safe(target, default={})
    assert loaded == payload


def test_write_text_atomic_replaces_existing_cleanly(tmp_path):
    target = tmp_path / "doc.md"
    write_text_atomic(target, "v1 content")
    write_text_atomic(target, "v2 content with Türkçe karakterler ğüşiöç")
    assert target.read_text(encoding="utf-8") == "v2 content with Türkçe karakterler ğüşiöç"
    # Ensure no leftover .tmp files remain
    assert list(tmp_path.glob("*.tmp")) == []


def test_read_json_safe_missing_returns_default(tmp_path):
    missing = tmp_path / "does_not_exist.json"
    assert read_json_safe(missing, default={"ok": True}) == {"ok": True}


def test_read_json_safe_backs_up_corrupt_file_and_raises(tmp_path):
    corrupt = tmp_path / "concepts_index.json"
    corrupt.write_text("{ broken json !!!", encoding="utf-8")

    with pytest.raises(CorruptStateError, match="corrupted"):
        read_json_safe(corrupt, default={"concepts": []}, raise_on_corrupt=True)

    backups = list(tmp_path.glob("concepts_index.json.corrupt.*.bak"))
    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == "{ broken json !!!"


def test_read_json_safe_non_raising_mode_backs_up_and_returns_default(tmp_path):
    corrupt = tmp_path / "health.json"
    corrupt.write_text("", encoding="utf-8")

    result = read_json_safe(corrupt, default={"runs": []}, raise_on_corrupt=False)
    assert result == {"runs": []}
    backups = list(tmp_path.glob("health.json.corrupt.*.bak"))
    assert len(backups) == 1
