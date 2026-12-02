import os
import sys

# Make the project root importable when running `pytest` from anywhere.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# db.py refuses to import without a DATABASE_URL; use a throwaway one for tests.
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
