import os
import shutil
import uuid
from fastapi import UploadFile, HTTPException, status
from pathlib import Path
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.database.models import FileMetadata
from app.schemas.models import FileUploadResponse

class FileUploadService:
    """Service handling file upload operations"""
    
    @staticmethod
    def validate_file(file: UploadFile) -> dict:
        """Validate uploaded file"""
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No filename provided"
            )
        
        file_extension = os.path.splitext(file.filename)[1].lower()
        if file_extension not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type '{file_extension}' not allowed"
            )
        
        return {
            "filename": file.filename,
            "extension": file_extension,
            "content_type": file.content_type
        }
    
    @staticmethod
    async def save_file(file: UploadFile, file_info: dict, db: Session) -> FileMetadata:
        """Save file to disk and database"""
        # Read file content
        content = await file.read()
        file_size = len(content)
        
        # Check size
        if file_size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File too large"
            )
        
        # Generate unique filename
        file_id = str(uuid.uuid4())[:8]
        unique_filename = f"{file_id}_{file_info['filename']}"
        file_path = settings.UPLOAD_DIR / unique_filename
        
        try:
            # Save to disk
            with open(file_path, "wb") as buffer:
                buffer.write(content)
            
            # Save to database
            db_file = FileMetadata(
                filename=file_info['filename'],
                saved_filename=unique_filename,
                file_path=str(file_path),
                file_size=file_size,
                content_type=file_info['content_type']
            )
            
            db.add(db_file)
            db.commit()
            db.refresh(db_file)
            
            return db_file
            
        except Exception as e:
            # Clean up on error
            if file_path.exists():
                file_path.unlink()
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to save file: {str(e)}"
            )
    
    @staticmethod
    def get_all_files(db: Session) -> list:
        """Get all uploaded files"""
        return db.query(FileMetadata).order_by(FileMetadata.upload_time.desc()).all()