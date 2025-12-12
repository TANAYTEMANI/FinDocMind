# FinDocMind - Quick Start Guide

## 🚀 How to Run the Project

### Option 1: Automated Setup (Recommended)

```bash
cd FinDocMind

# Run the setup script
./setup.sh

# After setup, start the server
source venv/bin/activate
python -m uvicorn app.main:app --reload --port 8000
```

### Option 2: Manual Setup

```bash
cd FinDocMind

# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment
cp .env.example .env
# Edit .env and add your AGENTIC_API_KEY

# 4. Initialize database
python3 -c "import asyncio; from app.core.database import init_db; asyncio.run(init_db())"

# 5. Start the server
python -m uvicorn app.main:app --reload --port 8000
```

## 🌐 Access the Application

Once the server is running, open your browser and visit:

- **Frontend UI**: http://localhost:8000/static/index.html
- **API Docs** (Swagger): http://localhost:8000/docs
- **API Docs** (ReDoc): http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 📝 Required Configuration

Before running, you **MUST** add your API key to `.env`:

```bash
# Open .env file
nano .env  # or use your favorite editor

# Add your OpenAI API key
AGENTIC_API_KEY=sk-your-actual-api-key-here
```

## 🎨 Using the Frontend

1. **Upload Documents**
   - Drag and drop PDF, Excel, or CSV files
   - Or click "Browse Files" to select files

2. **Configure Options**
   - Auto-generate fields (recommended)
   - Or manually specify fields
   - Set target field count (default: 12)
   - Optional: Add field guidance

3. **Start Extraction**
   - Click "Start Extraction"
   - Watch the AI process your documents
   - View results in the extraction grid

4. **Export Results**
   - Export to CSV or JSON
   - Use in your own applications

## 🧪 Testing the Backend

Test the API directly using Python:

```python
import asyncio
from app.services import ExtractionEngine

async def test():
    engine = ExtractionEngine()
    
    documents = [
        {
            "id": "doc1",
            "name": "test.pdf",
            "file_path": "./data/uploads/test.pdf"
        }
    ]
    
    result = await engine.generate_fields_auto(documents)
    print("Fields:", result['final_fields'])

asyncio.run(test())
```

## 📊 Example API Calls

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# Get API info
curl http://localhost:8000/
```

### Using Python requests

```python
import requests

# Health check
response = requests.get("http://localhost:8000/health")
print(response.json())
```

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Use a different port
python -m uvicorn app.main:app --reload --port 8001
```

### Database Issues

```bash
# Reset database
rm findocextract.db
python3 -c "import asyncio; from app.core.database import init_db; asyncio.run(init_db())"
```

### Module Not Found Errors

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

## 🛑 Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

## 📱 Development Mode vs Production

### Development (Default)
- Hot reload enabled
- API docs available at `/docs`
- Debug logging
- CORS allows all origins

### Production
Edit `.env`:
```bash
DEBUG=False
```

Then run without `--reload`:
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 🎓 Next Steps

1. Upload some sample documents
2. Test the field extraction
3. Explore the API documentation
4. Customize the agents for your use case
5. Deploy to production (see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md))

---

**Need Help?** Check the full [README.md](README.md) for comprehensive documentation.
