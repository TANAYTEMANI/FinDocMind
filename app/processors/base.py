"""Base processor class for document format handlers."""

from abc import ABC, abstractmethod
from typing import List, Tuple, Optional
from pathlib import Path
from app.core import log_info, log_error


class BaseProcessor(ABC):
    """
    Abstract base class for document processors.
    
    Each processor handles a specific file format (PDF, Excel, CSV, etc.)
    and converts it to a standardized format for agent processing.
    """
    
    @property
    @abstractmethod
    def supported_extensions(self) -> List[str]:
        """List of file extensions this processor supports."""
        pass
    
    @abstractmethod
    async def process(self, file_path: str) -> List[Tuple[int, str]]:
        """
        Process a document and return page-by-page content.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            List of (page_number, content) tuples
            For non-paginated files (CSV, Excel), returns single item with page_number=1
        """
        pass
    
    def can_process(self, file_path: str) -> bool:
        """Check if this processor can handle the given file."""
        extension = Path(file_path).suffix.lower().lstrip('.')
        return extension in self.supported_extensions
    
    async def validate_file(self, file_path: str) -> Tuple[bool, Optional[str]]:
        """
        Validate if file exists and is readable.
        
        Returns:
            (is_valid, error_message) tuple
        """
        try:
            path = Path(file_path)
            
            if not path.exists():
                return False, f"File not found: {file_path}"
            
            if not path.is_file():
                return False, f"Path is not a file: {file_path}"
            
            if not self.can_process(file_path):
                return False, f"File extension not supported by {self.__class__.__name__}"
            
            # Try to open file to check readability
            with open(file_path, 'rb') as f:
                f.read(1)  # Read one byte to check access
            
            return True, None
            
        except PermissionError:
            return False, f"Permission denied: {file_path}"
        except Exception as e:
            return False, f"File validation error: {str(e)}"
