import argparse
import logging
from logging import DEBUG
from pathlib import Path

from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler(rich_tracebacks=True)],
)

LOGGER = logging.getLogger("rich")


def manage_args() -> argparse.Namespace:
    """Parse the arguments of the program.

    Returns
    -------
    argparse.Namespace
        Command line arguments of the program.

    """
    parser = argparse.ArgumentParser(
        description="""Poppyyyyy.""",
        prog="poppy",
    )

    parser.add_argument(
        "-f",
        "--f",
        dest="file",
        type=Path,
        help="Run a file contianing a Poppy script.",
    )

    parser.add_argument(
        "-i",
        "--interactive",
        dest="interactive",
        action="store_true",
        help="Use Poppy's REPL interactively.",
    )

    parser.add_argument(
        "-v",
        "--verbose",
        action="count",
        default=0,
        help="Defines the verbosity of the logger:"
        " None -> (NORMAL)."
        " -v  -> (DEBUG)."
        " -vv -> (SPAM).",
    )

    return parser.parse_args()


def init_logger(verbosity):
    match verbosity:
        case 1:
            LOGGER.setLevel(DEBUG)
    # todo add levels
