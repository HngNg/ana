import sys
import os
from datetime import datetime

# Add project root to python path
sys.path.append(os.getcwd())

from src.agents.extractor import ExtractorAgent
from src.models.base import Paper, ProcessingStatus
from src.core.database import init_db, SessionLocal

def test_extractor():
    print("Initializing DB...")
    init_db()
    db = SessionLocal()
    
    # Create a test paper
    test_url = "https://huggingface.co/papers/1706.03762" # Attention Is All You Need
    paper = db.query(Paper).filter(Paper.url == test_url).first()
    
    if not paper:
        print("Creating test paper...")
        paper = Paper(
            title="Attention Is All You Need",
            url=test_url,
            source="Test",
            published_date=datetime.utcnow(),
            status=ProcessingStatus.PENDING.value
        )
        db.add(paper)
        db.commit()
        db.refresh(paper)
    else:
        print("Test paper already exists, resetting status...")
        paper.status = ProcessingStatus.PENDING.value
        db.commit()
    
    print(f"Processing paper {paper.id}...")
    agent = ExtractorAgent()
    agent.process_paper(paper.id)
    
    # Verify
    db.refresh(paper)
    print(f"Status: {paper.status}")
    print(f"Local Path: {paper.local_pdf_path}")
    print(f"Error: {paper.error_message}")
    
    if paper.status == ProcessingStatus.PROCESSED.value:
        print("Success!")
    else:
        print("Failed.")

if __name__ == "__main__":
    test_extractor()
