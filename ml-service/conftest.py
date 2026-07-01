"""
Root conftest.py — makes the ml-service directory the Python root for pytest.
This allows all test files to use `from app.x import y` without installing
the package or manually manipulating sys.path in each test file.
"""
import sys
from pathlib import Path

# Insert the ml-service directory (this file's parent) at the front of sys.path
# so that `from app.x import y` resolves correctly from any working directory.
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
