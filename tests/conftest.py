import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "color-cycling" / "scripts"
sys.path.insert(0, str(SCRIPTS))
