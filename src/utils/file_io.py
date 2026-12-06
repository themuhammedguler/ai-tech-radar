"""
Atomic File I/O and Corrupt-State Protection utilities (v6.0 Crash Armor).
Prevents partial/truncated file writes and ensures corrupted JSON state files
are backed up instead of silently overwritten with empty data.
"""

from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import tempfile
from typing import Any

from src.logging_config import logger


class CorruptStateError(Exception):
    """Raised when a critical JSON state file is corrupted and cannot be safely parsed."""
    pass


def write_text_atomic(path: Path, content: str, encoding: str = "utf-8") -> Path:
    """
    Atomically writes text content to `path` using a temporary file in the same
    directory followed by `os.replace()`. Guarantees no partial writes on interruption.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding=encoding,
            dir=str(path.parent),
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False
        ) as tmp_file:
            tmp_file.write(content)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
            tmp_path = Path(tmp_file.name)

        os.replace(tmp_path, path)
        return path
    except Exception:
        if tmp_path and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise


def write_json_atomic(path: Path, data: Any, indent: int = 2) -> Path:
    """Atomically serializes JSON data with UTF-8 encoding and trailing newline."""
    serialized = json.dumps(data, ensure_ascii=False, indent=indent) + "\n"
    return write_text_atomic(path, serialized, encoding="utf-8")


def read_json_safe(
    path: Path,
    default: Any,
    raise_on_corrupt: bool = True
) -> Any:
    """
    Reads a JSON file safely.
    - If file does not exist, returns `default`.
    - If JSON is malformed/corrupted, backs up the corrupt file to `*.corrupt.<ts>.bak`
      and either raises CorruptStateError (default, preventing silent data wipe)
      or returns `default` when `raise_on_corrupt=False`.
    """
    if not path.exists():
        return default

    try:
        raw = path.read_text(encoding="utf-8")
        if not raw.strip():
            raise json.JSONDecodeError("Empty JSON file", raw, 0)
        return json.loads(raw)
    except json.JSONDecodeError as e:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = path.with_name(f"{path.name}.corrupt.{timestamp}.bak")
        try:
            shutil.copy2(path, backup_path)
            logger.critical(
                f"Corrupted JSON detected at {path}. Backed up safely to {backup_path}: {e}"
            )
        except OSError as copy_err:
            logger.critical(f"Corrupted JSON at {path} (backup failed: {copy_err}): {e}")

        if raise_on_corrupt:
            raise CorruptStateError(
                f"State file '{path}' is corrupted (backup saved to '{backup_path.name}'). "
                f"Aborting to prevent silent data wipe."
            ) from e
        return default
