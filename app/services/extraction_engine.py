"""
Extraction Engine - Core service that orchestrates the entire field extraction process.

This is the main service that coordinates:
1. Document processing (PDF/CSV/Excel)
2. Page analysis
3. Document consolidation
4. Multi-document orchestration
5. Field value extraction
"""

import asyncio
import time
from typing import List, Optional, Dict, Any
from pathlib import Path

from app.agents import (
    PageAnalyzerAgent,
    DocumentConsolidatorAgent,
    MultiDocOrchestratorAgent,
)
from app.processors import PDFProcessor, CSVProcessor, ExcelProcessor
from app.core import log_info, log_error, log_warning, settings
from app.models import Document


class ExtractionEngine:
    """
    Main extraction engine that orchestrates the field extraction process.
    
    Workflow:
    1. Process documents (convert to text)
    2. Analyze pages to identify potential fields
    3. Consolidate fields per document
    4. Create unified field set across all documents
    5. Extract field values for each document-field combination
    """
    
    def __init__(self):
        """Initialize the extraction engine with agents and processors."""
        # Initialize agents
        self.page_analyzer = PageAnalyzerAgent()
        self.doc_consolidator = DocumentConsolidatorAgent()
        self.multi_doc_orchestrator = MultiDocOrchestratorAgent()
        
        # Initialize processors
        self.processors = {
            'pdf': PDFProcessor(),
            'csv': CSVProcessor(),
            'xlsx': ExcelProcessor(),
            'xls': ExcelProcessor(),
        }
        
        log_info("Extraction engine initialized")
    
    def _get_processor(self, file_path: str):
        """Get the appropriate processor for a file."""
        extension = Path(file_path).suffix.lower().lstrip('.')
        
        processor = self.processors.get(extension)
        if not processor:
            raise ValueError(f"Unsupported file type: {extension}")
        
        return processor
    
    async def process_document(
        self,
        file_path: str,
        document_id: str,
        document_name: str
    ) -> List[tuple]:
        """
        Process a document file and extract page-by-page content.
        
        Args:
            file_path: Path to the document file
            document_id: Unique document identifier
            document_name: Document filename
            
        Returns:
            List of (page_number, content) tuples
        """
        try:
            log_info(
                "Processing document",
                document_id=document_id,
                document_name=document_name,
                file_path=file_path
            )
            
            processor = self._get_processor(file_path)
            pages = await processor.process(file_path)
            
            log_info(
                "Document processed",
                document_id=document_id,
                total_pages=len(pages)
            )
            
            return pages
            
        except Exception as e:
            log_error(
                "Document processing failed",
                document_id=document_id,
                error=str(e)
            )
            raise
    
    async def generate_fields_auto(
        self,
        documents: List[Dict[str, Any]],
        target_field_count: Optional[int] = None,
        user_guidance: str = ""
    ) -> Dict[str, Any]:
        """
        Auto-generate fields by analyzing all documents.
        
        Args:
            documents: List of document dicts with 'file_path', 'id', 'name'
            target_field_count: Optional target number of fields
            user_guidance: Optional user guidance on desired fields
            
        Returns:
            Dict with final_fields, document_results, and metadata
        """
        start_time = time.time()
        
        try:
            log_info(
                "Starting auto field generation",
                total_documents=len(documents),
                target_field_count=target_field_count
            )
            
            # Step 1: Process all documents and analyze pages
            document_consolidations = []
            
            for doc in documents:
                try:
                    # Process document to get pages
                    pages = await self.process_document(
                        file_path=doc['file_path'],
                        document_id=doc['id'],
                        document_name=doc['name']
                    )
                    
                    # Analyze each page
                    page_results = []
                    for page_num, page_content in pages:
                        result = await self.page_analyzer.analyze_page(
                            page_number=page_num,
                            page_content=page_content,
                            document_name=doc['name']
                        )
                        page_results.append(result)
                    
                    # Consolidate fields for this document
                    doc_consolidation = await self.doc_consolidator.consolidate_fields(
                        page_results=page_results,
                        document_id=doc['id'],
                        document_name=doc['name'],
                        user_guidance=user_guidance
                    )
                    
                    document_consolidations.append(doc_consolidation)
                    
                    log_info(
                        "Document fields consolidated",
                        document_id=doc['id'],
                        fields_count=len(doc_consolidation.consolidated_fields)
                    )
                    
                except Exception as e:
                    log_error(
                        "Failed to process document for field generation",
                        document_id=doc['id'],
                        error=str(e)
                    )
                    # Continue with other documents
                    continue
            
            # Step 2: Create unified field set across all documents
            final_result = await self.multi_doc_orchestrator.create_unified_fields(
                document_results=document_consolidations,
                target_field_count=target_field_count or settings.default_field_count,
                user_guidance=user_guidance
            )
            
            total_time = time.time() - start_time
            
            log_info(
                "Auto field generation complete",
                final_fields=len(final_result.final_fields),
                processing_time=total_time,
                quantitative_fields=len(final_result.quantitative_fields),
                qualitative_fields=len(final_result.qualitative_fields)
            )
            
            return {
                'final_fields': final_result.final_fields,
                'quantitative_fields': final_result.quantitative_fields,
                'qualitative_fields': final_result.qualitative_fields,
                'document_results': final_result.document_results,
                'total_documents': final_result.total_documents,
                'confidence': final_result.confidence,
                'processing_time': total_time
            }
            
        except Exception as e:
            log_error(
                "Auto field generation failed",
                error=str(e)
            )
            raise
    
    async def extract_field_value(
        self,
        document_pages: List[tuple],
        field_name: str,
        document_name: str,
        field_type: str = "text"
    ) -> Dict[str, Any]:
        """
        Extract the value of a specific field from a document.
        
        Args:
            document_pages: List of (page_number, content) tuples
            field_name: The field to extract
            document_name: Document filename for context
            field_type: Expected type (text, number, date, etc.)
            
        Returns:
            Dict with extracted_value, confidence, source_context
        """
        try:
            # Combine all pages for context
            full_content = "\n\n---PAGE BREAK---\n\n".join([
                f"PAGE {num}: {content}"
                for num, content in document_pages[:10]  # Limit to first 10 pages
            ])
            
            # Use page analyzer as a simple extraction agent
            # For more sophisticated extraction, create a dedicated FieldExtractorAgent
            prompt = f"""Document: {document_name}

Field to Extract: {field_name}
Expected Type: {field_type}

Document Content:
{full_content[:5000]}  # Limit content to avoid token limits

Extract the value for the field "{field_name}" from this document.

Instructions:
1. Find the most relevant value for this field
2. If not found explicitly, try to infer from context
3. If absolutely not available, return "Not found"
4. Provide the source context (snippet where found)
5. Give a confidence score (0.0-1.0)

Return the extracted value as a simple text string."""

            # Use a simple extraction here - in production, use a dedicated agent
            # For now, return a placeholder
            # TODO: Implement proper field extraction agent
            
            return {
                'extracted_value': 'Not found',
                'confidence': 0.0,
                'source_context': None,
                'value_type': field_type,
                'is_estimated': False
            }
            
        except Exception as e:
            log_error(
                "Field extraction failed",
                field_name=field_name,
                error=str(e)
            )
            return {
                'extracted_value': f'Error: {str(e)}',
                'confidence': 0.0,
                'source_context': None,
                'value_type': 'text',
                'is_estimated': False
            }
    
    async def extract_grid(
        self,
        documents: List[Dict[str, Any]],
        fields: List[str],
        auto_generate_fields: bool = False
    ) -> Dict[str, Any]:
        """
        Extract complete extraction grid for documents x fields.
        
        Args:
            documents: List of document dicts
            fields: List of field names (or empty if auto-generating)
            auto_generate_fields: Whether to auto-generate fields
            
        Returns:
            Complete extraction grid with all cells
        """
        start_time = time.time()
        
        try:
            log_info(
                "Starting extraction grid generation",
                total_documents=len(documents),
                total_fields=len(fields),
                auto_generate=auto_generate_fields
            )
            
            # Step 1: Get fields (auto-generate or use provided)
            if auto_generate_fields or not fields:
                field_result = await self.generate_fields_auto(documents)
                fields = field_result['final_fields']
                quantitative_fields = field_result.get('quantitative_fields', [])
                qualitative_fields = field_result.get('qualitative_fields', [])
            else:
                quantitative_fields = []
                qualitative_fields = []
            
            # Step 2: Process each document and extract field values
            # For MVP, we'll skip actual extraction and return structure
            # TODO: Implement actual field extraction
            
            cells = {}
            for doc in documents:
                doc_id = doc['id']
                cells[doc_id] = {}
                
                for field in fields:
                    # Placeholder - actual extraction would happen here
                    cells[doc_id][field] = {
                        'extracted_value': 'Not extracted yet',
                        'confidence': 0.0,
                        'source_context': None,
                        'value_type': 'text',
                        'is_estimated': False
                    }
            
            total_time = time.time() - start_time
            
            result = {
                'fields': fields,
                'quantitative_fields': quantitative_fields,
                'qualitative_fields': qualitative_fields,
                'documents': documents,
                'cells': cells,
                'total_documents': len(documents),
                'total_fields': len(fields),
                'total_cells': len(documents) * len(fields),
                'processing_time': total_time,
                'auto_generated_fields': auto_generate_fields
            }
            
            log_info(
                "Extraction grid complete",
                total_cells=result['total_cells'],
                processing_time=total_time
            )
            
            return result
            
        except Exception as e:
            log_error(
                "Extraction grid generation failed",
                error=str(e)
            )
            raise
