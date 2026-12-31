"""Capture Store screenshots of the running window, one per diagram type.

Renders each diagram and saves a PNG of the whole window at 1600x1000 (the
Microsoft Store asks for 1366x768 or larger, .png, under 50 MB).

Usage::

    uv run python scripts/screenshots.py              # every type, light theme
    uv run python scripts/screenshots.py --dark       # dark preview background
    uv run python scripts/screenshots.py flowchart usecase
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault(
    "QTWEBENGINE_CHROMIUM_FLAGS", "--no-sandbox --disable-gpu --disable-dev-shm-usage"
)
os.environ.setdefault("QT_LOGGING_RULES", "qt.webenginecontext.debug=false")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from PyQt6.QtCore import QEventLoop, QTimer  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from diagram_maker.document import sample  # noqa: E402
from diagram_maker.preview import WEBENGINE_ERROR  # noqa: E402
from diagram_maker.specs import SPEC_ORDER  # noqa: E402
from diagram_maker.window import MainWindow  # noqa: E402

WIDTH = 1600
HEIGHT = 1000
FIRST_SETTLE_MS = 9000
SETTLE_MS = 2500


def settle(milliseconds: int) -> None:
    loop = QEventLoop()
    QTimer.singleShot(milliseconds, loop.quit)
    loop.exec()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("types", nargs="*", help="diagram types to capture (default: all)")
    parser.add_argument("--dark", action="store_true", help="use a dark preview background")
    parser.add_argument("--size", default=f"{WIDTH}x{HEIGHT}", help="window size, WIDTHxHEIGHT")
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "screenshots")
    arguments = parser.parse_args()

    width, _, height = arguments.size.partition("x")
    width, height = int(width or WIDTH), int(height or HEIGHT)

    types = arguments.types or list(SPEC_ORDER)
    unknown = [key for key in types if key not in SPEC_ORDER]
    if unknown:
        print(f"unknown diagram types: {unknown}", file=sys.stderr)
        return 2

    if WEBENGINE_ERROR is not None:
        print(f"note: no embedded preview ({WEBENGINE_ERROR}); the diagram will be missing")

    application = QApplication(sys.argv)
    window = MainWindow(sample(types[0]))
    window.resize(width, height)
    window.show()
    if arguments.dark:
        window.preview.set_dark(True)

    suffix = "dark" if arguments.dark else "light"
    arguments.out.mkdir(parents=True, exist_ok=True)

    for index, key in enumerate(types):
        if index:
            window._load_document(sample(key), None)
            application.processEvents()
        settle(FIRST_SETTLE_MS if index == 0 else SETTLE_MS)
        application.processEvents()

        target = arguments.out / f"{suffix}-{key}.png"
        window.grab().save(str(target))
        print(f"wrote {target} ({target.stat().st_size:,} bytes)")

    window.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
