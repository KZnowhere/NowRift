"""Route legacy CLI calls through staging. Imported drawing functions stay usable."""

from pathlib import Path
import subprocess
import sys


def redirect_legacy():
    pipeline = Path(__file__).with_name("generate-pixel-art.py")
    if pipeline.exists():  # Only the isolated staging directory lacks the publisher.
        raise SystemExit(
            subprocess.call([sys.executable, str(pipeline), *sys.argv[1:]])
        )
