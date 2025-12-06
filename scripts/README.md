# Scripts Directory

This directory contains utility scripts for the ANA (Academic News Aggregator) project.

## Structure

### 📁 `testing/`
Test scripts for individual components and integrations:
- `test_analyst.py` - Test the analyst agent
- `test_api.py` - Test API endpoints
- `test_delivery.py` - Test delivery/email functionality
- `test_email.py` - Test email configuration
- `test_embedding.py` - Test embedding generation
- `test_extractor.py` - Test the extractor agent
- `test_monitor.py` - Test the monitor agent
- `test_pipeline_simple.py` - Simple pipeline integration test

### 🔍 `debug/`
Debugging and verification scripts for external services:
- `debug_gemini.py` - Debug Google Gemini API connections
- `debug_hang.py` - Debug hanging/blocking issues
- `verify_facebook.py` - Verify Facebook integration
- `verify_huggingface.py` - Verify HuggingFace integration

### ⚙️ `setup/`
Database and storage initialization/verification:
- `init_db.py` - Initialize the SQLite database
- `check_vectordb.py` - Check ChromaDB vector store contents

### 🚀 Main Scripts
- `run_pipeline.py` - Execute the complete research intelligence pipeline

## Usage

### Run the Full Pipeline
```bash
python scripts/run_pipeline.py
```

### Initialize Database
```bash
python scripts/setup/init_db.py
```

### Run Tests
```bash
# Test a specific component
python scripts/testing/test_analyst.py

# Test the API
python scripts/testing/test_api.py
```

### Debug Issues
```bash
# Debug Gemini API connectivity
python scripts/debug/debug_gemini.py

# Check vector database
python scripts/setup/check_vectordb.py
```
