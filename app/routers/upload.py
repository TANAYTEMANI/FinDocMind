"""
Upload Router - Handle file uploads
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from typing import List
import shutil
from pathlib import Path
import uuid

from app.core import settings, log_info, log_error

router = APIRouter()


@router.post("/files")
async def upload_files(files: List[UploadFile] = File(...)):
    """
    Upload multiple files for extraction.
    
    Returns file metadata including IDs and paths.
    """
    try:
        log_info("Uploading files", count=len(files))
        
        uploaded_files = []
        
        for file in files:
            # Generate unique ID
            file_id = str(uuid.uuid4())
            
            # Get file extension
            ext = Path(file.filename).suffix
            
            # Create filename
            filename = f"{file_id}{ext}"
            file_path = settings.upload_dir / filename
            
            # Save file
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            uploaded_files.append({
                "id": file_id,
                "name": file.filename,
                "file_path": str(file_path),
                "size": file_path.stat().st_size,
                "type": ext[1:] if ext else "unknown"
            })
            
            log_info("File uploaded", filename=file.filename, file_id=file_id)
        
        return JSONResponse({
            "success": True,
            "files": uploaded_files,
            "message": f"Successfully uploaded {len(uploaded_files)} files"
        })
        
    except Exception as e:
        log_error("File upload failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
