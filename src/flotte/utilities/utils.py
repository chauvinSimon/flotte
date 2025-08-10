import os
from datetime import datetime
from pathlib import Path


def get_timestamp(use_ms: bool = False) -> str:
    now = datetime.now()
    if use_ms:
        # Truncate microseconds to 3 digits for milliseconds
        return now.strftime("%Y%m%d_%H%M%S_%f")[:18]
    return now.strftime("%Y%m%d_%H%M%S")


def get_latest_folder(root_folder: Path) -> Path | None:
    """
    Returns the most recently modified folder in the given root directory, excluding '__pycache__'.
    """
    try:
        return max(
            (
                p
                for p in root_folder.iterdir()
                if p.is_dir() and p.name != "__pycache__"
            ),
            key=os.path.getmtime,
            default=None,  # Avoids ValueError if no directories exist
        )
    except Exception as e:
        print(f"Error finding latest folder: {e}")
        return None


def get_latest_file(folder: Path, pattern: str) -> Path | None:
    """
    Returns the most recently modified file in the given folder that matches the pattern.

    :param folder: The folder where files are located.
    :param pattern: The pattern to match filenames (e.g., '*.txt').
    :return: The most recent file matching the pattern, or None if no matching files are found.
    """
    try:
        # Use glob pattern to match files
        matching_files = list(folder.glob(pattern))

        if not matching_files:
            return None  # No files matching the pattern

        # Return the most recently modified file
        return max(matching_files, key=os.path.getmtime, default=None)

    except Exception as e:
        print(f"Error finding latest file: {e}")
        return None
