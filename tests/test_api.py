import sys
import os
from fastapi.testclient import TestClient

# Add project root to python path
sys.path.append(os.getcwd())

from src.api.main import app
from src.core.database import init_db, SessionLocal
from src.models.base import Paper, Interaction, ProcessingStatus
from datetime import datetime

client = TestClient(app)

def test_api():
    print("Initializing DB...")
    init_db()
    db = SessionLocal()
    
    # Create test paper
    url = "https://example.com/paper.pdf"
    paper = db.query(Paper).filter(Paper.url == url).first()
    if not paper:
        paper = Paper(
            title="API Test Paper",
            url=url,
            source="Test",
            published_date=datetime.utcnow(),
            status=ProcessingStatus.PROCESSED.value
        )
        db.add(paper)
        db.commit()
        db.refresh(paper)
    
    print(f"Testing tracking for paper {paper.id}...")
    
    
    # Test tracking endpoint
    from urllib.parse import quote
    encoded_dest = quote(paper.url, safe='')
    print(f"Requesting /track with dest={encoded_dest}")
    response = client.get(f"/track?paper_id={paper.id}&dest={encoded_dest}", follow_redirects=False)
    
    print(f"Status Code: {response.status_code}")
    if response.status_code == 307:
        print(f"Redirect Location: {response.headers['location']}")
        
        # Verify interaction logged
        interaction = db.query(Interaction).filter(Interaction.paper_id == paper.id).first()
        if interaction:
            print(f"Interaction logged: {interaction.action} at {interaction.timestamp}")
        else:
            print("Interaction NOT logged!")
    else:
        print("Redirect failed.")

if __name__ == "__main__":
    test_api()
