"""Statystyk: general statistics of a series, as a Python library, a CLI and servers.

The statistics of a series that any domain uses: the frequency analysis of annual
extremes with the intervals of its quantiles, the Mann-Kendall trend test with Sen's
slope, the homogeneity tests of a split series, the harmonics of the annual cycle, the
seasonality of annual extremes, events beyond a threshold, duration curves and the
daily and monthly statistics. They were cut from Hydrolog 0.12.0 with their history
(docs/decisions/001). Version 0.2.0
added the direction rose, the mean vector and the joint frequency table that
Meteorolog and Oceanolog share (docs/decisions/002).

The public API is exactly :data:`__all__` (AGI-7.1): the error classes, the error
registry, the five functions that drive any command of the catalog (AGI-2.1) --
:func:`list_commands`, :func:`command_schema`, :func:`validate_command`,
:func:`check_command` and :func:`run_command` -- and the two that write and read its
command lines, :func:`format_command` and :func:`parse_command`. The catalog is
declared once in :data:`TOOL`, from which Szkarpawa makes the command line, the MCP
and REST servers and the agent guides; a GUI that serves Statystyk builds its server
from it. The statistics live in their
modules (:mod:`statystyk.extremes`, :mod:`statystyk.stationarity`,
:mod:`statystyk.homogeneity`...) and the operation of each command in
:mod:`statystyk.operations`.

The library of the tools that compute with Statystyk on their own arrays (Hydrolog,
Meteorolog, Oceanolog) is public too, imported from ``statystyk`` itself: empirical
frequencies and plotting positions, the hydrological year of a date, its first day and
its number of days (Nogat DAT-3.4), the years that have annual values and their
extremes, the fitted GEV and its quantiles with their confidence intervals, exceedance
values of a duration curve, runs beyond a threshold, the direction rose with its check
of directions in tens, the mean vector and the joint frequency table, the frequency
analysis of a series and the registry of Statystyk's notices. The modules they live in
are not public: they may change without notice.

Importing the package reads no files, uses no network and imports no numerical
library: the functions import the catalog when they are first called, and each name
of the library its module when it is first used.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

from szkarpawa import (
    ERROR_CODES,
    CalculationError,
    ConflictError,
    ForbiddenPathError,
    InputDataError,
    InvalidParameterError,
    MissingDependencyError,
    NotFoundError,
    OutputError,
    SzkarpawaError,
)

if TYPE_CHECKING:
    from szkarpawa import CommandResult, Document, ParsedCommand

    from statystyk._hydrological_year import (
        MIN_YEAR_DAYS,
        AnnualExtremes,
        UsableYears,
        YearDays,
        YearLeftOut,
        annual_extremes,
        days_in_hydrological_year,
        hydrological_year,
        hydrological_year_start,
        record_cut_years,
        usable_years,
    )
    from statystyk._types import (
        EmpiricalFrequency,
        LowFlowEmpiricalFrequency,
        compute_non_exceedance_positions,
        compute_plotting_positions,
    )
    from statystyk.catalog.notices import NOTICES
    from statystyk.directions import (
        mean_vector,
        rose,
        sector_indices,
        tens_in_sectors,
    )
    from statystyk.duration import exceedance_values
    from statystyk.events import threshold_runs
    from statystyk.frequency import (
        FittedParameters,
        fit_l_moments,
        fit_maximum_likelihood,
        gev_quantiles,
    )
    from statystyk.intervals import (
        ConfidenceInterval,
        confidence_levels,
        interval_entries,
        intervals_not_computed,
        quantile_interval_delta,
    )
    from statystyk.joint import check_bounds, joint_frequency
    from statystyk.operations.series import FrequencyResult, series_frequency
    from statystyk.tool import TOOL

__version__ = "0.5.2.dev0"
__author__ = "Piotr de Bever"

_LIBRARY: dict[str, str] = {
    "AnnualExtremes": "statystyk._hydrological_year",
    "ConfidenceInterval": "statystyk.intervals",
    "EmpiricalFrequency": "statystyk._types",
    "FittedParameters": "statystyk.frequency",
    "FrequencyResult": "statystyk.operations.series",
    "LowFlowEmpiricalFrequency": "statystyk._types",
    "MIN_YEAR_DAYS": "statystyk._hydrological_year",
    "NOTICES": "statystyk.catalog.notices",
    "TOOL": "statystyk.tool",
    "UsableYears": "statystyk._hydrological_year",
    "YearDays": "statystyk._hydrological_year",
    "YearLeftOut": "statystyk._hydrological_year",
    "annual_extremes": "statystyk._hydrological_year",
    "check_bounds": "statystyk.joint",
    "compute_non_exceedance_positions": "statystyk._types",
    "compute_plotting_positions": "statystyk._types",
    "confidence_levels": "statystyk.intervals",
    "days_in_hydrological_year": "statystyk._hydrological_year",
    "exceedance_values": "statystyk.duration",
    "fit_l_moments": "statystyk.frequency",
    "fit_maximum_likelihood": "statystyk.frequency",
    "gev_quantiles": "statystyk.frequency",
    "hydrological_year": "statystyk._hydrological_year",
    "hydrological_year_start": "statystyk._hydrological_year",
    "interval_entries": "statystyk.intervals",
    "intervals_not_computed": "statystyk.intervals",
    "joint_frequency": "statystyk.joint",
    "mean_vector": "statystyk.directions",
    "quantile_interval_delta": "statystyk.intervals",
    "record_cut_years": "statystyk._hydrological_year",
    "rose": "statystyk.directions",
    "sector_indices": "statystyk.directions",
    "series_frequency": "statystyk.operations.series",
    "tens_in_sectors": "statystyk.directions",
    "threshold_runs": "statystyk.events",
    "usable_years": "statystyk._hydrological_year",
}
"""The library names by the module that defines them, imported on first use."""

__all__ = [
    "ERROR_CODES",
    "MIN_YEAR_DAYS",
    "NOTICES",
    "TOOL",
    "AnnualExtremes",
    "CalculationError",
    "ConfidenceInterval",
    "ConflictError",
    "EmpiricalFrequency",
    "FittedParameters",
    "ForbiddenPathError",
    "FrequencyResult",
    "InputDataError",
    "InvalidParameterError",
    "LowFlowEmpiricalFrequency",
    "MissingDependencyError",
    "NotFoundError",
    "OutputError",
    "SzkarpawaError",
    "UsableYears",
    "YearDays",
    "YearLeftOut",
    "__version__",
    "annual_extremes",
    "check_bounds",
    "check_command",
    "command_schema",
    "compute_non_exceedance_positions",
    "compute_plotting_positions",
    "confidence_levels",
    "days_in_hydrological_year",
    "exceedance_values",
    "fit_l_moments",
    "fit_maximum_likelihood",
    "format_command",
    "gev_quantiles",
    "hydrological_year",
    "hydrological_year_start",
    "interval_entries",
    "intervals_not_computed",
    "joint_frequency",
    "list_commands",
    "mean_vector",
    "parse_command",
    "quantile_interval_delta",
    "record_cut_years",
    "rose",
    "run_command",
    "sector_indices",
    "series_frequency",
    "tens_in_sectors",
    "threshold_runs",
    "usable_years",
    "validate_command",
]


def __getattr__(name: str) -> Any:
    """Import a name of the library from its module when it is first used."""
    module = _LIBRARY.get(name)
    if module is None:
        raise AttributeError(f"module 'statystyk' has no attribute {name!r}")
    import importlib

    value = getattr(importlib.import_module(module), name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    """List the public names, the library's among them."""
    return sorted(set(globals()) | set(__all__))


def list_commands(*, limit: int | None = None, cursor: str | None = None) -> Document:
    """List the commands of the catalog.

    Parameters
    ----------
    limit : int, optional
        Commands per page; ``None`` lists all of them.
    cursor : str, optional
        ``page.next_cursor`` of the previous page.

    Returns
    -------
    Document
        The ``statystyk-command-list/1`` document (``to_dict()``, ``to_json()``).

    Raises
    ------
    InvalidParameterError
        If ``limit`` or ``cursor`` is invalid.

    Examples
    --------
    >>> import statystyk
    >>> statystyk.list_commands().to_dict()["schema"]
    'statystyk-command-list/1'
    """
    from statystyk.tool import TOOL

    return TOOL.list_commands(limit=limit, cursor=cursor)


def command_schema(command: str, /) -> Document:
    """Describe one command: options, result, effects, rules, examples and errors.

    Parameters
    ----------
    command : str
        Command name (``"series trend"``) or ``operation_id``
        (``"statystyk_series_trend"``).

    Returns
    -------
    Document
        The ``statystyk-commands/1`` document holding that command.

    Raises
    ------
    NotFoundError
        If the command does not exist; ``details.suggestions`` lists similar names.

    Examples
    --------
    >>> import statystyk
    >>> statystyk.command_schema("series trend").to_dict()["commands"][0]["name"]
    'series trend'
    """
    from statystyk.tool import TOOL

    return TOOL.command_schema(command)


def validate_command(command: str, /, **options: Any) -> dict[str, Any]:
    """Validate the options of a command and fill in the defaults, without effects.

    Parameters
    ----------
    command : str
        Command name or ``operation_id``.
    **options
        The options of the command, named as in its catalog entry.

    Returns
    -------
    dict
        The normalized options with the defaults applied.

    Raises
    ------
    NotFoundError
        If the command does not exist.
    InvalidParameterError
        If an option is unknown, missing, of the wrong type or out of range
        (``details.option`` and ``details.reason`` say which).

    Examples
    --------
    >>> import statystyk
    >>> statystyk.validate_command("series trend", values=[1.0, 3.0, 2.0])["alpha"]
    0.05
    """
    from statystyk.tool import TOOL

    return TOOL.validate_command(command, options)


def check_command(command: str, /, **options: Any) -> CommandResult:
    """Plan a writing command without effects (the plan of ``--check``).

    Statystyk's own commands write no file, so only a framework command that writes
    has a plan.

    Parameters
    ----------
    command : str
        Command name or ``operation_id`` of a command that writes a file.
    **options
        The options of the command.

    Returns
    -------
    CommandResult
        The result envelope with ``check`` true.

    Raises
    ------
    InvalidParameterError
        If the command is read-only (it has no plan) or the options are invalid.
    """
    from statystyk.tool import TOOL

    return TOOL.check_command(command, options)


def run_command(command: str, /, **options: Any) -> CommandResult:
    """Run a command of the catalog and return its result envelope.

    Parameters
    ----------
    command : str
        Command name or ``operation_id``.
    **options
        The options of the command, named as in its catalog entry.

    Returns
    -------
    CommandResult
        The ``statystyk-result/1`` envelope (``to_dict()``, ``to_json()``).

    Raises
    ------
    SzkarpawaError
        The error of the command, with ``code``, ``details`` and ``hint``.

    Examples
    --------
    >>> import statystyk
    >>> envelope = statystyk.run_command("series trend", values=[1.0, 2.0, 4.0, 3.0])
    >>> envelope.to_dict()["status"]
    'ok'
    """
    from statystyk.tool import TOOL

    return TOOL.run_command(command, options)


def format_command(
    command: str,
    options: Mapping[str, Any] | None = None,
    run: Mapping[str, Any] | None = None,
) -> str:
    """Write the canonical command line of a call (AGI-2.1).

    Parameters
    ----------
    command : str
        Command name (``"series trend"``) or ``operation_id``.
    options : Mapping[str, Any], optional
        The options of the call, named as in the catalog entry (JSON-native values;
        ``None`` is "not given").
    run : Mapping[str, Any], optional
        Run flags: ``json``, ``verbose``, ``quiet`` (booleans) and ``lang``
        (``"pl"`` or ``"en"``).

    Returns
    -------
    str
        ``statystyk <group> <verb> --option value ...``.

    Examples
    --------
    >>> import statystyk
    >>> statystyk.format_command("series trend", {"values": [1, 2, 3]})
    'statystyk series trend --values 1,2,3'
    """
    from statystyk.tool import TOOL

    return TOOL.format_command(command, options, run=run)


def parse_command(line: str) -> ParsedCommand:
    """Read a command line of Statystyk (AGI-2.1).

    Parameters
    ----------
    line : str
        A line of the program, ``statystyk <group> <verb> --option value ...``.

    Returns
    -------
    ParsedCommand
        The command, its options and its run flags.

    Examples
    --------
    >>> import statystyk
    >>> statystyk.parse_command("statystyk series trend --values 1,2,3").command
    'series trend'
    """
    from statystyk.tool import TOOL

    return TOOL.parse_command(line)
