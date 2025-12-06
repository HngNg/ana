import sys
import os
import time

# Add project root to python path
sys.path.append(os.getcwd())

from src.core.database import init_db
from src.agents.monitor import MonitorAgent
from src.agents.extractor import ExtractorAgent
from src.agents.analyst import AnalystAgent
from src.agents.delivery import DeliveryAgent
import logging

# Configure logging to show progress
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def run_pipeline():
    print("=== Starting Research Intelligence Pipeline ===")
    
    # 0. Init
    init_db()
    
    # 1. Monitor
    print("\n[1/4] Running Monitor Agent...")
    monitor = MonitorAgent()
    # For speed, we might want to mock this or limit it, but let's run real scraping
    # It might take a minute
    monitor.run(limit=4)
    
    # 2. Extractor
    print("\n[2/4] Running Extractor Agent...")
    extractor = ExtractorAgent()
    extractor.run_batch()
    
    # 3. Analyst
    print("\n[3/4] Running Analyst Agent...")
    analyst = AnalystAgent()
    analyst.run_batch()
    
    # 4. Delivery
    print("\n[4/4] Running Delivery Agent...")
    delivery = DeliveryAgent()
    digest_path = delivery.run()
    
    print(f"\n=== Pipeline Complete ===")
    print(f"Digest available at: {digest_path}")

if __name__ == "__main__":
    run_pipeline()
