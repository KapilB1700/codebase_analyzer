"""File utilities."""
import os
import zipfile
import shutil
from pathlib import Path
from typing import Tuple, Optional
import tempfile
import git


def validate_zip_file(file_path: str) -> Tuple[bool, Optional[str]]:
    """Validate ZIP file."""
    # Check size
    from app.config import get_settings
    settings = get_settings()
    max_size = settings.max_upload_size_mb * 1024 * 1024
    
    if not os.path.exists(file_path):
        return False, "File does not exist"
    
    file_size = os.path.getsize(file_path)
    if file_size > max_size:
        return False, f"File size exceeds {settings.max_upload_size_mb}MB limit"
    
    if file_size == 0:
        return False, "File is empty"
    
    # Check if valid ZIP
    if not zipfile.is_zipfile(file_path):
        return False, "File is not a valid ZIP archive"
    
    # Check ZIP integrity
    try:
        with zipfile.ZipFile(file_path, 'r') as zip_ref:
            bad_file = zip_ref.testzip()
            if bad_file:
                return False, f"Corrupted file in archive: {bad_file}"
    except zipfile.BadZipFile:
        return False, "Corrupted ZIP file"
    except Exception as e:
        return False, f"Error validating ZIP: {str(e)}"
    
    return True, None


def extract_zip(zip_path: str, extract_to: str) -> Tuple[bool, Optional[str]]:
    """Extract ZIP file."""
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        return True, None
    except Exception as e:
        return False, f"Error extracting ZIP: {str(e)}"


def clone_github_repo(github_url: str) -> Tuple[Optional[str], Optional[str]]:
    """Clone GitHub repository."""
    try:
        temp_dir = tempfile.mkdtemp()
        git.Repo.clone_from(github_url, temp_dir)
        return temp_dir, None
    except git.exc.GitCommandError as e:
        return None, f"Failed to clone repository: {str(e)}"
    except Exception as e:
        return None, f"Error cloning repository: {str(e)}"


def check_repository_validity(directory: str) -> Tuple[bool, Optional[str]]:
    """Check if repository contains valid code files."""
    code_extensions = {
        '.py', '.js', '.java', '.cpp', '.c', '.h', '.cs', '.go', '.rb', '.php',
        '.ts', '.tsx', '.jsx', '.rs', '.kt', '.swift', '.m', '.scala', '.r'
    }
    
    has_code_files = False
    for root, dirs, files in os.walk(directory):
        for file in files:
            if any(file.endswith(ext) for ext in code_extensions):
                has_code_files = True
                break
        if has_code_files:
            break
    
    if not has_code_files:
        return False, "Repository contains no recognizable code files"
    
    return True, None


def cleanup_directory(directory: str):
    """Clean up directory."""
    try:
        if os.path.exists(directory):
            shutil.rmtree(directory)
    except Exception:
        pass
