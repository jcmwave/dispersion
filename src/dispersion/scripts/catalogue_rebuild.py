#!/usr/bin/env python
"""
setup the disperion database file structure and configuration file
"""

import argparse
from collections.abc import Sequence

from dispersion import __version__, rebuild_catalogue

def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Rebuild the configured dispersion material catalogue."
    )
    parser.add_argument(
        "--version",
        action="version",
        version="dispersion %(prog)s {}".format(__version__),
    )
    parser.parse_args(argv)
    rebuild_catalogue()

if __name__ == "__main__":
    main()
