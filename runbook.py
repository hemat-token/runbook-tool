#!/usr/bin/env python3
"""Launcher: python3 runbook.py /path/project"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from runbookgen.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
