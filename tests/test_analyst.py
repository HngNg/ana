import sys
import os
import logging

# Add project root to python path
sys.path.append(os.getcwd())
logging.basicConfig(level=logging.INFO)

from src.agents.analyst import AnalystAgent
from src.models.base import Paper
from src.core.database import SessionLocal

def test_analyst():
    db = SessionLocal()
    
    # Find a paper that has a local PDF (from extractor test)
    paper = db.query(Paper).filter(Paper.local_pdf_path != None).first()
    
    if not paper:
        print("No paper with PDF found. Run test_extractor.py first.")
        return
    
    print(f"Analyzing paper: {paper.title} ({paper.id})")
    
    agent = AnalystAgent()
    agent.analyze_paper(paper.id)
    
    # Verify
    db.refresh(paper)
    print("\n--- Result ---")
    if paper.summary:
        print(f"Summary: {paper.summary[:100]}...")
        print(f"Key Learnings: {paper.key_learnings[:100]}...")
        print(f"Score: {paper.relevance_score}")
    else:
        print("Analysis failed (Summary is None).")

if __name__ == "__main__":
    test_analyst()
