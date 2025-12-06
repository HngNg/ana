#!/usr/bin/env python
import sys
import os
sys.path.append(os.getcwd())

print("Step 1: Imports starting...", flush=True)

import logging
logging.basicConfig(level=logging.INFO)

print("Step 2: Importing database...", flush=True)
from src.core.database import SessionLocal

print("Step 3: Importing models...", flush=True)
from src.models.base import Paper, ProcessingStatus

print("Step 4: Importing ExtractorAgent...", flush=True)
from src.agents.extractor import ExtractorAgent

print("Step 5: All imports done!", flush=True)

db = SessionLocal()
print(f"Step 6: Database connected. Checking papers...", flush=True)

papers = db.query(Paper).all()
print(f"Found {len(papers)} papers total", flush=True)

for p in papers:
    print(f"  Paper {p.id}: {p.status}", flush=True)
