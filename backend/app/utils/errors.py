"""User-friendly error messages."""

from fastapi import HTTPException, status

class UserFriendlyError:
    """User-friendly error messages."""
    
    # Auth errors
    INVALID_CREDENTIALS = "The email or password you entered is incorrect. Please try again."
    EMAIL_ALREADY_EXISTS = "An account with this email already exists. Please use a different email or try logging in."
    ACCOUNT_INACTIVE = "Your account has been deactivated. Please contact support for assistance."
    WEAK_PASSWORD = "Password must be at least 8 characters long and include a mix of letters and numbers."
    
    # Token/Session errors
    TOKEN_EXPIRED = "Your session has expired. Please log in again."
    TOKEN_INVALID = "Your session is invalid. Please log in again."
    UNAUTHORIZED = "You need to be logged in to access this feature."
    
    # Permission errors
    ADMIN_REQUIRED = "You don't have permission to access this feature. Admin privileges required."
    NOT_PROJECT_OWNER = "You don't have permission to modify this project. You can only edit your own projects."
    
    # Project errors
    PROJECT_NOT_FOUND = "The project you're looking for doesn't exist or has been deleted."
    PROJECT_NAME_REQUIRED = "Please enter a project name."
    PROJECT_NAME_TOO_LONG = "Project name is too long. Please use 255 characters or less."
    
    # Upload errors
    FILE_REQUIRED = "Please upload a ZIP file containing your code."
    GITHUB_URL_REQUIRED = "Please provide a valid GitHub repository URL."
    INVALID_GITHUB_URL = "The GitHub URL you provided is invalid. Please use a valid repository URL like: https://github.com/username/repo"
    FILE_TOO_LARGE = "The file you're trying to upload is too large. Maximum size is 100MB."
    INVALID_FILE_TYPE = "Invalid file type. Please upload a ZIP file."
    INVALID_ZIP_FILE = "The ZIP file is corrupted or invalid. Please try uploading again."
    
    # Repository validation errors
    NO_CODE_FILES = "The uploaded code doesn't contain any recognizable source files. Please ensure you're uploading a valid code repository."
    EMPTY_REPOSITORY = "The repository appears to be empty. Please upload a project with code files."
    
    # Database errors
    DATABASE_ERROR = "We're having trouble connecting to our servers. Please try again in a moment."
    
    # Generic errors
    SOMETHING_WENT_WRONG = "Something went wrong on our end. Our team has been notified. Please try again later."
    VALIDATION_ERROR = "The information you provided is incomplete or invalid. Please check your inputs and try again."

def raise_error(message: str, status_code: int = status.HTTP_400_BAD_REQUEST):
    """Raise user-friendly HTTP exception."""
    raise HTTPException(status_code=status_code, detail=message)

def auth_error(message: str = UserFriendlyError.INVALID_CREDENTIALS):
    """Raise authentication error."""
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=message)

def permission_error(message: str = UserFriendlyError.ADMIN_REQUIRED):
    """Raise permission error."""
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=message)

def not_found_error(message: str = UserFriendlyError.PROJECT_NOT_FOUND):
    """Raise not found error."""
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)