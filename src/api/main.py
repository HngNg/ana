from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime
from src.core.database import get_db
from src.models.base import Interaction, Paper

app = FastAPI(title="Research Intelligence Tracker")

@app.get("/track")
def track_click(
    paper_id: int,
    dest: str,
    db: Session = Depends(get_db)
):
    """
    Logs the click and redirects to the destination URL.
    """
    # Log interaction
    interaction = Interaction(
        paper_id=paper_id,
        action="click",
        timestamp=datetime.utcnow()
    )
    db.add(interaction)
    db.commit()
    
    return RedirectResponse(url=dest)

@app.get("/")
def root():
    return {"message": "Research Intelligence Tracker is running"}
