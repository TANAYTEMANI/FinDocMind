# FinDocMind 📄🤖

<div align="center">

**AI-Powered Financial Document Intelligence Platform**

Extract structured data fields from financial documents using advanced multi-agent AI orchestration.

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-00a393.svg)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[Features](#-features) • [Quick Start](#-quick-start) • [Architecture](#-architecture) • [API Docs](#-api-documentation) • [Examples](#-examples)

</div>

---

## 🎯 Overview

FinDocMind transforms unstructured financial documents (PDFs, Excel, CSV) into structured **Extraction Grids** using intelligent AI agents. It automatically identifies and extracts data fields like company names, revenue figures, CEO names, and more—without manual configuration.

### What Makes It Special?

- **🤖 Multi-Agent AI Architecture**: Three-stage agent pipeline for intelligent field extraction
- **📊 Auto-Field Generation**: Automatically identifies relevant data fields from documents
- **⚖️ Balanced Extraction**: Maintains optimal mix of quantitative (numbers) and qualitative (context) data
- **📄 Multi-Format Support**: PDF, Excel (xlsx/xls), and CSV files
- **🔄 Async Processing**: Fast, concurrent document processing
- **🎨 Clean Architecture**: Modular design with agents, processors, and services

---

## ✨ Features

### Core Capabilities

- **Intelligent Field Extraction**
  - Automatically identifies data fields across documents
  - Consolidates similar fields (e.g., "CEO" and "Chief Executive" → "CEO")
  - Ensures balanced quantitative/qualitative field mix
  - Standardizes financial/business terminology

- **Multi-Format Processing**
  - **PDF**: Text extraction with page-by-page analysis
  - **Excel**: Multi-sheet support with data type detection
  - **CSV**: Structured data with smart summarization

- **AI Agent Pipeline**
  - **Page Analyzer**: Examines individual pages for potential fields
  - **Document Consolidator**: Merges fields across all pages of a document
  - **Multi-Doc Orchestrator**: Creates unified field set across all documents

- **Production-Ready**
  - Async/await throughout
  - Structured logging with context
  - Type-safe with Pydantic
  - SQLAlchemy database models
  - Comprehensive error handling

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- OpenAI API key (or Anthropic Claude)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/FinDocExtract.git
cd FinDocMind

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env and add your AGENTIC_API_KEY
```

### Configuration

Edit `.env` file:

```bash
# AI Model (Required)
AGENTIC_API_KEY=your_openai_api_key_here
AGENTIC_MODEL_NAME=gpt-4-turbo-preview

# Database (SQLite by default)
DATABASE_URL=sqlite+aiosqlite:///./findocextract.db

# Optional: Use PostgreSQL
# DATABASE_URL=postgresql+asyncpg://user:password@localhost/findocextract
```

### Run the Application

```bash
# Start the FastAPI server
python -m uvicorn app.main:app --reload --port 8000

# API will be available at:
# http://localhost:8000
# Interactive docs: http://localhost:8000/docs
```

---

## 📚 Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     FinDocExtract                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Document → Processor → Agent Pipeline → Extraction Grid   │
│                                                             │
│  ┌──────────┐   ┌──────────┐   ┌─────────────────┐       │
│  │   PDF    │──▶│   PDF    │──▶│  Page Analyzer  │       │
│  │  Excel   │   │ Processor│   │                 │       │
│  │   CSV    │   └──────────┘   └─────────────────┘       │
│  └──────────┘                            │                │
│                                          ▼                │
│                              ┌────────────────────────┐   │
│                              │ Document Consolidator  │   │
│                              └────────────────────────┘   │
│                                          │                │
│                                          ▼                │
│                              ┌────────────────────────┐   │
│                              │ Multi-Doc Orchestrator │   │
│                              └────────────────────────┘   │
│                                          │                │
│                                          ▼                │
│                              ┌────────────────────────┐   │
│                              │   Extraction Grid      │   │
│                              │  (Documents × Fields)  │   │
│                              └────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### Agent Pipeline

1. **Page Analyzer Agent**
   - Analyzes individual document pages
   - Identifies potential data fields on each page
   - Determines page relevance

2. **Document Consolidator Agent**
   - Consolidates fields from all pages of a document
   - Removes duplicates and merges similar fields
   - Ensures balanced field types

3. **Multi-Doc Orchestrator Agent**
   - Creates unified field set across all documents
   - Standardizes terminology
   - Maintains 40-50% quantitative, 50-60% qualitative balance

### Project Structure

```
FinDocExtract/
├── app/
│   ├── agents/           # AI extraction agents
│   │   ├── base.py
│   │   ├── page_analyzer.py
│   │   ├── document_consolidator.py
│   │   ├── multi_doc_orchestrator.py
│   │   └── models.py
│   ├── processors/       # Document format processors
│   │   ├── pdf_processor.py
│   │   ├── excel_processor.py
│   │   └── csv_processor.py
│   ├── services/         # Business logic
│   │   ├── extraction_engine.py
│   │   └── storage_service.py
│   ├── models/          # Database models
│   ├── core/            # Config, logging, database
│   └── main.py          # FastAPI application
├── data/                # File storage
├── docs/                # Documentation
└── tests/               # Test suite
```

---

## 📖 Usage Examples

### Example 1: Auto-Generate Fields

```python
from app.services import ExtractionEngine

engine = ExtractionEngine()

# Documents to analyze
documents = [
    {
        "id": "doc1",
        "name": "company_report_2023.pdf",
        "file_path": "/path/to/report.pdf"
    },
    {
        "id": "doc2",
        "name": "financial_statement.xlsx",
        "file_path": "/path/to/statement.xlsx"
    }
]

# Auto-generate fields from documents
result = await engine.generate_fields_auto(
    documents=documents,
    target_field_count=12
)

print(f"Generated Fields: {result['final_fields']}")
# Output: ['Company Name', 'Industry', 'CEO', 'Revenue', 'Net Income', 'Quarter', ...]
```

### Example 2: Extract Full Grid

```python
# Extract complete grid with auto-generated fields
grid = await engine.extract_grid(
    documents=documents,
    fields=[],  # Empty = auto-generate
    auto_generate_fields=True
)

print(f"Grid: {len(grid['documents'])} docs × {len(grid['fields'])} fields")
print(f"Total cells: {grid['total_cells']}")
```

### Example 3: Process Single Document

```python
from app.processors import PDFProcessor

processor = PDFProcessor()

# Extract pages from PDF
pages = await processor.process("financial_report.pdf")

for page_num, content in pages:
    print(f"Page {page_num}: {len(content)} characters")
```

---

## 🔧 API Documentation

### Health Check

```bash
GET /health
```

Response:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

### Interactive API Docs

When running in debug mode, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_agents.py -v
```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `AGENTIC_API_KEY` | OpenAI/Anthropic API key | Required |
| `AGENTIC_MODEL_NAME` | AI model to use | `gpt-4-turbo-preview` |
| `DATABASE_URL` | Database connection string | SQLite |
| `MAX_FILE_SIZE_MB` | Max upload size | `50` |
| `DEFAULT_FIELD_COUNT` | Target field count | `10` |
| `LOG_LEVEL` | Logging level | `INFO` |

See `.env.example` for full configuration options.

---

## 🎓 How It Works

### Field Balance Philosophy

FinDocExtract maintains an optimal balance between:

- **Quantitative Fields (40-50%)**: Numbers, metrics, amounts
  - Examples: Revenue, Net Income, Employee Count, Growth Rate

- **Qualitative Fields (50-60%)**: Context, identifiers, categories
  - Examples: Company Name, Industry, CEO, Quarter, Region

This ensures extracted data is both **identifiable** (who/what/when/where) and **measurable** (how much).

### Example Output

For a set of financial reports, FinDocExtract might generate:

**Balanced Field Set (12 fields):**
- Qualitative (7): Company Name, Industry, CEO, Headquarters, Fiscal Year, Quarter, Sector
- Quantitative (5): Revenue, Net Income, Total Assets, Employee Count, Growth Rate

✅ Perfect 58% qualitative, 42% quantitative balance!

---

## 🛠️ Development

### Code Quality

```bash
# Format code
black app/

# Lint
flake8 app/

# Type checking
mypy app/
```

### Project Principles

- **Type Safety**: Pydantic models throughout
- **Async First**: All I/O operations are async
- **Structured Logging**: Context-rich logs with structlog
- **Error Handling**: Comprehensive try-catch with fallbacks
- **Modularity**: Clear separation of concerns

---

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Built with [PydanticAI](https://ai.pydantic.dev/) for type-safe AI agents
- Powered by [FastAPI](https://fastapi.tiangolo.com/) for modern async APIs
- Inspired by financial document processing challenges

---

## 📧 Contact

**Project Maintainer**: [Your Name](https://github.com/yourusername)

**Project Link**: [https://github.com/yourusername/FinDocExtract](https://github.com/yourusername/FinDocExtract)

---

<div align="center">

Made with ❤️ for the financial tech community

⭐ Star this repo if you find it useful!

</div>
