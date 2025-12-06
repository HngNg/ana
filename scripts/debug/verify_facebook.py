import sys
import os
import logging

# Add project root to python path
sys.path.append(os.getcwd())
logging.basicConfig(level=logging.INFO)

from src.agents.monitor import MonitorAgent

def verify_facebook():
    print("=== Verifying Facebook Scraper ===")
    agent = MonitorAgent()
    
    # Run with headless=True (default) but save screenshot
    # We can't easily run headless=False in this environment if there's no display, 
    # but the user can run it locally with headless=False if they want.
    screenshot_path = "facebook_debug.png"
    
    print(f"Scraping... (Screenshot will be saved to {screenshot_path})")
    papers = agent.scrape_facebook(screenshot_path=screenshot_path)
    
    print(f"\nFound {len(papers)} papers.")
    for p in papers:
        print(f"- {p.title}: {p.url}")
        
    print("\nCheck 'facebook_debug.png' to see what the scraper saw.")

if __name__ == "__main__":
    verify_facebook()
