"""Create an isolated development environment, then run both CAD checks."""
from pathlib import Path
import subprocess
import sys
import tempfile
import venv

root = Path(__file__).resolve().parent
if sys.version_info[:2] != (3, 13) or sys.maxsize < 2**32:
    sys.exit("Use 64-bit CPython 3.13 (tested with 3.13.17)")
work = Path(tempfile.mkdtemp(prefix="nim-dev-"))
print(f"Development directory: {work}", flush=True)
env = work / "env"
venv.create(env, with_pip=True)
python = env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
print(f"Python: {python}", flush=True)
subprocess.run([python, "-m", "pip", "install", "--only-binary=:all:",
                "-r", root / "requirements-cad.txt"], check=True)
subprocess.run([python, "-m", "pip", "check"], check=True)
subprocess.run([python, root / "reproduce.py", "--out", work / "result"], check=True)
