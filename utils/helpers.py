"""
Helper functions for the Personal Assistant Bot.
Provides utility functions for file operations, audio conversion, etc.
"""

import os
import uuid
import subprocess
import aiofiles
from pathlib import Path
from typing import Optional, Union

from config import BASE_DIR
from utils.logging import logger


async def save_file_async(file_content: bytes, extension: str = "tmp") -> Path:
    """
    Save file content asynchronously to a temporary file.
    
    Args:
        file_content: Binary content of the file
        extension: File extension (without dot)
    
    Returns:
        Path to the saved file
    """
    filename = f"{uuid.uuid4()}.{extension}"
    filepath = BASE_DIR / "data" / filename
    
    try:
        async with aiofiles.open(filepath, 'wb') as f:
            await f.write(file_content)
        logger.debug(f"File saved: {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"Error saving file: {e}")
        raise


def convert_ogg_to_wav(ogg_path: Union[str, Path]) -> Path:
    """
    Convert OGG audio file to WAV format using ffmpeg.
    
    Args:
        ogg_path: Path to the OGG file
    
    Returns:
        Path to the converted WAV file
    """
    ogg_path = Path(ogg_path)
    wav_path = ogg_path.with_suffix('.wav')
    
    try:
        # Используем ffmpeg напрямую, чтобы обойти проблемы совместимости pydub/audioop на Python 3.13+
        result = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(ogg_path),
                str(wav_path)
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "ffmpeg conversion failed")
        logger.debug(f"Converted {ogg_path} to {wav_path}")
        return wav_path
    except Exception as e:
        logger.error(f"Error converting audio: {e}")
        raise


def cleanup_file(filepath: Optional[Union[str, Path]]) -> None:
    """
    Delete a file safely.
    
    Args:
        filepath: Path to the file to delete
    """
    if not filepath:
        return

    try:
        filepath = Path(filepath)
        if filepath.exists():
            filepath.unlink()
            logger.debug(f"Cleaned up file: {filepath}")
    except Exception as e:
        logger.warning(f"Error cleaning up file {filepath}: {e}")


def cleanup_files(*filepaths: Union[str, Path]) -> None:
    """
    Delete multiple files safely.
    
    Args:
        *filepaths: Paths to files to delete
    """
    for filepath in filepaths:
        cleanup_file(filepath)


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
    
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate text to a maximum length with ellipsis.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
    
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."

from memory.session_memory import user_sessions

