#!/usr/bin/env python
import sys
import os
sys.path.append(os.getcwd())

import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

print("Starting embedding test...", flush=True)

from src.core.vector_store import get_vector_store
from langchain_core.documents import Document

print("Creating vector store...", flush=True)
vector_store = get_vector_store()

print("Creating test document...", flush=True)
test_doc = Document(
    page_content="This is a short test to see if embedding works.",
    metadata={"test": "true"}
)

print("Attempting to add document (this will call Gemini API)...", flush=True)

from src.core.rate_limit import GEMINI_RATE_LIMITER
print("Acquiring rate limit token...", flush=True)
GEMINI_RATE_LIMITER.acquire()

print("Adding document to vector store...", flush=True)
vector_store.add_documents([test_doc])

print("✓ Success! Embedding works.", flush=True)
