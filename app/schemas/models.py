from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class FileUploadResponse(BaseModel):
    """Response model for file upload"""
    id: int
    filename: str
    saved_filename: str
    file_path: str
    file_size: int
    content_type: Optional[str]
    upload_time: datetime
    message: str = "File uploaded successfully"

class MultipleFilesResponse(BaseModel):
    """Response for multiple uploads"""
    message: str
    uploaded_files: List[FileUploadResponse]
    total_size: int
    failed_uploads: List[str] = []

class FileListResponse(BaseModel):
    """Response for file listing"""
    files: List[FileUploadResponse]
    count: int