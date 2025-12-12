"""Pydantic models for agent inputs and outputs."""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class PageAnalysisResult(BaseModel):
    """Result from analyzing a single page of a document."""
    
    page_number: int = Field(description="Page number in the document")
    context: str = Field(description="Brief context/summary of the page content")
    extracted_fields: List[str] = Field(
        description="List of potential data fields found on this page",
        default_factory=list
    )
    has_relevant_data: bool = Field(
        description="Whether this page contains relevant extractable data",
        default=True
    )
    confidence: float = Field(
        description="Confidence score for this analysis (0-1)",
        ge=0.0,
        le=1.0,
        default=0.5
    )


class BatchedPageAnalysisResult(BaseModel):
    """Result from analyzing multiple pages together (batched processing)."""
    
    batch_pages: List[int] = Field(description="Page numbers included in this batch")
    page_contexts: List[str] = Field(description="Context for each page in batch")
    consolidated_fields: List[str] = Field(
        description="Consolidated fields from all pages in batch",
        default_factory=list
    )
    has_relevant_data: bool = Field(default=True)
    confidence: float = Field(ge=0.0, le=1.0, default=0.5)


class DocumentConsolidationResult(BaseModel):
    """Result from consolidating fields across all pages of a document."""
    
    document_id: str = Field(description="Unique document identifier")
    document_name: str = Field(description="Document filename")
    consolidated_fields: List[str] = Field(
        description="Final consolidated data fields for this document",
        default_factory=list
    )
    source_pages: List[int] = Field(
        description="Page numbers that contributed to the final fields",
        default_factory=list
    )
    confidence: float = Field(ge=0.0, le=1.0, default=0.5)
    processing_time: float = Field(description="Processing time in seconds", default=0.0)
    
    # Optional metadata
    quantitative_count: Optional[int] = Field(
        description="Number of quantitative fields (numbers, metrics)",
        default=None
    )
    qualitative_count: Optional[int] = Field(
        description="Number of qualitative fields (names, categories, text)",
        default=None
    )


class MultiDocumentOrchestrationResult(BaseModel):
    """Result from orchestrating field extraction across multiple documents."""
    
    final_fields: List[str] = Field(
        description="Final unified field set across all documents"
    )
    document_results: List[DocumentConsolidationResult] = Field(
        description="Individual document consolidation results"
    )
    total_documents: int = Field(description="Total number of documents processed")
    confidence: float = Field(ge=0.0, le=1.0, default=0.5)
    processing_time: float = Field(default=0.0)
    
    # Field categorization
    quantitative_fields: List[str] = Field(
        description="Fields that are quantitative (numbers, metrics)",
        default_factory=list
    )
    qualitative_fields: List[str] = Field(
        description="Fields that are qualitative (names, text, categories)",
        default_factory=list
    )


class ExtractionCellResult(BaseModel):
    """Result for a single cell in the extraction grid (document x field)."""
    
    field_name: str = Field(description="The data field name")
    document_id: str = Field(description="Document identifier")
    extracted_value: str = Field(description="The extracted value")
    confidence: float = Field(ge=0.0, le=1.0, default=0.5)
    source_context: Optional[str] = Field(
        description="Context/snippet where the value was found",
        default=None
    )
    
    # Value type metadata
    value_type: str = Field(
        description="Type of value: text, number, date, boolean, etc.",
        default="text"
    )
    is_estimated: bool = Field(
        description="Whether the value was estimated/inferred vs directly extracted",
        default=False
    )


class ExtractionGridResult(BaseModel):
    """Complete extraction grid result (all documents x all fields)."""
    
    grid_id: str = Field(description="Unique grid identifier")
    fields: List[str] = Field(description="Column headers (data fields)")
    documents: List[dict] = Field(description="Document metadata (rows)")
    cells: dict = Field(
        description="Grid cells: {document_id: {field_name: ExtractionCellResult}}"
    )
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    processing_time: float = Field(default=0.0)
    total_documents: int = Field(default=0)
    total_fields: int = Field(default=0)
    average_confidence: float = Field(ge=0.0, le=1.0, default=0.0)
    
    # Processing stats
    auto_generated_fields: bool = Field(
        description="Whether fields were auto-generated vs user-provided",
        default=False
    )
    processing_mode: str = Field(
        description="Processing mode: sequential, parallel, hybrid",
        default="parallel"
    )
