# ANA - AI News Agent

An intelligent multi-agent system that automates the discovery, extraction, analysis, and delivery of academic papers.

## Features
- **Automated Monitoring**: Scrapes HuggingFace Daily Papers and Facebook pages for new research.
- **Smart Extraction**: Downloads PDFs, extracts text, and generates vector embeddings.
- **AI Analysis**: Uses **Gemini 2.5 Flash** to summarize papers and find connections (RAG) to previous research.
- **Daily Digest**: Generates an HTML email digest with relevance scores and key learnings.
- **Feedback Loop**: Tracks clicks to learn user preferences over time.

## System Status

### ✅ Fully Working
- **HuggingFace Scraper**: Successfully fetches daily papers using date-specific URLs
- **PDF Download & Extraction**: Downloads PDFs and extracts text content
- **AI Summarization**: Gemini 2.5 Flash generates summaries with relevance scores (0-100)
- **Email Delivery**: Automatically sends HTML digest to your Gmail inbox
- **Click Tracking API**: FastAPI server logs clicks and redirects to papers
- **Rate Limiting**: Token bucket algorithm prevents API quota issues (0.2 req/sec)
- **Customized Scoring**: Papers scored based on relevance to LLMs, model optimization, and fraud detection

### ⚠️ Partially Working / In Development
- **Facebook Scraper**: 
  - ❌ Currently finds 0 papers (Facebook's dynamic content is difficult to scrape)
  - ✅ Verification script available (`verify_facebook.py`) with screenshot debugging
  - Requires manual refinement based on current Facebook page structure

### 🔧 Disabled for Testing
- **Vector Embeddings**: 
  - Currently **commented out** in `ExtractorAgent` to speed up testing
  - Without embeddings, the RAG (Retrieval-Augmented Generation) context is empty
  - To re-enable: Uncomment lines 106-144 in `src/agents/extractor.py`
  - Trade-off: Enables "similar papers" context but slows pipeline to ~5 seconds per chunk

### ❌ Not Yet Implemented
- **Feedback Agent**: Click data is logged but not yet used to improve relevance scoring
- **Automated Scheduling**: No cron job or scheduler (run manually with `python scripts/run_pipeline.py`)
- **Deduplication Logic**: Facebook scraper lacks robust duplicate filtering
- **Error Recovery**: Limited retry logic beyond rate limiter

### Known Limitations
- **Gemini Free Tier**: 15 RPM limit means slow processing (~5 sec per API call)
- **ChromaDB Storage**: Currently unused due to disabled embeddings (~1GB if enabled)
- **PDF Processing**: Very large PDFs (>100 pages) are truncated to 100,000 characters

## Prerequisites
- **Python 3.10+** (Recommended: Use Conda)
- **Google Gemini API Key** (Get one [here](https://aistudio.google.com/))
- **Chrome/Chromium** (for Playwright)

## Installation

1.  **Clone the repository** (if applicable) or navigate to the project directory.

2.  **Set up the environment**:
    ```bash
    # Create and activate conda environment
    conda create -n ana python=3.10
    conda activate ana

    # Install dependencies
    pip install -r requirements.txt
    
    # Install Playwright browsers
    playwright install chromium
    ```

3.  **Configure Environment Variables**:
    Create a `.env` file in the project root:
    ```bash
    cp .env.example .env
    ```
    Edit `.env` and add your API key:
    ```
    GOOGLE_API_KEY=your_actual_api_key_here
    ```

### 4. Configure Email (Optional)
To receive digest emails, add to `.env`:
```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_gmail_app_password
RECIPIENT_EMAIL=recipient@gmail.com
```
**Note**: Use a Gmail App Password (https://myaccount.google.com/apppasswords), not your regular password.

5.  **Initialize Database**:
    ```bash
    python scripts/init_db.py
    ```

## Usage

### 1. Run the Research Pipeline
This runs the full workflow: Monitor -> Extractor -> Analyst -> Delivery.
```bash
python scripts/run_pipeline.py
```
*Note: The first run might take a few minutes as it processes backlogged papers.*

### 2. View the Digest
The pipeline generates a `digest.html` file in the project root. Open it in your browser:
```bash
open digest.html
```

### 3. Start the Tracking Server
To make the "Read Paper" links in the digest work (and track your interest):
```bash
uvicorn src.api.main:app --reload
```
Now, when you click a link in the digest, it will log the click and redirect you to the paper.

### 4. Verify Facebook Scraper
To check if the Facebook scraper is working (and see what it sees):
```bash
python scripts/verify_facebook.py
```
This will save a screenshot to `facebook_debug.png`.

### 5. Verify HuggingFace Scraper
To check if the HuggingFace scraper is working (using yesterday's date to ensure papers exist):
```bash
python scripts/verify_huggingface.py
```
This will fetch papers from `https://huggingface.co/papers/date/YYYY-MM-DD` and print them.

## Architecture
-   **Monitor Agent**: `src/agents/monitor.py`
-   **Extractor Agent**: `src/agents/extractor.py`
-   **Analyst Agent**: `src/agents/analyst.py`
-   **Delivery Agent**: `src/agents/delivery.py`
-   **Rate Limiter**: `src/core/rate_limit.py` (Token Bucket algorithm for Gemini API)
-   **Database**: SQLite (`data/db/ana.db`) + ChromaDB (`data/db/chroma`)

## Troubleshooting
-   **Quota Errors**: If you hit Gemini API rate limits, wait a minute and try again. The scripts are designed to be re-runnable (idempotent).
-   **Playwright Errors**: Ensure you ran `playwright install chromium`.
