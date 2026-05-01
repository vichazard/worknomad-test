import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC_PATHS = [
    ROOT / "services/auth-service/src",
    ROOT / "services/submission-service/src",
    ROOT / "services/classifier-service/src",
    ROOT / "shared/src",
]

for src_path in SRC_PATHS:
    path_str = str(src_path)
    if path_str not in sys.path:
        sys.path.insert(0, path_str)
