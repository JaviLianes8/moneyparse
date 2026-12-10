"""Allow ``python -m moneyparse``."""

from __future__ import annotations

import sys

from ._cli import entrypoint

if __name__ == "__main__":
    sys.exit(entrypoint())
