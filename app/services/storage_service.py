"""Storage service for managing file uploads and retrieval."""

import os
import shutil
from pathlib import Path
from typing import Optional
import aiofiles
from datetime import datetime

from app.core import settings, log_info, log_error


class StorageService:
    """
    Handles file storage operations (local filesystem or cloud).
    
    Currently implements local storage. Can be extended to support
    S3, DigitalOcean Spaces, or other cloud storage providers.
    """
    
    def __init__(self):
        """Initialize storage service."""
        self.storage_type = settings.storage_type
        self.upload_dir = Path(settings.upload_dir)
        self.temp_dir = Path(settings.temp_dir)
        
        # Ensure directories exist
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        log_info(
            "Storage service initialized",
            storage_type=self.storage_type,
            upload_dir=str(self.upload_dir)
        )
    
    async def save_upload(
        self,
        file_content: bytes,
        filename: str,
        user_id: str
    ) -> str:
        """
        Save an uploaded file.
        
        Args:
            file_content: File content as bytes
            filename: Original filename
            user_id: User ID for organization
            
        Returns:
            Path to saved file
        """
        try:
            # Create user-specific directory
            user_dir = self.upload_dir / user_id
            user_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate unique filename with timestamp
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            name = Path(filename).stem
            extension = Path(filename).suffix
            unique_filename = f"{name}_{timestamp}{extension}"
            
            file_path = user_dir / unique_filename
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(file_content)
            
            log_info(
                "File saved",
                filename=filename,
                user_id=user_id,
                file_path=str(file_path),
                size=len(file_content)
            )
            
            return str(file_path)
            
        except Exception as e:
            log_error(
                "Failed to save file",
                filename=filename,
                user_id=user_id,
                error=str(e)
            )
            raise
    
    async def get_file(self, file_path: str) -> bytes:
        """
        Retrieve a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File content as bytes
        """
        try:
            async with aiofiles.open(file_path, 'rb') as f:
                content = await f.read()
            
            return content
            
        except Exception as e:
            log_error(
                "Failed to retrieve file",
                file_path=file_path,
                error=str(e)
            )
            raise
    
    async def delete_file(self, file_path: str) -> bool:
        """
        Delete a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if deleted successfully
        """
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                log_info("File deleted", file_path=file_path)
                return True
            else:
                log_warning("File not found for deletion", file_path=file_path)
                return False
                
        except Exception as e:
            log_error(
                "Failed to delete file",
                file_path=file_path,
                error=str(e)
            )
            return False
    
    def file_exists(self, file_path: str) -> bool:
        """Check if a file exists."""
        return Path(file_path).exists()
    
    def get_file_size(self, file_path: str) -> int:
        """Get file size in bytes."""
        return Path(file_path).stat().st_size if self.file_exists(file_path) else 0
    
    async def cleanup_temp_files(self, older_than_hours: int = 24):
        """
        Clean up temporary files older than specified hours.
        
        Args:
            older_than_hours: Delete files older than this many hours
        """
        try:
            import time
            current_time = time.time()
            cutoff_time = current_time - (older_than_hours * 3600)
            
            deleted_count = 0
            for file_path in self.temp_dir.rglob('*'):
                if file_path.is_file():
                    if file_path.stat().st_mtime < cutoff_time:
                        file_path.unlink()
                        deleted_count += 1
            
            log_info(
                "Temp files cleaned up",
                deleted_count=deleted_count,
                older_than_hours=older_than_hours
            )
            
        except Exception as e:
            log_error("Failed to cleanup temp files", error=str(e))
