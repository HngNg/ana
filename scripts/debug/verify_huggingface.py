import sys
import os
import logging
from datetime import datetime

# Add project root to python path
sys.path.append(os.getcwd())
logging.basicConfig(level=logging.INFO)

from src.agents.monitor import MonitorAgent

def verify_huggingface():
    print("=== Verifying HuggingFace Scraper ===")
    agent = MonitorAgent()
    
    # Use yesterday's date (2025-12-05) to ensure we have papers
    today = "2025-12-05"
    print(f"Fetching papers for date: {today}")
    
    # Get initial count
    from src.core.database import SessionLocal
    from src.models.base import Paper
    db = SessionLocal()
    initial_count = db.query(Paper).filter(Paper.source == "HuggingFace").count()
    print(f"Initial HF papers in DB: {initial_count}")

    papers = agent.fetch_huggingface_daily(date_str=today)
    
    # Save them so we can see the count increase (MonitorAgent.run does this, but fetch_ just returns them)
    if papers:
        agent.save_papers(papers)
    
    final_count = db.query(Paper).filter(Paper.source == "HuggingFace").count()
    print(f"Final HF papers in DB: {final_count}")
    
    print(f"\nFound {len(papers)} NEW papers.")
    for p in papers:
        print(f"- {p.title}: {p.url}")
        
    if len(papers) == 0 and final_count > 0:
        print("\n(Note: 0 new papers found, but papers already exist in DB. The scraper likely skipped them as duplicates.)")

if __name__ == "__main__":
    verify_huggingface()
