"""The former names of options in a call from Python (Nogat AGI-3.20).

A former name is declared once, with its option in the catalog
(``Option.deprecated_names`` and ``Option.merges``): the framework takes it in the
command line, ``run_command``, MCP and REST. :func:`takes_former_names` lets a public
function take it too, so a program that calls it has the same time to change.
:data:`REMOVED_IN` ends that time everywhere.
"""

from __future__ import annotations

import functools
import inspect
import warnings
from collections.abc import Callable
from typing import Any, Final, cast

from szkarpawa import Deprecated

__all__ = ["REMOVED_IN", "takes_former_names"]

REMOVED_IN: Final = "0.6.0"
"""The version that removes the former names of options (``Tool.removed_in``)."""


def takes_former_names[**P, R](
    command: str,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Let the function of a command take the former names of its options.

    A former name does what the option does and warns
    (:class:`~szkarpawa.Deprecated`, a ``DeprecationWarning``). The signature stays
    that of the current names.

    Parameters
    ----------
    command : str
        The command whose options the keywords of the function are.

    Returns
    -------
    callable
        The decorator.
    """

    def decorate(function: Callable[P, R]) -> Callable[P, R]:
        current = frozenset(inspect.signature(function).parameters)

        @functools.wraps(function)
        def call(*args: P.args, **kwargs: P.kwargs) -> R:
            if current.issuperset(kwargs):
                return function(*args, **kwargs)
            # the catalog imports the names of the operations
            from statystyk.tool import TOOL

            options, former = TOOL.get_command(command).current_options(kwargs)
            for old, new in former:
                warnings.warn(
                    Deprecated(name=old, replacement=new, removed_in=REMOVED_IN),
                    stacklevel=2,
                )
            return cast("Callable[..., R]", function)(*args, **cast(Any, options))

        return call

    return decorate
