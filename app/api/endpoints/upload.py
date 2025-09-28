from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from typing import List
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.file_service import FileUploadService
from app.schemas.models import FileUploadResponse, MultipleFilesResponse, FileListResponse

router = APIRouter()
file_service = FileUploadService()

@router.post("/upload", response_model=FileUploadResponse)
async def upload_single_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Validate file
    file_info = file_service.validate_file(file)
    
    # Save file
    db_file = await file_service.save_file(file, file_info, db)
    
    return FileUploadResponse(
        id=db_file.id,
        filename=db_file.filename,
        saved_filename=db_file.saved_filename,
        file_path=db_file.file_path,
        file_size=db_file.file_size,
        content_type=db_file.content_type,
        upload_time=db_file.upload_time
    )

@router.post("/upload/multiple", response_model=MultipleFilesResponse)
async def upload_multiple_files(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    if not files:
        raise HTTPException(400, "No files provided")
    
    if len(files) > 10:
        raise HTTPException(400, "Maximum 10 files allowed")
    
    uploaded_files = []
    failed_uploads = []
    total_size = 0
    
    for file in files:
        try:
            file_info = file_service.validate_file(file)
            db_file = await file_service.save_file(file, file_info, db)
            
            response = FileUploadResponse(
                id=db_file.id,
                filename=db_file.filename,
                saved_filename=db_file.saved_filename,
                file_path=db_file.file_path,
                file_size=db_file.file_size,
                content_type=db_file.content_type,
                upload_time=db_file.upload_time
            )
            
            uploaded_files.append(response)
            total_size += db_file.file_size
            
        except Exception as e:
            failed_uploads.append(f"{file.filename}: {str(e)}")
    
    return MultipleFilesResponse(
        message=f"Uploaded {len(uploaded_files)} files, {len(failed_uploads)} failed",
        uploaded_files=uploaded_files,
        total_size=total_size,
        failed_uploads=failed_uploads
    )

@router.get("/files", response_model=FileListResponse)
async def list_files(db: Session = Depends(get_db)):
    files = file_service.get_all_files(db)
    
    file_responses = [
        FileUploadResponse(
            id=file.id,
            filename=file.filename,
            saved_filename=file.saved_filename,
            file_path=file.file_path,
            file_size=file.file_size,
            content_type=file.content_type,
            upload_time=file.upload_time
        )
        for file in files
    ]
    
    return FileListResponse(files=file_responses, count=len(file_responses))