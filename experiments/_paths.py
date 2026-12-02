import pathlib, sys

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

def setup_paths() -> pathlib.Path:
    paths = [str(PROJECT_ROOT / "src")] + [str(p) for p in sorted((PROJECT_ROOT / "experiments").glob("[0-9]*"))]
    for p in reversed(paths):
        if p not in sys.path:
            sys.path.insert(0, p)
    return PROJECT_ROOT
