"""Helpers shared by the operations: errors about options.

They raise :class:`~szkarpawa.exceptions.InvalidParameterError` with the same
``details`` vocabulary as the catalog's validation (``option`` and ``reason``), so an
error raised by an operation looks like one raised by the catalog.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from szkarpawa.exceptions import InvalidParameterError

__all__ = ["forbid_options", "option_error"]


def option_error(
    option: str,
    reason: str,
    message: str,
    *,
    hint: str | None = None,
    **details: Any,
) -> InvalidParameterError:
    """Build a validation error about one option.

    Parameters
    ----------
    option : str
        Name of the offending option (``details["option"]``).
    reason : str
        Machine-readable reason (``required``, ``one_of``, ``choice``,
        ``not_applicable``, ``conflict``, ``type``...).
    message : str
        English message.
    hint : str, optional
        One-line remediation suggestion.
    **details
        Further JSON-compatible ``details`` entries.

    Returns
    -------
    InvalidParameterError
        The exception to ``raise``.
    """
    return InvalidParameterError(
        message,
        details={"option": option, "reason": reason, **details},
        hint=hint,
    )


def forbid_options(
    given: Mapping[str, object], *, context: str, hint: str | None = None
) -> None:
    """Fail when an option that does not apply to the chosen variant is given.

    Parameters
    ----------
    given : Mapping[str, object]
        Option values that must be absent (``None``) in this variant.
    context : str
        The variant, for the message (``"hyetograph_type is block"``).
    hint : str, optional
        Remediation suggestion.

    Raises
    ------
    InvalidParameterError
        With ``reason = "not_applicable"`` naming the first option that is given.
    """
    for option, value in given.items():
        if value is not None:
            raise option_error(
                option,
                "not_applicable",
                f"Option {option!r} does not apply when {context}",
                hint=hint,
            )
