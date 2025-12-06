import sys
import os
sys.path.append(os.getcwd())

import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

from src.agents.extractor import ExtractorAgent
from src.models.base import Paper, ProcessingStatus
from src.core.database import SessionLocal

print("=== Simple Extractor Test ===", flush=True)

db = SessionLocal()
pending = db.query(Paper).filter(Paper.status == ProcessingStatus.PENDING.value).first()

if not pending:
    print("No pending papers found!", flush=True)
    exit(0)

print(f"\nProcessing paper {pending.id}: {pending.title}", flush=True)

extractor = ExtractorAgent()
extractor.process_paper(pending.id)

print(f"\n✓ Done! Check status with: sqlite3 data/db/ana.db 'SELECT id, status FROM papers WHERE id={pending.id};'", flush=True)
