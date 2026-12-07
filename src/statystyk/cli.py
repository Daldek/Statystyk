"""The command line of Statystyk: the console script ``statystyk``.

Szkarpawa makes it from the catalog (:data:`statystyk.tool.TOOL`):
``statystyk <group> <verb> --option value``, ``--json``, ``--schema``, ``--lang``,
``statystyk mcp`` and ``statystyk server``.
"""

from __future__ import annotations

import sys

__all__ = ["main"]


def main(argv: list[str] | None = None) -> int:
    """Run the command line of Statystyk.

    Parameters
    ----------
    argv : list of str, optional
        The arguments without the program name; ``sys.argv[1:]`` by default.

    Returns
    -------
    int
        The exit code.
    """
    from szkarpawa.cli import main as run

    from statystyk.tool import TOOL

    return run(TOOL, sys.argv[1:] if argv is None else argv)


if __name__ == "__main__":
    sys.exit(main())
