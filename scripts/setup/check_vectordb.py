#!/usr/bin/env python
"""Quick script to check ChromaDB contents"""
import sys
import os
sys.path.append(os.getcwd())

from src.core.vector_store import get_vector_store

print("Checking ChromaDB...", flush=True)
vs = get_vector_store()

# Get collection count
collection = vs._collection
count = collection.count()

print(f"✓ ChromaDB has {count} embedded chunks", flush=True)

if count > 0:
    print("\nSample metadata:")
    results = collection.get(limit=3, include=['metadatas'])
    for i, meta in enumerate(results['metadatas']):
        print(f"  Chunk {i+1}: Paper ID {meta.get('paper_id', 'unknown')}")
