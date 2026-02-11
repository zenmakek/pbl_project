import logging
import os
from datetime import datetime

# Language to file extension mapping
LANGUAGE_EXTENSION_MAP = {
    "Python": ".py",
    "Python3": ".py",
    "Java": ".java",
    "C++": ".cpp",
    "C": ".c",
    "JavaScript": ".js",
    "TypeScript": ".ts",
    "Go": ".go",
    "Rust": ".rs",
    "Ruby": ".rb",
    "PHP": ".php",
    "C#": ".cs",
    "Swift": ".swift",
    "Kotlin": ".kt",
}


def setup_logging():
    """Setup logging configuration."""
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_file = os.path.join(log_dir, "app.log")

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(),
        ],
    )

    return logging.getLogger(__name__)


def get_file_extension(language: str) -> str:
    """Get file extension for a given language."""
    return LANGUAGE_EXTENSION_MAP.get(language, ".txt")


def format_file_name(title_slug: str, submission_id: str, extension: str) -> str:
    """Format file name as: {timestamp}_{submission_id}{extension}."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    return f"{timestamp}_{submission_id}{extension}"


def format_directory_path(title_slug: str, category: str = None) -> str:
    """
    Format directory path.

    Options:
    1. With category: {category}/{title_slug}/
    2. Without category: {title_slug}/
    """
    if category:
        return f"{category}/{title_slug}"
    return title_slug


def sanitize_path(path: str) -> str:
    """Remove invalid characters from path."""
    invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    for char in invalid_chars:
        path = path.replace(char, '-')
    return path
