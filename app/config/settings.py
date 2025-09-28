import os
from pathlib import Path

class Settings ():
    """Application settings"""
    
    # App
    APP_NAME = "File Upload API"
    DEBUG = True
    
    # File upload
    MAX_FILE_SIZE = 25 * 1024 * 1024  # 10MB
    UPLOAD_DIR = Path("uploads")
    ALLOWED_EXTENSIONS = {
        '.txt', '.pdf', '.png', '.jpg', '.jpeg', '.gif',
        '.doc', '.docx', '.zip'
    }
    
    # Database
    DATABASE_URL = "sqlite:///./file_uploads.db"
    
    def __init__(self):
        self.UPLOAD_DIR.mkdir(exist_ok=True)

settings = Settings()