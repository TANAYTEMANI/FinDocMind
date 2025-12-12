# FinDocMind API Guide

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the MVP does not require authentication. Future versions will support JWT tokens.

## Endpoints

### Health Check

**GET** `/health`

Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

### Root Information

**GET** `/`

Get API information.

**Response:**
```json
{
  "name": "FinDocMind",
  "version": "1.0.0",
  "status": "operational",
  "docs": "/docs"
}
```

## Interactive Documentation

When running in debug mode (`DEBUG=True`), access interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Python Client Examples

### Using the Extraction Engine Directly

```python
import asyncio
from app.services import ExtractionEngine

async def main():
    engine = ExtractionEngine()
    
    documents = [
        {
            "id": "doc1",
            "name": "q4_report.pdf",
            "file_path": "./data/uploads/user123/q4_report.pdf"
        }
    ]
    
    # Auto-generate fields
    result = await engine.generate_fields_auto(
        documents=documents,
        target_field_count=12,
        user_guidance="Focus on financial metrics and company information"
    )
    
    print("Generated Fields:", result['final_fields'])
    print("Quantitative:", result['quantitative_fields'])
    print("Qualitative:", result['qualitative_fields'])

asyncio.run(main())
```

### Processing a Single Document

```python
from app.processors import PDFProcessor

async def process_pdf():
    processor = PDFProcessor()
    
    # Get metadata
    metadata = processor.get_metadata("report.pdf")
    print(f"Pages: {metadata['total_pages']}")
    
    # Extract content
    pages = await processor.process("report.pdf")
    
    for page_num, content in pages:
        print(f"\nPage {page_num}:")
        print(content[:200])  # Preview first 200 chars

asyncio.run(process_pdf())
```

## Error Responses

All errors return JSON with:

```json
{
  "detail": "Error message description"
}
```

Common HTTP status codes:
- `200`: Success
- `400`: Bad Request (invalid input)
- `404`: Not Found
- `500`: Internal Server Error

## Rate Limiting

Not implemented in MVP. Future versions will include rate limiting.

## Data Models

### Extraction Grid Response

```json
{
  "grid_id": "uuid",
  "fields": ["Company Name", "Revenue", "CEO", ...],
  "quantitative_fields": ["Revenue", "Net Income"],
  "qualitative_fields": ["Company Name", "CEO", "Industry"],
  "documents": [
    {
      "id": "doc1",
      "name": "report.pdf",
      "file_path": "/path/to/file"
    }
  ],
  "cells": {
    "doc1": {
      "Revenue": {
        "extracted_value": "$10.5M",
        "confidence": 0.9,
        "value_type": "number",
        "source_context": "Q4 Revenue: $10.5M"
      }
    }
  },
  "total_documents": 1,
  "total_fields": 10,
  "total_cells": 10,
  "processing_time": 12.5,
  "auto_generated_fields": true
}
```

## Best Practices

1. **File Size**: Keep files under 50MB for optimal performance
2. **Batch Processing**: Process multiple documents together for better field generation
3. **Field Count**: 10-15 fields is optimal for most use cases
4. **User Guidance**: Provide guidance string for domain-specific extraction

## Future API Endpoints (Roadmap)

- `POST /api/v1/upload` - Upload documents
- `POST /api/v1/extraction/create` - Create extraction grid
- `GET /api/v1/extraction/{grid_id}` - Get extraction results
- `GET /api/v1/extraction/stream/{grid_id}` - Stream progress (SSE)
- `POST /api/v1/auth/signup` - User registration
- `POST /api/v1/auth/login` - User login

---

For architecture details, see [ARCHITECTURE.md](ARCHITECTURE.md)
