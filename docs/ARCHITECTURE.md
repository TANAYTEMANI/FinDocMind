# FinDocMind Architecture

## System Overview

FinDocMind uses a **multi-agent AI architecture** to extract structured data from financial documents. The system is designed with modularity, scalability, and type safety as core principles.

## Architecture Layers

### 1. Document Processing Layer

**Processors** (`app/processors/`)
- Handle different file formats (PDF, Excel, CSV)
- Convert documents to standardized text format
- Extract metadata and page structure

```python
BaseProcessor (abstract)
├── PDFProcessor      # PyPDF2-based text extraction
├── ExcelProcessor    # Pandas-based Excel processing
└── CSVProcessor      # Pandas-based CSV processing
```

### 2. AI Agent Layer

**Agents** (`app/agents/`)

Three-stage agent pipeline for intelligent extraction:

#### Stage 1: Page Analyzer Agent
- **Purpose**: Analyze individual document pages
- **Input**: Page content (text)
- **Output**: List of potential data fields found on that page
- **Key Features**:
  - Identifies both quantitative and qualitative fields
  - Assesses page relevance
  - Provides confidence scoring

#### Stage 2: Document Consolidator Agent
- **Purpose**: Consolidate fields across all pages of a single document
- **Input**: Page analysis results
- **Output**: Unified field list for the document
- **Key Features**:
  - Merges duplicate/similar fields
  - Removes document-specific fields
  - Ensures balanced field types (40-50% quantitative, 50-60% qualitative)

#### Stage 3: Multi-Doc Orchestrator Agent
- **Purpose**: Create final unified field set across all documents
- **Input**: Document consolidation results
- **Output**: Final field set that works for all documents
- **Key Features**:
  - Standardizes terminology across documents
  - Prioritizes frequently occurring fields
  - Maintains strict balance requirements
  - Generates both field list and categorization (quantitative/qualitative)

### 3. Service Layer

**Extraction Engine** (`app/services/extraction_engine.py`)
- Orchestrates the entire extraction workflow
- Manages agent pipeline execution
- Coordinates processors and agents
- Generates extraction grids

**Storage Service** (`app/services/storage_service.py`)
- Handles file uploads and retrieval
- Manages local or cloud storage
- Provides file cleanup utilities

### 4. Data Layer

**Database Models** (`app/models/`)
- **User**: Authentication and ownership
- **Document**: File metadata and processing status
- **ExtractionGrid**: Complete extraction results
- **GridDocument**: Many-to-many association
- **ExtractionCell**: Individual cell values (document × field)

## Data Flow

```
1. Upload Documents
   │
   ├─▶ Store in filesystem (StorageService)
   └─▶ Create Document records (Database)
   
2. Process Documents
   │
   ├─▶ Select appropriate processor (PDF/Excel/CSV)
   └─▶ Extract page-by-page content
   
3. Generate Fields (Auto Mode)
   │
   ├─▶ For each document:
   │   ├─▶ Page Analyzer: Analyze each page
   │   └─▶ Document Consolidator: Consolidate to document fields
   │
   └─▶ Multi-Doc Orchestrator: Create unified field set
   
4. Extract Field Values
   │
   └─▶ For each (document, field) combination:
       └─▶ Extract value from document content
       
5. Build Extraction Grid
   │
   ├─▶ Store in ExtractionGrid model
   └─▶ Return results via API
```

## Key Design Patterns

### 1. Agent Pattern
- All agents inherit from `BaseAgent`
- PydanticAI for type-safe AI interactions
- Structured outputs using Pydantic models

### 2. Processor Pattern
- AbstractProcessorBase with `process()` method
- Unified interface: file_path → List[(page_num, content)]
- Easy to extend for new formats

### 3. Async Throughout
- All I/O operations are async
- FastAPI async endpoints
- AsyncSession for database

### 4. Dependency Injection
- Settings loaded from environment
- Database sessions via dependency injection
- Services instantiated per-request

## Technology Stack

- **Web Framework**: FastAPI (async, type-safe)
- **AI Agents**: PydanticAI (structured outputs)
- **Database**: SQLAlchemy async (PostgreSQL/SQLite)
- **Document Processing**: PyPDF2, pandas, openpyxl
- **Logging**: structlog (structured, contextual)
- **Validation**: Pydantic (type safety everywhere)

## Scalability Considerations

### Current Implementation (MVP)
- Single-server deployment
- Local file storage
- SQLite or PostgreSQL database
- Sequential document processing

### Future Enhancements
- **Horizontal Scaling**: Multiple API servers behind load balancer
- **Cloud Storage**: S3/Spaces integration for files
- **Task Queue**: Celery/RQ for background processing
- **Caching**: Redis for frequent queries
- **Streaming**: Server-Sent Events for real-time progress

## Error Handling Strategy

1. **Processor Level**: Graceful degradation per page/sheet
2. **Agent Level**: Return empty results with confidence=0.0
3. **Service Level**: Comprehensive try-catch with logging
4. **API Level**: HTTP status codes with error details

## Security Considerations

- Input validation with Pydantic
- File type validation before processing
- File size limits enforced
- SQL injection prevention (ORMonly)
- API rate limiting (future)
- Authentication tokens (future)

---

For API usage details, see [API_GUIDE.md](API_GUIDE.md)

For development setup, see [README.md](../README.md)
