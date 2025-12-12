"""PDF document processor."""

import PyPDF2
from typing import List, Tuple
from pathlib import Path
from app.processors.base import BaseProcessor
from app.core import log_info, log_error, log_warning


class PDFProcessor(BaseProcessor):
    """
    Processes PDF documents to extract text content page by page.
    
    Uses PyPDF2 for text extraction. For better results with complex PDFs,
    consider upgrading to use PyMuPDF (fitz) or external services like Jina AI.
    """
    
    @property
    def supported_extensions(self) -> List[str]:
        return ['pdf']
    
    async def process(self, file_path: str) -> List[Tuple[int, str]]:
        """
        Extract text content from PDF, page by page.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            List of (page_number, page_text) tuples (1-indexed)
        """
        try:
            log_info(
                "Processing PDF",
                file=Path(file_path).name
            )
            
            # Validate file first
            is_valid, error_msg = await self.validate_file(file_path)
            if not is_valid:
                log_error("PDF validation failed", error=error_msg)
                raise ValueError(error_msg)
            
            pages = []
            
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                total_pages = len(reader.pages)
                
                log_info(
                    "Extracting PDF pages",
                    total_pages=total_pages,
                    file=Path(file_path).name
                )
                
                for page_num in range(total_pages):
                    try:
                        page = reader.pages[page_num]
                        text = page.extract_text()
                        
                        # Skip completely empty pages
                        if text and text.strip():
                            pages.append((page_num + 1, text))  # 1-indexed
                        else:
                            log_warning(
                                "Empty page skipped",
                                page_number=page_num + 1,
                                file=Path(file_path).name
                            )
                            # Still append with empty content to maintain page numbers
                            pages.append((page_num + 1, "[Empty Page]"))
                    
                    except Exception as e:
                        log_error(
                            "Error extracting page",
                            page_number=page_num + 1,
                            error=str(e)
                        )
                        pages.append((page_num + 1, f"[Error extracting page: {str(e)}]"))
            
            log_info(
                "PDF processing complete",
                file=Path(file_path).name,
                pages_extracted=len(pages),
                non_empty_pages=sum(1 for _, text in pages if not text.startswith("["))
            )
            
            return pages
            
        except Exception as e:
            log_error(
                "PDF processing failed",
                file=Path(file_path).name,
                error=str(e)
            )
            raise
    
    @staticmethod
    def get_metadata(file_path: str) -> dict:
        """
        Extract PDF metadata.
        
        Returns:
            Dictionary with metadata (title, author, pages, etc.)
        """
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                metadata = {
                    'total_pages': len(reader.pages),
                    'encrypted': reader.is_encrypted
                }
                
                # Add document info if available
                if reader.metadata:
                    for key, value in reader.metadata.items():
                        # Remove leading '/' from keys
                        clean_key = key.lstrip('/')
                        metadata[clean_key] = value
                
                return metadata
                
        except Exception as e:
            log_error("Failed to extract PDF metadata", error=str(e))
            return {}
