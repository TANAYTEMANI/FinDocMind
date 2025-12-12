"""Database models for FinDocExtract."""

from sqlalchemy import Column, String, Integer, Float, DateTime, JSON, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.core.database import Base


def generate_uuid():
    """Generate a new UUID string."""
    return str(uuid.uuid4())


class User(Base):
    """User model for authentication and ownership."""
    
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    documents = relationship("Document", back_populates="owner", cascade="all, delete-orphan")
    extraction_grids = relationship("ExtractionGrid", back_populates="owner", cascade="all, delete-orphan")


class Document(Base):
    """Document model representing uploaded files."""
    
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # pdf, csv, xlsx
    file_size = Column(Integer, nullable=False)  # bytes
    file_path = Column(String, nullable=False)  # storage location
    
    # Ownership
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    owner = relationship("User", back_populates="documents")
    
    # Processing status
    is_processed = Column(Boolean, default=False)
    processing_error = Column(Text, nullable=True)
    
    # Metadata
    page_count = Column(Integer, nullable=True)
    metadata_json = Column(JSON, nullable=True)
    
    # Timestamps
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    
    # Relationships
    grid_associations = relationship("GridDocument", back_populates="document")


class ExtractionGrid(Base):
    """Extraction grid model - the main result of field extraction."""
    
    __tablename__ = "extraction_grids"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String, nullable=True)  # Optional user-given name
    
    # Ownership
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    owner = relationship("User", back_populates="extraction_grids")
    
    # Field information
    fields = Column(JSON, nullable=False)  # List of field names (columns)
    auto_generated_fields = Column(Boolean, default=False)
    
    # Field categorization
    quantitative_fields = Column(JSON, nullable=True)  # List of quantitative field names
    qualitative_fields = Column(JSON, nullable=True)  # List of qualitative field names
    
    # Processing information
    total_documents = Column(Integer, default=0)
    total_cells = Column(Integer, default=0)
    average_confidence = Column(Float, default=0.0)
    processing_time = Column(Float, default=0.0)  # seconds
    processing_mode = Column(String, default="parallel")  # sequential, parallel, hybrid
    
    # Status
    status = Column(String, default="pending")  # pending, processing, completed, failed
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    document_associations = relationship("GridDocument", back_populates="grid", cascade="all, delete-orphan")
    cells = relationship("ExtractionCell", back_populates="grid", cascade="all, delete-orphan")


class GridDocument(Base):
    """Association table between grids and documents."""
    
    __tablename__ = "grid_documents"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    
    grid_id = Column(String, ForeignKey("extraction_grids.id"), nullable=False, index=True)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False, index=True)
    
    # Row position in grid
    row_index = Column(Integer, nullable=False)
    
    # Relationships
    grid = relationship("ExtractionGrid", back_populates="document_associations")
    document = relationship("Document", back_populates="grid_associations")


class ExtractionCell(Base):
    """Individual cell in the extraction grid (document x field intersection)."""
    
    __tablename__ = "extraction_cells"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    
    # Grid reference
    grid_id = Column(String, ForeignKey("extraction_grids.id"), nullable=False, index=True)
    grid = relationship("ExtractionGrid", back_populates="cells")
    
    # Cell position
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    field_name = Column(String, nullable=False)
    
    # Extracted value and metadata
    extracted_value = Column(Text, nullable=False)
    confidence = Column(Float, default=0.5)
    value_type = Column(String, default="text")  # text, number, date, boolean, etc.
    is_estimated = Column(Boolean, default=False)
    
    # Source context
    source_context = Column(Text, nullable=True)  # Where the value was found
    
    # Timestamps
    extracted_at = Column(DateTime, default=datetime.utcnow)
