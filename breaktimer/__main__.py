"""Module entrypoint for `python -m breaktimer`."""

from __future__ import annotations

import sys

from .breaktimer import main

if __name__ == "__main__":
    sys.exit(main())
