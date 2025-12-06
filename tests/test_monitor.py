import sys
import os

# Add project root to python path
sys.path.append(os.getcwd())

from src.agents.monitor import MonitorAgent
from src.core.database import init_db

def test_monitor():
    print("Initializing DB...")
    init_db()
    
    agent = MonitorAgent()
    print("Fetching HuggingFace papers...")
    papers = agent.fetch_huggingface_daily()
    print(f"Found {len(papers)} HF papers.")

    print("Fetching Facebook papers...")
    fb_papers = agent.scrape_facebook()
    print(f"Found {len(fb_papers)} FB papers.")
    
    all_papers = papers + fb_papers
    
    print(f"Total papers found: {len(all_papers)}")
    for p in all_papers[:5]:
        print(f"- [{p.source}] {p.title} ({p.url})")
    
    print("Saving papers...")
    agent.save_papers(all_papers)
    print("Done.")

if __name__ == "__main__":
    test_monitor()
