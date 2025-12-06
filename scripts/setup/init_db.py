import sys
import os

# Add project root to python path
sys.path.append(os.getcwd())

from src.core.database import init_db

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("Database initialized successfully at data/db/ana.db")
