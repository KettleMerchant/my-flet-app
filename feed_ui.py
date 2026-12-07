"""
Component Locator - Convenience launcher for local development.

Forwards directly to `src/main.py` so running `python feed_ui.py`,
`flet run feed_ui.py`, or `python src/main.py` all run the exact same app.
"""

import os
import sys

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from main import *  # noqa: F401,F403
import flet as ft
from main import TEMP_UPLOAD_FOLDER, main

if __name__ == "__main__":
    ft.run(
        main,
        upload_dir=TEMP_UPLOAD_FOLDER,
        assets_dir=TEMP_UPLOAD_FOLDER,
    )
