"""Validation utilities."""
from typing import Tuple, Optional
import re


def validate_github_url(url: str) -> Tuple[bool, Optional[str]]:
    """Validate GitHub URL."""
    github_pattern = r'^https?://github\.com/[\w-]+/[\w.-]+/?$'
    
    if not url:
        return False, "GitHub URL is required"
    
    if not re.match(github_pattern, url):
        return False, "Invalid GitHub URL format. Expected: https://github.com/username/repository"
    
    return True, None


def sanitize_filename(filename: str) -> str:
    """Sanitize filename."""
    # Remove path traversal attempts
    filename = filename.replace('..', '')
    # Remove special characters
    filename = re.sub(r'[^\w\s.-]', '', filename)
    return filename
