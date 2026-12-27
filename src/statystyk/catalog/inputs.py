"""Inputs from files or inline JSON: a series and IMGW-PIB's half-year characteristics.

Long data must not be pasted by agents, so every operation that takes a series accepts
either inline values or a file. This module turns both into the objects the statistics
work with:

* :func:`load_series` -- ``values`` with ``dates`` or ``years`` inline *or*
  ``input_file`` + ``value_column`` (+ ``date_column`` or ``year_column``) ->
  :class:`Series` (NumPy arrays; dates as ``datetime64[D]``, years as integers);
* :func:`load_columns` -- several numeric columns of one table, inline lists *or*
  ``input_file`` with a column option each -> :class:`Columns` (a direction with its
  magnitude, two magnitudes of a joint table);
* :func:`load_half_years` -- IMGW-PIB's half-year characteristics of one variable from
  Obserwator's export of ``pl.imgw.hydro_semiannual`` *or* its records inline
  (``half_years``) -> :class:`~statystyk.half_years.HalfYearValues`;
* :func:`read_table` -- the generic file reader behind them.

Files
-----
CSV (comma or semicolon, detected from the header; UTF-8 with or without BOM; a header
row; quoted fields; CRLF or LF; rows without any content are skipped) and JSON. The CSV
written by Obserwator ``export_series``
(``date,year,Q [m3/s],Q_flag,...,attribution,terms_notice``; 3.0.x and older put
``attribution_source,attribution_processed`` before them) loads without preprocessing.
JSON may be a list of records, an object of equal-length columns, or a plain list of
numbers (one column called ``values``); a missing JSON value is ``null`` (``NaN`` is
not JSON and is rejected). Obserwator's JSON export (``obserwator-series-export/1``) is
read as its CSV: the same columns, each variable with its unit in brackets.

A station's series ``hydrolog-series/1`` (ADR-0020), alone or as the payload of
Archiwista's hand-off ``nogat-handoff/1``, is read as two columns (ADR-0068): ``date``
(``step`` ``day``) or ``year`` (``step`` ``year``) and its ``variable`` (``Q``), its
``null`` values missing. A series takes these columns when its column options are left
out, so daily values keep their dates and annual values their years; a hand-off's
``attribution`` and ``terms_notice`` are its lines. A hand-off with another payload is
refused (``details.reason`` ``handoff_payload``), and so are annual values where a
command needs dates (``annual_series``) or annual minima where it needs maxima
(``annual_minima``, by the operation). A series may name its ``provider``,
``station_code`` (or ``station``), ``dataset`` and ``interval`` (Nogat DAT); a field the
reader does not know is passed over.

A file whose rows have a time that no option names (a column ``date``, ``time`` or
``year``) keeps it in :attr:`Series.unnamed_time`, from which the operations that take
annual values say when the rows are not one a year or not in order.

A column of directions is in degrees: one whose header declares another unit
(``[rad]``) is refused (``unit_mismatch``).

Attribution
-----------
The lines the data providers' terms require travel with the data (Nogat DEV-20.5,
DEV-20.6): the CSV columns ``attribution`` and ``terms_notice`` (one line per cell from
the first data row down, a cell may hold several lines) and the columns
``attribution_source`` and ``attribution_processed`` of the files of Obserwator 3.0.x
and older (3.1.0 no longer writes them, Nogat ECO-082) are not data: :func:`read_table`
leaves them out of the table, keeps their lines in :attr:`Table.attribution` and cites
them for the run (:func:`statystyk._attribution.cite`). The fields ``attribution`` and
``terms_notice`` of a JSON object (a table of columns, a network, a watershed) are cited
the same way.

Numbers are read from ``12.5`` or ``12,5`` (decimal comma); an empty cell, ``NaN``,
``NA``, ``N/A``, ``null`` and ``none`` are missing values (``NaN``). A column name is
matched exactly or, when unique, by its name without the ``[unit]`` suffix (``Q``
finds ``Q [m3/s]``). A column of a file that has decimal points and a cell such as
``1,234`` holds separators of thousands and is refused (``thousands_separator``), and so
is one with decimal commas and ``1.234``. Dates are ISO ``YYYY-MM-DD`` (a midnight time
part is ignored) and must be strictly increasing in a series; so must the years of
annual values without dates, whole numbers.

Errors
------
A missing file is :class:`~szkarpawa.NotFoundError`; an unreadable or
malformed file (encoding, syntax, missing column, bad number or date) is
:class:`~szkarpawa.InputDataError` with ``details`` ``path`` and ``reason``
(and ``column``, ``row`` -- the 1-based data row -- ``value``, ``available`` where they
apply). A wrong combination of inline arguments is
:class:`~szkarpawa.InvalidParameterError` with ``details.option``.
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import json
import math
import numbers
import os
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import (
    TYPE_CHECKING,
    Any,
    Final,
    NamedTuple,
    NoReturn,
)

import numpy as np
from numpy.typing import NDArray
from szkarpawa import (
    InputDataError,
    InvalidParameterError,
    NotFoundError,
    UnknownField,
    cite,
    describe_input,
    notify,
    read_field,
    unknown_fields,
)

from statystyk._attribution import (
    CSV_COLUMNS,
    Attribution,
    lines_of_columns,
    lines_of_document,
)

if TYPE_CHECKING:
    from statystyk.half_years import HalfYearValues

__all__ = [
    "HANDOFF_SCHEMA",
    "SERIES_SCHEMA",
    "Columns",
    "Series",
    "SeriesColumns",
    "Table",
    "load_columns",
    "load_half_years",
    "load_series",
    "read_table",
]

_NUMBER = re.compile(r"[+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[eE][+-]?\d+)?")
_DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})(?:[T ]00:00(?::00(?:\.0+)?)?)?")
_UNIT_SUFFIX = re.compile(r"\s*\[[^\]]*\]\s*$")
_MISSING_TOKENS = frozenset({"", "nan", "na", "n/a", "null", "none"})
_UNIT = re.compile(r"\[([^\]]*)\]\s*$")
_DEGREES = re.compile(r"°|º|deg|st\.|stop", re.IGNORECASE)
"""How the texts of a header that mean degrees begin (``deg``, ``°``, ``stopnie``)."""
_OTHER_ANGLE = re.compile(r"(?:\(|_)(m?rad|radians|gon|grad)\)?\s*$", re.IGNORECASE)
_TIME_COLUMNS: Final = ("date", "time", "year")
_THOUSANDS: Final = tuple(
    re.compile(rf"[+-]?[1-9]\d{{0,2}}[{mark}]\d{{3}}") for mark in ",."
)
"""A number whose mark may part its thousands (``1,234``, ``1.234``)."""
_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
_MAX_LISTED = 20
_SHOWN_CHARS = 60


@dataclass(frozen=True)
class _Source:
    """Where a value came from; decides the error class of a failure.

    A file gives :class:`InputDataError` (``details.path``); an inline option gives
    :class:`InvalidParameterError` (``details.option``).
    """

    path: Path | None = None
    option: str | None = None

    def fail(
        self, message: str, *, reason: str, hint: str | None = None, **details: object
    ) -> NoReturn:
        if self.path is not None:
            raise InputDataError(
                f"{self.path}: {message}",
                details={"path": str(self.path), "reason": reason, **details},
                hint=hint,
            )
        raise InvalidParameterError(
            f"Option {self.option!r}: {message}",
            details={"option": self.option, "reason": reason, **details},
            hint=hint,
        )


def _shown(value: object) -> str:
    text = str(value)
    return text if len(text) <= _SHOWN_CHARS else text[: _SHOWN_CHARS - 1] + "…"


def _listed(names: Sequence[str]) -> str:
    shown = ", ".join(names[:_MAX_LISTED])
    return shown + (", ..." if len(names) > _MAX_LISTED else "")


# --- reading files --------------------------------------------------------------------


def _file_path(path: str | os.PathLike[str], option: str | None = None) -> Path:
    text = os.fspath(path)
    if not text.strip():
        raise InvalidParameterError(
            "The input file path must not be empty",
            details={"option": option or "input_file", "reason": "empty"},
        )
    return Path(text).expanduser()


def _read_text(path: Path) -> str:
    """Text of a file; UTF-8, a leading BOM is dropped."""
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            return stream.read()
    except FileNotFoundError as exc:
        raise NotFoundError(
            f"Input file not found: {path}",
            details={"path": str(path), "reason": "path_missing"},
            hint="Check the path; a relative path is resolved against the working "
            "directory.",
        ) from exc
    except UnicodeDecodeError as exc:
        raise InputDataError(
            f"{path}: not valid UTF-8 text (byte {exc.start})",
            details={"path": str(path), "reason": "encoding", "position": exc.start},
            hint="Save the file as UTF-8 (with or without BOM).",
        ) from exc
    except OSError as exc:
        # Windows refuses to open a directory with PermissionError
        not_a_file = isinstance(exc, IsADirectoryError | NotADirectoryError)
        if not_a_file or os.path.isdir(path):
            raise InputDataError(
                f"{path} is not a file",
                details={"path": str(path), "reason": "not_a_file"},
            ) from exc
        raise InputDataError(
            f"{path} cannot be read: {exc.strerror or exc}",
            details={"path": str(path), "reason": "unreadable"},
        ) from exc


def _reject_constant(name: str) -> NoReturn:
    raise ValueError(f"{name} is not valid JSON; use null for a missing value")


def _parse_json(path: Path, text: str) -> Any:
    try:
        return json.loads(text, parse_constant=_reject_constant)
    except json.JSONDecodeError as exc:
        raise InputDataError(
            f"{path}: invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}",
            details={
                "path": str(path),
                "reason": "invalid_json",
                "line": exc.lineno,
                "column": exc.colno,
            },
        ) from exc
    except ValueError as exc:
        raise InputDataError(
            f"{path}: {exc}", details={"path": str(path), "reason": "invalid_json"}
        ) from exc


def _is_json(path: Path, text: str) -> bool:
    suffix = path.suffix.lower()
    if suffix == ".json":
        return True
    if suffix == ".csv":
        return False
    return text.lstrip()[:1] in ("[", "{")


def _detect_delimiter(header: str) -> str:
    """``,`` or ``;``: the one that splits the header line into more fields."""
    best, best_count = ",", 1
    for candidate in (",", ";"):
        rows = list(csv.reader([header], delimiter=candidate, skipinitialspace=True))
        count = len(rows[0]) if rows else 0
        if count > best_count:
            best, best_count = candidate, count
    return best


@dataclass(frozen=True)
class Table:
    """Columns of a CSV or JSON file.

    Attributes
    ----------
    source : pathlib.Path
        The file the table was read from.
    columns : tuple of str
        Column names in file order (names with surrounding whitespace stripped), the
        attribution columns left out.
    data : dict
        Cells by column name: strings for CSV, JSON values for JSON files. All lists
        have the same length.
    attribution : Attribution
        The providers' lines of the file's attribution columns or fields.
    series : SeriesColumns or None
        The columns of a ``hydrolog-series/1`` document, which a series takes when
        its column options are left out; ``None`` for any other file.
    """

    source: Path
    columns: tuple[str, ...]
    data: dict[str, list[Any]]
    attribution: Attribution = Attribution()
    series: SeriesColumns | None = None

    @property
    def n_rows(self) -> int:
        """int: number of data rows."""
        return len(next(iter(self.data.values()), []))

    def resolve_column(self, name: str, *, option: str | None = None) -> str:
        """Find a column by name.

        The name matches a column exactly or, when exactly one column matches, as the
        column name without its ``[unit]`` suffix (``"Q"`` finds ``"Q [m3/s]"``).

        Parameters
        ----------
        name : str
            Requested column name.
        option : str, optional
            Name of the option that gave ``name`` (reported in ``details``).

        Returns
        -------
        str
            The name of the column as it appears in the file.

        Raises
        ------
        InputDataError
            If no column or several columns match; ``details.available`` lists the
            columns.
        """
        if name in self.data:
            return name
        wanted = name.strip()
        matches = [
            column
            for column in self.columns
            if column == wanted or _UNIT_SUFFIX.sub("", column) == wanted
        ]
        if len(matches) == 1:
            return matches[0]
        extra: dict[str, object] = {"column": name, "available": list(self.columns)}
        if option is not None:
            extra["option"] = option
        if matches:
            raise InputDataError(
                f"{self.source}: column {name!r} is ambiguous: {_listed(matches)}",
                details={
                    "path": str(self.source),
                    "reason": "ambiguous_column",
                    **extra,
                },
                hint="Use the full column name.",
            )
        raise InputDataError(
            f"{self.source}: no column {name!r}",
            details={"path": str(self.source), "reason": "missing_column", **extra},
            hint=f"Available columns: {_listed(self.columns)}.",
        )

    def numbers(self, name: str, *, option: str | None = None) -> NDArray[np.float64]:
        """Read a column as numbers.

        Parameters
        ----------
        name : str
            Column name (see :meth:`resolve_column`).
        option : str, optional
            Name of the option that gave ``name``.

        Returns
        -------
        numpy.ndarray
            ``float64`` values; ``NaN`` where the cell is empty or a missing-value
            token.

        Raises
        ------
        InputDataError
            If the column is missing or a cell is not a finite number
            (``details.row``, ``details.value``), or its marks part thousands
            (``thousands_separator``).
        """
        column = self.resolve_column(name, option=option)
        self._refuse_thousands(column)
        values = np.empty(self.n_rows, dtype=np.float64)
        for row, cell in enumerate(self.data[column]):
            try:
                values[row] = _to_float(cell)
            except ValueError:
                raise InputDataError(
                    f"{self.source}: row {row + 1}, column {column!r}: "
                    f"{_shown(cell)!r} is not a number",
                    details={
                        "path": str(self.source),
                        "reason": "bad_number",
                        "column": column,
                        "row": row + 1,
                        "value": _shown(cell),
                    },
                ) from None
        return values

    def _refuse_thousands(self, column: str) -> None:
        """Refuse a column with one mark for its decimals and the other in thousands."""
        cells = [cell for cell in self.data[column] if isinstance(cell, str)]
        if not (any("," in cell for cell in cells) and any("." in c for c in cells)):
            return
        for row, cell in enumerate(self.data[column]):
            text = cell.strip() if isinstance(cell, str) else ""
            if any(mark.fullmatch(text) for mark in _THOUSANDS):
                raise InputDataError(
                    f"{self.source}: column {column!r} has both points and commas in "
                    f"its numbers, so {text!r} of row {row + 1} may be thousands",
                    details={
                        "path": str(self.source),
                        "reason": "thousands_separator",
                        "column": column,
                        "row": row + 1,
                        "value": text,
                    },
                    hint="Write the numbers without a separator of thousands.",
                )

    def dates(self, name: str, *, option: str | None = None) -> NDArray[np.datetime64]:
        """Read a column as ISO dates.

        Parameters
        ----------
        name : str
            Column name (see :meth:`resolve_column`).
        option : str, optional
            Name of the option that gave ``name``.

        Returns
        -------
        numpy.ndarray
            ``datetime64[D]`` values.

        Raises
        ------
        InputDataError
            If the column is missing or a cell is not an ISO date ``YYYY-MM-DD``
            (``details.row``, ``details.value``).
        """
        column = self.resolve_column(name, option=option)
        return _to_dates(self.data[column], _Source(path=self.source), column)

    def records(self) -> list[dict[str, Any]]:
        """Return the rows as dictionaries keyed by column name."""
        return [
            {column: self.data[column][row] for column in self.columns}
            for row in range(self.n_rows)
        ]


class GapCode(NamedTuple):
    """A number a provider writes in its files where it has no value.

    Attributes
    ----------
    value : float
        The number, as the provider's files print it.
    variables : tuple of str
        The columns it stands for, as IMGW-PIB's variables are named: ``"Q"`` (a
        discharge), ``"H"`` (a stage), ``"T"`` (a water temperature).
    unit : str or None
        The unit of the provider's file: in a column that declares another one the
        number may be a measurement. ``None``: a code in every unit.
    provider : str
        Whose code it is.
    source : str
        The provider's document that says so.
    """

    value: float
    variables: tuple[str, ...]
    unit: str | None
    provider: str
    source: str


_IMGW_FORMATS: Final = (
    "https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/dane_hydrologiczne/"
)
_IMGW_GAP: Final = GapCode(
    99999.999,
    ("Q", "H", "T"),
    None,
    "IMGW-PIB",
    f"{_IMGW_FORMATS}polroczne_i_roczne/POLR_publiczne_format.txt",
)
_GRDC_GAP: Final = GapCode(
    -999.0, ("Q",), None, "GRDC", "https://grdc.bafg.de/help/faq"
)
GAP_CODES: Final[tuple[GapCode, ...]] = (
    # "Przepływ 99999.999 albo NULL oznacza, że przepływ w tym dniu nie był
    # opracowywany" (dobowe); "Wartość stanu wody/przepływu/temperatury wody równa
    # 99999.999 albo NULL oznacza przerwy w obserwacjach" (polroczne_i_roczne)
    _IMGW_GAP,
    # "Stan wody 9999 albo NULL oznacza brak danych w bazie"
    GapCode(
        9999.0,
        ("H",),
        "cm",
        "IMGW-PIB",
        f"{_IMGW_FORMATS}dobowe/CODZ_publiczne_format.txt",
    ),
    # "Temperatura 99.9 albo NULL oznacza brak danych w bazie"
    GapCode(
        99.9,
        ("T",),
        "degC",
        "IMGW-PIB",
        f"{_IMGW_FORMATS}dobowe/CODZ_publiczne_format.txt",
    ),
    # "the monthly column shows -999.000 because the statistical requirements for
    # calculation are not fulfilled"
    _GRDC_GAP,
)
"""The codes of a gap that the commands refuse, from the providers' documentation
(ADR-004). A value is a code when it equals the number the provider's files print,
never when it is near it."""


def _codes_of(values: NDArray[np.float64], name: str | None) -> tuple[GapCode, ...]:
    """Return the codes that no value of a column can be.

    ``name`` is the column's name with its unit suffix (``"H [cm]"``). A column named
    Q, H or T holds that variable. Of any other, whose variable Statystyk does not
    know, 99999.999 is a code, and -999 when no other value is below 0: a sea level
    or a temperature with negative values may be -999 in some unit.
    """
    base = None if name is None else _UNIT_SUFFIX.sub("", name).strip()
    if base in ("Q", "H", "T"):
        found = _UNIT.search(name or "")
        unit = found[1].strip() if found else None
        return tuple(
            code
            for code in GAP_CODES
            if base in code.variables
            and (None in (unit, code.unit) or unit == code.unit)
        )
    others = values[(values < 0.0) & (values != _GRDC_GAP.value)]
    return (_IMGW_GAP,) if others.size else (_IMGW_GAP, _GRDC_GAP)


def refuse_gap_codes(
    values: NDArray[np.float64],
    *,
    option: str,
    name: str | None = None,
    column: str | None = None,
    path: Path | None = None,
    dates: NDArray[Any] | None = None,
) -> None:
    """Refuse values that are a provider's code of a gap (:data:`GAP_CODES`).

    A gap of a series is an empty cell, ``null`` or an absent date, which every
    command knows how to treat; a code is a number, which would be computed with.

    Parameters
    ----------
    values : numpy.ndarray
        The values as their input gives them; ``NaN`` where missing.
    option : str
        The option that gave the values, for the error.
    name : str, optional
        The variable with its unit suffix (``"H [cm]"``), as a column is named.
    column : str, optional
        The column of the file, by default ``name``.
    path : pathlib.Path, optional
        The file the values come from.
    dates : numpy.ndarray, optional
        The date of each value.

    Raises
    ------
    InvalidParameterError
        ``details.reason`` ``gap_code`` with ``value``, ``count``, ``first_row`` (from
        1), ``first_date`` when dates are given, and the ``provider`` and ``source``
        of the code.
    """
    for code in _codes_of(values, name):
        rows = np.flatnonzero(values == code.value)
        if not rows.size:
            continue
        first = int(rows[0])
        placed: dict[str, object] = {}
        if path is not None:
            placed["path"] = str(path)
        if path is not None or column is not None:
            placed["column"] = column or name
        where = f"row {first + 1}"
        if dates is not None:
            where = placed["first_date"] = str(dates[first])
        origin = (
            f"Option {option!r}"
            if path is None
            else f"{path}, column {column or name!r}"
        )
        raise InvalidParameterError(
            f"{origin}: {rows.size} value(s) equal {code.value:.10g}, "
            f"{code.provider}'s code of a gap, the first at {where}",
            details={
                "option": option,
                "reason": "gap_code",
                "value": code.value,
                "count": int(rows.size),
                "first_row": first + 1,
                **placed,
                "provider": code.provider,
                "source": code.source,
            },
            hint="Leave the cell empty (null inline) where there is no value.",
        )


def _table_from_csv(path: Path, text: str) -> Table:
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        raise InputDataError(
            f"{path}: the file is empty",
            details={"path": str(path), "reason": "empty"},
        )
    delimiter = _detect_delimiter(lines[0])
    try:
        rows = [
            row
            for row in csv.reader(
                io.StringIO(text, newline=""),
                delimiter=delimiter,
                skipinitialspace=True,
            )
            if any(cell.strip() for cell in row)
        ]
    except csv.Error as exc:
        raise InputDataError(
            f"{path}: invalid CSV: {exc}",
            details={"path": str(path), "reason": "invalid_csv"},
        ) from exc
    header = [cell.strip() for cell in rows[0]]
    named = [name for name in header if name]
    duplicates = sorted({name for name in named if named.count(name) > 1})
    if duplicates:
        raise InputDataError(
            f"{path}: duplicate column names: {', '.join(duplicates)}",
            details={
                "path": str(path),
                "reason": "duplicate_column",
                "columns": duplicates,
            },
            hint="Make the column names unique.",
        )
    keep = [index for index, name in enumerate(header) if name]
    data: dict[str, list[Any]] = {header[index]: [] for index in keep}
    for number, row in enumerate(rows[1:], start=1):
        if len(row) < len(header) or any(cell.strip() for cell in row[len(header) :]):
            raise InputDataError(
                f"{path}: row {number} has {len(row)} cells, the header has "
                f"{len(header)}",
                details={
                    "path": str(path),
                    "reason": "ragged_row",
                    "row": number,
                    "cells": len(row),
                    "expected": len(header),
                },
            )
        for index in keep:
            data[header[index]].append(row[index].strip())
    cited: dict[str, list[Any]] = {
        name: data.pop(name) for name in CSV_COLUMNS if name in data
    }
    return Table(
        source=path,
        columns=tuple(header[index] for index in keep if header[index] not in cited),
        data=data,
        attribution=lines_of_columns(cited),
    )


SERIES_SCHEMA = "hydrolog-series/1"
"""The ``schema`` of a station's series (ADR-0020), read as a table (ADR-0068)."""
HANDOFF_SCHEMA = "nogat-handoff/1"
"""The ``schema`` of Nogat's hand-off, read when its payload is a series (ADR-0068)."""
_SERIES_OPTIONAL: Final = frozenset(
    {"provider", "station_code", "interval", "dataset", "provider_year"}
)
"""What a series may say beside its required fields (DAT-2.1, DAT-3.3): read by their
present or old names, kept out of the statistics, which take the dates as they are and
the years of ``years``; ``provider_year`` stays beside them as a column (DAT-3.4)."""
EXPORT_SCHEMA: Final = "obserwator-series-export/1"
"""The ``schema`` of Obserwator's ``series export --format json``, read as its CSV."""
_SERIES_FIELDS: Final[Mapping[str, tuple[str, ...]]] = {
    "day": ("schema", "name", "variable", "unit", "step", "dates", "values"),
    "year": (
        "schema",
        "name",
        "variable",
        "unit",
        "step",
        "statistic",
        "year_type",
        "years",
        "values",
    ),
}
_SERIES_CHOICES: Final[Mapping[str, tuple[str, ...]]] = {
    "statistic": ("max", "min"),
    "year_type": ("hydrological", "calendar"),
}
_VARIABLE = re.compile(r"[A-Za-z][A-Za-z0-9_]*")


@dataclass(frozen=True)
class SeriesColumns:
    """The columns of a table read from a ``hydrolog-series/1`` document.

    Attributes
    ----------
    value : str
        The column of the values, named by the document's ``variable``.
    date : str or None
        ``"date"`` for daily values (``step`` ``day``), else ``None``.
    year : str or None
        ``"year"`` for annual values (``step`` ``year``), else ``None``.
    unit : str
        The unit of the values, the document's ``unit``.
    statistic : str or None
        ``"max"`` or ``"min"`` of annual values, else ``None``.
    """

    value: str
    date: str | None
    year: str | None
    unit: str
    statistic: str | None = None


def _series_payload(document: Mapping[str, Any], source: _Source) -> object:
    """Return the series a document is or carries; ``None`` for another document.

    A ``nogat-handoff/1`` must carry a ``hydrolog-series/1``: another payload is
    refused, since no series option reads it.
    """
    kind = document.get("schema")
    if kind == SERIES_SCHEMA:
        return document
    if kind != HANDOFF_SCHEMA:
        return None
    payload = document.get("payload")
    carried = payload.get("schema") if isinstance(payload, Mapping) else None
    if carried != SERIES_SCHEMA:
        source.fail(
            f"the hand-off carries {_shown(carried) if carried else 'no schema'}, "
            f"not a series ({SERIES_SCHEMA})",
            reason="handoff_payload",
            value=_shown(carried),
            hint=(
                "A series option reads a hand-off of a station's series (Archiwista); "
                "a network is read by 'route network'."
            ),
        )
    return payload


def _origin(document: Mapping[str, Any], payload: object) -> dict[str, str]:
    """Return what a series and its hand-off say of its origin (DAT-7.1).

    The series itself comes first, then the hand-off's ``provenance``.
    """
    provenance = document.get("provenance")
    said = provenance.get("series") if isinstance(provenance, Mapping) else None
    known: dict[str, str] = {}
    for source in (payload, said):
        if not isinstance(source, Mapping):
            continue
        for name in ("provider", "station_code", "dataset"):
            value = read_field(source, name)
            if isinstance(value, str):
                known.setdefault(name, value)
        version = source.get("series_version")
        if isinstance(version, str):
            known.setdefault("version", version)
    return known


def _series_field(payload: Mapping[str, Any], name: str, source: _Source) -> str:
    """Return a text field of a series document, refusing anything else."""
    value = payload[name]
    if not isinstance(value, str) or (name == "name" and not value):
        source.fail(
            f"the series' {name!r} must be a{' non-empty' if name == 'name' else ''} "
            "text",
            reason="wrong_type",
            field=name,
        )
    if name == "variable" and not _VARIABLE.fullmatch(value):
        source.fail(
            f"the series' 'variable' {_shown(value)!r} is not a name (a letter, then "
            "letters, digits or _)",
            reason="invalid_value",
            field=name,
            value=_shown(value),
        )
    return value


def _series_list(
    payload: Mapping[str, Any], name: str, item: tuple[type, ...], source: _Source
) -> list[Any]:
    """Return a non-empty list field of a series document whose items are ``item``."""
    cells = payload[name]
    if not isinstance(cells, list) or not cells:
        source.fail(
            f"the series' {name!r} must be a non-empty list",
            reason="wrong_type",
            field=name,
        )
    for index, cell in enumerate(cells):
        if isinstance(cell, bool) or not isinstance(cell, item):
            source.fail(
                f"the series' {name!r}: item {index} is {_shown(cell)!r}",
                reason="wrong_type",
                field=name,
                index=index,
                value=_shown(cell),
            )
    return cells


def _table_from_series(
    path: Path, payload: object, attribution: Attribution, *, handed_off: bool
) -> Table:
    """Read a ``hydrolog-series/1`` as the column ``date`` or ``year`` and its variable.

    The document is checked as its schema (``hydrolog-series-1.schema.json``) checks
    it, with the lengths of its lists, since the run needs it whole. A field the reader
    does not know is passed over (DAT-6.1), with the notice ``unknown_field`` when the
    series is a file of its own, which a person may have written, not a hand-off.
    """
    source = _Source(path=path)
    if not isinstance(payload, Mapping):
        source.fail("the series must be a JSON object", reason="shape")
    step = payload.get("step")
    if not isinstance(step, str) or step not in _SERIES_FIELDS:
        source.fail(
            f"the series' 'step' is {_shown(step)!r}, expected 'day' or 'year'",
            reason="invalid_value",
            field="step",
            value=_shown(step),
        )
    allowed = _SERIES_FIELDS[step]
    unknown = unknown_fields(payload, {*allowed, *_SERIES_OPTIONAL})
    if unknown and not handed_off:
        notify(UnknownField(fields=unknown))
    missing = [name for name in allowed if name not in payload]
    if missing:
        source.fail(
            f"the series of step {step!r} lacks the fields: {_listed(missing)}",
            reason="missing_field",
            fields=missing,
        )
    _series_field(payload, "name", source)
    unit = _series_field(payload, "unit", source)
    variable = _series_field(payload, "variable", source)
    for name, choices in _SERIES_CHOICES.items():
        if name in allowed and payload[name] not in choices:
            source.fail(
                f"the series' {name!r} is {_shown(payload[name])!r}, expected one of "
                f"{', '.join(choices)}",
                reason="invalid_value",
                field=name,
                value=_shown(payload[name]),
            )
    key, kind = ("date", str) if step == "day" else ("year", int)
    keys = _series_list(payload, f"{key}s", (kind,), source)
    values = _series_list(payload, "values", (int, float, type(None)), source)
    if len(keys) != len(values):
        message = f"the series has {len(keys)} {key}s and {len(values)} values"
        if step == "day":
            source.fail(
                message, reason="length_mismatch", dates=len(keys), values=len(values)
            )
        source.fail(
            message, reason="length_mismatch", years=len(keys), values=len(values)
        )
    beside: dict[str, list[Any]] = {}
    if "provider_year" in payload:
        beside["provider_year"] = _series_list(
            payload, "provider_year", (int, type(None)), source
        )
        if len(beside["provider_year"]) != len(keys):
            source.fail(
                f"the series has {len(keys)} {key}s and "
                f"{len(beside['provider_year'])} provider years",
                reason="length_mismatch",
                field="provider_year",
            )
    if variable in (key, *beside):
        source.fail(
            f"the series' variable {variable!r} is the name of another of its columns",
            reason="duplicate_column",
            columns=[variable],
        )
    return Table(
        source=path,
        columns=(key, variable, *beside),
        data={key: list(keys), variable: list(values), **beside},
        attribution=attribution,
        series=SeriesColumns(
            value=variable,
            date=key if step == "day" else None,
            year=key if step == "year" else None,
            unit=unit,
            statistic=payload["statistic"] if step == "year" else None,
        ),
    )


def _export_columns(document: Mapping[str, Any], source: _Source) -> dict[str, Any]:
    """Return the columns of an ``obserwator-series-export/1``, named as in its CSV.

    A variable's column gets its unit in brackets (``Q`` with ``m3/s`` is ``Q [m3/s]``),
    so the unit of the document is read like the one of a CSV header.
    """
    columns, variables = document.get("columns"), document.get("variables")
    if not isinstance(columns, Mapping) or not isinstance(variables, Mapping):
        source.fail(
            f"the {EXPORT_SCHEMA} has no 'columns' or no 'variables'", reason="shape"
        )
    named: dict[str, Any] = {}
    for name, values in columns.items():
        about = variables.get(name)
        unit = about.get("unit") if isinstance(about, Mapping) else None
        named[f"{name} [{unit}]" if unit else str(name)] = values
    return named


def _table_from_json(path: Path, document: Any) -> Table:
    source = _Source(path=path)
    shapes = (
        "a list of records, an object of equal-length columns, a list of numbers or "
        f"a {SERIES_SCHEMA} (alone or in a {HANDOFF_SCHEMA}) or a {EXPORT_SCHEMA}"
    )
    if isinstance(document, list):
        if not document:
            source.fail("the JSON list is empty", reason="empty")
        if all(isinstance(item, Mapping) for item in document):
            columns = tuple(dict.fromkeys(key for item in document for key in item))
            data = {c: [item.get(c) for item in document] for c in columns}
            return Table(source=path, columns=columns, data=data)
        if all(
            item is None or isinstance(item, int | float | str) for item in document
        ) and not any(isinstance(item, bool) for item in document):
            return Table(
                source=path, columns=("values",), data={"values": list(document)}
            )
        source.fail(f"unsupported list content; expected {shapes}", reason="shape")
    if isinstance(document, Mapping):
        attribution = lines_of_document(document)
        payload = _series_payload(document, source)
        if payload is not None:
            describe_input(path, **_origin(document, payload))
            return _table_from_series(
                path, payload, attribution, handed_off=payload is not document
            )
        if document.get("schema") == EXPORT_SCHEMA:
            document = _export_columns(document, source)
        document = {
            key: value
            for key, value in document.items()
            if key not in ("attribution", "terms_notice")
        }
    else:
        attribution = Attribution()
    if (
        isinstance(document, Mapping)
        and document
        and all(isinstance(value, list) for value in document.values())
    ):
        lengths = {len(value) for value in document.values()}
        if len(lengths) != 1:
            source.fail("the columns have different lengths", reason="ragged_columns")
        columns = tuple(str(key) for key in document)
        data = {str(key): list(value) for key, value in document.items()}
        return Table(source=path, columns=columns, data=data, attribution=attribution)
    source.fail(f"unsupported JSON structure; expected {shapes}", reason="shape")


def read_table(path: str | os.PathLike[str]) -> Table:
    """Read a CSV or JSON file into a :class:`Table`.

    Parameters
    ----------
    path : str or os.PathLike
        File to read. ``.json`` is JSON, ``.csv`` is CSV; other suffixes are
        recognized by their first character (``[`` or ``{`` -> JSON).

    Returns
    -------
    Table
        The columns of the file (see the module docstring for the accepted shapes);
        its attribution lines are cited for the run.

    Raises
    ------
    NotFoundError
        If the file does not exist.
    InputDataError
        If the file cannot be read or parsed, is empty, has duplicate column names or
        ragged rows, is a ``hydrolog-series/1`` that breaks its schema or a
        ``nogat-handoff/1`` that carries no series.
    """
    resolved = _file_path(path)
    text = _read_text(resolved)
    if _is_json(resolved, text):
        table = _table_from_json(resolved, _parse_json(resolved, text))
    else:
        table = _table_from_csv(resolved, text)
    cite(table.attribution)
    return table


# --- cell conversion ------------------------------------------------------------------


def _to_float(cell: object) -> float:
    """Parse the number of a cell (``NaN`` if missing); ``ValueError`` if malformed."""
    if cell is None:
        return math.nan
    if isinstance(cell, bool):
        raise ValueError("boolean is not a number")
    if isinstance(cell, numbers.Real):
        try:
            value = float(cell)
        except OverflowError as exc:
            raise ValueError("number out of range") from exc
        if math.isinf(value):
            raise ValueError("infinite number")
        return value
    if isinstance(cell, str):
        text = cell.strip()
        if text.lower() in _MISSING_TOKENS:
            return math.nan
        if not _NUMBER.fullmatch(text):
            raise ValueError("not a number")
        value = float(text.replace(",", "."))
        if math.isinf(value):
            raise ValueError("number out of range")
        return value
    raise ValueError("not a number")


def _to_dates(
    cells: Sequence[object], source: _Source, column: str | None
) -> NDArray[np.datetime64]:
    """``datetime64[D]`` array of ISO date cells (strings or ``datetime.date``)."""
    iso: list[str] = []
    for row, cell in enumerate(cells):
        text: str | None = None
        if isinstance(cell, dt.datetime):
            if cell.time() == dt.time(0):
                text = cell.date().isoformat()
        elif isinstance(cell, dt.date):
            text = cell.isoformat()
        elif isinstance(cell, np.datetime64):
            text = str(cell.astype("datetime64[D]"))
        elif isinstance(cell, str):
            match = _DATE.fullmatch(cell.strip())
            if match:
                try:
                    dt.date(*(int(part) for part in match.groups()))
                except ValueError:
                    match = None
            text = cell.strip()[:10] if match else None
        if text is None:
            where = f"row {row + 1}" + (f", column {column!r}" if column else "")
            source.fail(
                f"{where}: {_shown(cell)!r} is not an ISO date YYYY-MM-DD",
                reason="bad_date",
                hint="Dates must look like 2024-02-29.",
                row=row + 1,
                value=_shown(cell),
                **({"column": column} if column else {}),
            )
        iso.append(text)
    return np.array(iso, dtype="datetime64[D]")


def _check_increasing(
    labels: NDArray[Any], source: _Source, what: str = "date"
) -> None:
    """Require the dates (or the years, ``what="year"``) to increase strictly."""
    if len(labels) < 2:
        return
    bad = np.flatnonzero(labels[1:] <= labels[:-1])
    if bad.size:
        row = int(bad[0]) + 2
        source.fail(
            f"row {row}: {what} {labels[row - 1]} does not come after "
            f"{labels[row - 2]}",
            reason=f"{what}s_not_increasing",
            hint=(
                f"{what.capitalize()}s of a series must be strictly increasing "
                "(sorted, unique)."
            ),
            row=row,
            value=str(labels[row - 1]),
        )


def _to_year(cell: object) -> int | None:
    """Return the whole number of a cell, or ``None`` if it is missing or not one."""
    try:
        value = _to_float(cell)
    except ValueError:
        return None
    if not math.isfinite(value) or not value.is_integer():
        return None
    return int(value)


def _table_years(table: Table, name: str) -> NDArray[np.int64]:
    """Read the year column of a table: whole numbers, strictly increasing."""
    column = table.resolve_column(name, option="year_column")
    source = _Source(path=table.source)
    years = np.empty(table.n_rows, dtype=np.int64)
    for row, cell in enumerate(table.data[column]):
        year = _to_year(cell)
        if year is None:
            source.fail(
                f"row {row + 1}, column {column!r}: {_shown(cell)!r} is not a year "
                "(a whole number)",
                reason="bad_year",
                column=column,
                row=row + 1,
                value=_shown(cell),
            )
        years[row] = year
    _check_increasing(years, source, "year")
    return years


def _inline_years(
    years: Sequence[object] | NDArray[Any], count: int
) -> NDArray[np.int64]:
    """Return the inline years of ``count`` values (whole, strictly increasing)."""
    source = _Source(option="value_years")
    if isinstance(years, str) or not isinstance(years, Sequence | np.ndarray):
        source.fail("must be a list of whole numbers", reason="wrong_type")
    cells = years.tolist() if isinstance(years, np.ndarray) else list(years)
    if len(cells) != count:
        source.fail(
            f"{len(cells)} years for {count} values",
            reason="length_mismatch",
            years=len(cells),
            values=count,
        )
    out = np.empty(len(cells), dtype=np.int64)
    for index, cell in enumerate(cells):
        year = _to_year(cell)
        if year is None:
            source.fail(
                f"item {index} is not a year (a whole number): {_shown(cell)!r}",
                reason="wrong_type",
                index=index,
                value=_shown(cell),
            )
        out[index] = year
    _check_increasing(out, source, "year")
    return out


# --- series ---------------------------------------------------------------------------


class UnnamedTime(NamedTuple):
    """The time of a file's rows in a column that no option names.

    Attributes
    ----------
    column : str
        The name of the column: ``date``, ``time`` or ``year``.
    labels : numpy.ndarray
        The date (``datetime64[D]``) or the year (integer) of each row.
    """

    column: str
    labels: NDArray[Any]


def _unnamed_time(table: Table) -> UnnamedTime | None:
    """Return the time of a table's rows, ``None`` without a column that gives it."""
    for name in _TIME_COLUMNS:
        cells = table.data.get(name)
        if cells is None:
            continue
        if name == "year":
            years = [_to_year(cell) for cell in cells]
            if None not in years:
                return UnnamedTime(name, np.array(years, dtype=np.int64))
            continue
        days = [str(cell).strip()[:10] for cell in cells]
        if all(map(_DAY.fullmatch, days)):
            try:
                return UnnamedTime(name, np.array(days, dtype="datetime64[D]"))
            except ValueError:  # no such day
                continue
    return None


@dataclass(frozen=True, eq=False)
class Series:
    """A series of values with optional dates or years.

    Attributes
    ----------
    values : numpy.ndarray
        ``float64`` values; ``NaN`` marks a missing value.
    dates : numpy.ndarray or None
        ``datetime64[D]`` dates (strictly increasing), same length as ``values``.
    source : str
        ``"inline"`` or the path of the file the series was read from.
    years : numpy.ndarray or None
        ``int64`` years of annual values without dates (strictly increasing), same
        length as ``values``; ``None`` when not given.
    statistic : str or None
        ``"max"`` or ``"min"`` of the annual values of a ``hydrolog-series/1``.
    unnamed_time : UnnamedTime or None
        The time of the file's rows, as many as the file has, when ``dates`` and
        ``years`` are ``None`` and a column gives it all the same.
    """

    values: NDArray[np.float64]
    dates: NDArray[np.datetime64] | None
    source: str
    years: NDArray[np.int64] | None = None
    statistic: str | None = None
    unnamed_time: UnnamedTime | None = None

    def __len__(self) -> int:
        """Return the number of values."""
        return len(self.values)

    @property
    def n_missing(self) -> int:
        """int: number of missing (``NaN``) values."""
        return int(np.isnan(self.values).sum())

    def without_missing(self) -> Series:
        """Return the series without its missing values (dates and years aligned)."""
        keep = ~np.isnan(self.values)
        dates = None if self.dates is None else self.dates[keep]
        years = None if self.years is None else self.years[keep]
        return replace(self, values=self.values[keep], dates=dates, years=years)


def _inline_numbers(
    values: Sequence[object] | NDArray[Any], option: str = "values"
) -> NDArray[np.float64]:
    source = _Source(option=option)
    if isinstance(values, str) or not isinstance(values, Sequence | np.ndarray):
        source.fail("must be a list of numbers", reason="wrong_type")
    if isinstance(values, np.ndarray):
        if values.ndim != 1:
            source.fail("must be a one-dimensional array", reason="wrong_type")
        values = values.tolist()
    out = np.empty(len(values), dtype=np.float64)
    for index, item in enumerate(values):
        try:
            out[index] = _to_float(item)
        except ValueError:
            source.fail(
                f"item {index} is not a number: {_shown(item)!r}",
                reason="wrong_type",
                index=index,
                value=_shown(item),
            )
    return out


def _series_from_table(
    table: Table,
    value_column: str | None,
    date_column: str | None,
    year_column: str | None,
    require_dates: bool,
) -> Series:
    source = _Source(path=table.source)
    document = table.series
    if document is not None:
        if require_dates and document.date is None:
            source.fail(
                f"the file holds annual values ({SERIES_SCHEMA}, step 'year'); this "
                "command needs daily values with their dates",
                reason="annual_series",
                hint="Hand off the station's daily values (step 'day') instead.",
            )
        if value_column is None:
            value_column = document.value
        if date_column is None and year_column is None:
            date_column, year_column = document.date, document.year
    if value_column is None:
        if len(table.columns) != 1:
            raise InvalidParameterError(
                "Option 'value_column' is required: the file has several columns",
                details={
                    "option": "value_column",
                    "reason": "missing_option",
                    "available": list(table.columns),
                },
                hint=f"Available columns: {_listed(table.columns)}.",
            )
        value_column = table.columns[0]
    values = table.numbers(value_column, option="value_column")
    dates: NDArray[np.datetime64] | None = None
    if date_column is not None:
        if year_column is not None:
            raise InvalidParameterError(
                "Option 'year_column' applies to values without dates: a daily series "
                "takes its years from 'date_column'",
                details={"option": "year_column", "reason": "conflict"},
            )
        dates = table.dates(date_column, option="date_column")
        _check_increasing(dates, source)
    elif require_dates:
        raise InvalidParameterError(
            "Option 'date_column' is required: this command needs dates",
            details={"option": "date_column", "reason": "missing_option"},
            hint=f"Available columns: {_listed(table.columns)}.",
        )
    years = None if year_column is None else _table_years(table, year_column)
    if len(values) == 0:
        source.fail("the file has no data rows", reason="empty")
    name = table.resolve_column(value_column)
    if document is not None:  # its column has no suffix, its unit a field
        name = f"{name} [{document.unit}]"
    unit = _UNIT.search(name)
    describe_input(
        table.source,
        variable=_UNIT_SUFFIX.sub("", name),
        unit=None if unit is None else unit.group(1),
    )
    refuse_gap_codes(
        values, option="value_column", name=name, path=table.source, dates=dates
    )
    return Series(
        values=values,
        dates=dates,
        source=str(table.source),
        years=years,
        statistic=None if document is None else document.statistic,
        unnamed_time=_unnamed_time(table) if dates is None and years is None else None,
    )


def load_series(
    *,
    values: Sequence[object] | NDArray[Any] | None = None,
    dates: Sequence[object] | NDArray[Any] | None = None,
    years: Sequence[object] | NDArray[Any] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    value_column: str | None = None,
    date_column: str | None = None,
    year_column: str | None = None,
    require_dates: bool = False,
) -> Series:
    """Load a series from inline values or from a file.

    Exactly one source is used: inline ``values`` (with optional ``dates`` or
    ``years``), or ``input_file`` (with ``value_column`` and optional ``date_column``
    or ``year_column``).

    Parameters
    ----------
    values : sequence of float, optional
        Inline values (``None`` items are missing values).
    dates : sequence of str, optional
        Inline ISO dates ``YYYY-MM-DD`` (``datetime.date`` objects and ``datetime64``
        arrays are accepted too), one per value.
    years : sequence of int, optional
        Inline years of annual values without dates, one per value: whole numbers,
        strictly increasing (gaps allowed).
    input_file : str or os.PathLike, optional
        CSV or JSON file (see :func:`read_table`), also a ``hydrolog-series/1`` alone
        or in a ``nogat-handoff/1``.
    value_column : str, optional
        Column with the values; may be omitted when the file has one column or is a
        ``hydrolog-series/1`` (its variable).
    date_column : str, optional
        Column with ISO dates; ``date`` of a daily ``hydrolog-series/1`` when neither
        this nor ``year_column`` is given.
    year_column : str, optional
        Column with the years of annual values without dates (whole numbers,
        strictly increasing); ``year`` of an annual ``hydrolog-series/1`` when neither
        this nor ``date_column`` is given.
    require_dates : bool, optional
        Raise when no dates are given (an annual ``hydrolog-series/1`` too).

    Returns
    -------
    Series
        Values, dates and years (``None`` when not given) and the source.

    Raises
    ------
    InvalidParameterError
        If the source is ambiguous or missing, file options are mixed with inline
        values, years are given with dates, the lengths differ, inline years are not
        whole numbers or not strictly increasing, dates are required but absent, or a
        value is a provider's code of a gap (``gap_code``, :func:`refuse_gap_codes`).
    NotFoundError
        If ``input_file`` does not exist.
    InputDataError
        If the file is malformed, has no data, a bad number, date or year, or dates
        or years that are not strictly increasing.
    """
    inline = values is not None or dates is not None or years is not None
    if inline == (input_file is not None):
        raise InvalidParameterError(
            "Give either inline 'values' (with optional 'dates' or 'value_years') or "
            "'input_file'",
            details={
                "option": "input_file" if input_file is not None else "values",
                "reason": "one_of",
                "groups": [["values", "dates"], ["input_file", "value_column"]],
            },
        )
    if input_file is not None:
        return _series_from_table(
            read_table(input_file),
            value_column,
            date_column,
            year_column,
            require_dates,
        )
    for option, given in (
        ("value_column", value_column),
        ("date_column", date_column),
        ("year_column", year_column),
    ):
        if given is not None:
            raise InvalidParameterError(
                f"Option {option!r} applies to 'input_file', not to inline values",
                details={"option": option, "reason": "conflict"},
            )
    if values is None:
        given_name = "dates" if dates is not None else "value_years"
        raise InvalidParameterError(
            f"Inline {given_name!r} need inline 'values'",
            details={"option": "values", "reason": "missing_option"},
        )
    if dates is not None and years is not None:
        raise InvalidParameterError(
            "Option 'value_years' applies to values without dates: a daily series "
            "takes its years from 'dates'",
            details={"option": "value_years", "reason": "conflict"},
        )
    numbers_array = _inline_numbers(values)
    if len(numbers_array) == 0:
        raise InvalidParameterError(
            "Option 'values': must not be an empty list",
            details={"option": "values", "reason": "empty"},
        )
    date_array: NDArray[np.datetime64] | None = None
    if dates is not None:
        source = _Source(option="dates")
        cells = dates.tolist() if isinstance(dates, np.ndarray) else list(dates)
        date_array = _to_dates(cells, source, None)
        if len(date_array) != len(numbers_array):
            source.fail(
                f"{len(date_array)} dates for {len(numbers_array)} values",
                reason="length_mismatch",
                dates=len(date_array),
                values=len(numbers_array),
            )
        _check_increasing(date_array, source)
    elif require_dates:
        raise InvalidParameterError(
            "Option 'dates' is required: this command needs dates",
            details={"option": "dates", "reason": "missing_option"},
        )
    refuse_gap_codes(numbers_array, option="values", dates=date_array)
    year_array = None if years is None else _inline_years(years, len(numbers_array))
    return Series(
        values=numbers_array, dates=date_array, source="inline", years=year_array
    )


def _require_degrees(column: str, option: str, path: Path) -> None:
    """Refuse a column of directions whose name declares a unit that is no degree."""
    found = _UNIT.search(column) or _OTHER_ANGLE.search(column)
    unit = "" if found is None else found[1].strip()
    if not unit or _DEGREES.match(unit):
        return
    raise InvalidParameterError(
        f"{path}: the column {column!r} is in {unit}; the command needs degrees",
        details={
            "option": option,
            "reason": "unit_mismatch",
            "unit": unit,
            "expected": "deg",
            "path": str(path),
            "column": column,
        },
        hint="Give the directions in degrees, and correct the unit in the column's "
        "name.",
    )


@dataclass(frozen=True, eq=False)
class Columns:
    """Numeric columns of one table: inline lists or the columns of a file.

    Attributes
    ----------
    values : dict of str to numpy.ndarray
        The ``float64`` values of each column, keyed by the option of its inline list
        (``NaN`` marks a missing value), all of one length; an optional column left out
        is absent.
    source : str
        ``"inline"`` or the path of the file the columns were read from.
    columns : dict of str to str
        The name in the file of each column read, keyed like ``values``; empty for
        inline lists.
    """

    values: dict[str, NDArray[np.float64]]
    source: str
    columns: dict[str, str]


def load_columns(
    *,
    inline: Mapping[str, Sequence[object] | NDArray[Any] | None],
    input_file: str | os.PathLike[str] | None,
    columns: Mapping[str, tuple[str, str | None]],
    optional: Sequence[str] = (),
    codes_kept: Sequence[str] = (),
    in_degrees: Sequence[str] = (),
) -> Columns:
    """Load several numeric columns from inline lists or from one file.

    Exactly one source is used: the inline lists, or ``input_file`` with a column
    option for each list.

    Parameters
    ----------
    inline : mapping of str to sequence of float or None
        Each inline list by its option (``{"directions_deg": [...], "magnitudes":
        [...]}``); ``None`` where not given. ``None`` items are missing values.
    input_file : str or os.PathLike, optional
        CSV or JSON file (see :func:`read_table`) instead of the inline lists.
    columns : mapping of str to (str, str or None)
        For each key of ``inline``, the name of its column option and its value
        (``{"directions_deg": ("direction_column", "dir")}``).
    optional : sequence of str, optional
        The keys that may be left out; the others are required.
    codes_kept : sequence of str, optional
        The keys whose codes of a gap are not refused here (directions, for which
        :mod:`statystyk.directions` has its own rule).
    in_degrees : sequence of str, optional
        The keys whose column must be in degrees, when its name declares a unit.

    Returns
    -------
    Columns
        The values of the columns given, their source and their names in the file.

    Raises
    ------
    InvalidParameterError
        If both sources or neither are given, a required list or column option is
        missing, a column option is given with inline lists, an inline item is not a
        number, the inline lists are empty or of different lengths, or a column of
        ``in_degrees`` declares another unit (``unit_mismatch``).
    NotFoundError
        If ``input_file`` does not exist.
    InputDataError
        If the file is malformed, lacks a column, has no data rows or a bad number.
    """
    given_inline = any(value is not None for value in inline.values())
    if given_inline == (input_file is not None):
        options = [option for option, _ in columns.values()]
        raise InvalidParameterError(
            f"Give either inline {_listed(list(inline))} or 'input_file'",
            details={
                "option": "input_file"
                if input_file is not None
                else next(iter(inline)),
                "reason": "one_of",
                "groups": [list(inline), ["input_file", *options]],
            },
        )
    out: dict[str, NDArray[np.float64]] = {}
    if input_file is not None:
        table = read_table(input_file)
        names: dict[str, str] = {}
        for key, (option, name) in columns.items():
            if name is None:
                if key in optional:
                    continue
                raise InvalidParameterError(
                    f"Option {option!r} is required with 'input_file'",
                    details={
                        "option": option,
                        "reason": "missing_option",
                        "available": list(table.columns),
                    },
                    hint=f"Available columns: {_listed(table.columns)}.",
                )
            names[key] = table.resolve_column(name, option=option)
            if key in in_degrees:
                _require_degrees(names[key], option, table.source)
            out[key] = table.numbers(name, option=option)
        if table.n_rows == 0:
            _Source(path=table.source).fail("the file has no data rows", reason="empty")
        for key, name in names.items():
            if key not in codes_kept:
                refuse_gap_codes(
                    out[key], option=columns[key][0], name=name, path=table.source
                )
        return Columns(values=out, source=str(table.source), columns=names)
    for option, name in columns.values():
        if name is not None:
            raise InvalidParameterError(
                f"Option {option!r} applies to 'input_file', not to inline values",
                details={"option": option, "reason": "conflict"},
            )
    for key, value in inline.items():
        if value is None:
            if key in optional:
                continue
            raise InvalidParameterError(
                f"Option {key!r} is required with inline values",
                details={"option": key, "reason": "missing_option"},
            )
        out[key] = _inline_numbers(value, key)
    first, *others = out
    for key in others:
        if len(out[key]) != len(out[first]):
            raise InvalidParameterError(
                f"Options {first!r} and {key!r}: {len(out[first])} and "
                f"{len(out[key])} values; give one per row",
                details={
                    "option": key,
                    "reason": "length_mismatch",
                    first: len(out[first]),
                    key: len(out[key]),
                },
            )
    if len(out[first]) == 0:
        raise InvalidParameterError(
            f"Option {first!r}: must not be an empty list",
            details={"option": first, "reason": "empty"},
        )
    for key in out:
        if key not in codes_kept:
            refuse_gap_codes(out[key], option=key)
    return Columns(values=out, source="inline", columns={})


# --- IMGW-PIB's half-year characteristics ---------------------------------------------

_HALF_YEAR_PERIODS = ("winter", "summer", "annual")
_DATE_TIME = re.compile(
    r"(\d{4})-(\d{2})-(\d{2})"
    r"(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)?"
)


def _extreme_date(cell: object, source: _Source, column: str, row: int) -> str | None:
    """Return the ISO date of an extreme's start; its time is dropped."""
    if cell is None:
        return None
    text = str(cell).strip()
    if text.lower() in _MISSING_TOKENS:
        return None
    match = _DATE_TIME.fullmatch(text)
    if match:
        try:
            return dt.date(*(int(part) for part in match.groups())).isoformat()
        except ValueError:
            pass
    source.fail(
        f"row {row + 1}, column {column!r}: {_shown(cell)!r} is not an ISO date",
        reason="bad_date",
        hint="The dates of the extremes look like 2024-02-29 or 2024-02-29T06:00:00.",
        column=column,
        row=row + 1,
        value=_shown(cell),
    )


def _optional_column(table: Table, name: str, option: str) -> str | None:
    """Return the column ``name`` of a table, or ``None`` when it has none."""
    try:
        return table.resolve_column(name, option=option)
    except InputDataError as exc:
        if exc.details.get("reason") == "missing_column":
            return None
        raise


def _inline_table(records: object, option: str) -> Table:
    """Return inline records as the table of a JSON file holding them.

    The table is the one :func:`read_table` makes of a JSON list of records; its
    ``source`` is the option's name, which :func:`_as_option` takes off the failures.
    """
    source = _Source(option=option)
    if (
        isinstance(records, str | bytes | Mapping)
        or not isinstance(records, Sequence)
        or not all(isinstance(record, Mapping) for record in records)
    ):
        source.fail("expected a list of objects", reason="wrong_type")
    if not records:
        source.fail("no records given", reason="empty")
    return _table_from_json(Path(option), list(records))


def _as_option(error: InputDataError, option: str) -> InvalidParameterError:
    """Return the failure of the table of an inline option as that option's error.

    A table names its file in the message and ``details.path``; inline records have
    none, so the option takes their place (``validation_error``, ``details.option``).
    """
    prefix = f"{option}: "
    text = str(error)
    message = text[len(prefix) :] if text.startswith(prefix) else text
    details = {key: value for key, value in error.details.items() if key != "path"}
    details["option"] = option
    return InvalidParameterError(
        f"Option {option!r}: {message}", details=details, hint=error.hint
    )


def load_half_years(
    path: str | os.PathLike[str] | None,
    parameter: str,
    *,
    records: Sequence[Mapping[str, Any]] | None = None,
) -> HalfYearValues:
    """Read IMGW-PIB's half-year characteristics of one variable.

    The file is Obserwator's export of ``pl.imgw.hydro_semiannual`` (CSV or JSON): a
    row per hydrological year and period, with the columns ``year`` (the hydrological
    year), ``period`` (``winter`` for XI-IV, ``summer`` for V-X, ``annual``) and, for
    the variable ``P``, ``P_min``, ``P_mean`` and ``P_max`` (found without the unit
    suffix) and, when present, ``P_min_start`` and ``P_max_start``, the date (and time)
    of each extreme. The ``annual`` row gives the annual mean; the annual extremes are
    taken from the half-years by
    :func:`statystyk.half_years.annual_extremes_from_half_years`. Other columns
    are ignored. ``records`` are the rows inline, the records of a JSON file, read the
    same way.

    Parameters
    ----------
    path : str or os.PathLike or None
        The file (option ``half_year_file``); ``None`` with ``records``.
    parameter : str
        The variable: ``"Q"``, ``"H"`` or ``"T"``.
    records : sequence of Mapping, optional
        The rows inline (option ``half_years``), instead of ``path``.

    Returns
    -------
    HalfYearValues
        The values by year, ascending; ``NaN`` and ``None`` where missing.

    Raises
    ------
    InvalidParameterError
        If neither or both of ``path`` and ``records`` are given, ``records`` fail
        as a file would (``details.option`` ``half_years``, the same reasons), or a
        value is a provider's code of a gap (``gap_code``).
    NotFoundError
        If the file does not exist.
    InputDataError
        If the file is malformed or lacks a column (``missing_column``), a year is not
        a whole number (``bad_year``), a period is not one of the three
        (``bad_period``), a year and period appear twice (``duplicate_period``) or a
        cell is not a number or a date.
    """
    if (path is None) == (records is None):
        raise InvalidParameterError(
            "Give exactly one of 'half_year_file' or 'half_years'",
            details={
                "option": "half_years" if records is not None else "half_year_file",
                "reason": "one_of",
                "groups": [["half_year_file"], ["half_years"]],
            },
        )
    if path is not None:
        return _half_years_of_table(read_table(path), parameter, "half_year_file")
    table = _inline_table(records, "half_years")
    try:
        return _half_years_of_table(table, parameter, "half_years")
    except InputDataError as exc:
        raise _as_option(exc, "half_years") from None


def _half_years_of_table(table: Table, parameter: str, option: str) -> HalfYearValues:
    """Read the half-year characteristics of :func:`load_half_years` from a table."""
    from statystyk.half_years import HalfYearPart, HalfYearValues

    source = _Source(path=table.source)
    year_column = table.resolve_column("year", option=option)
    period_column = table.resolve_column("period", option=option)
    numbers = {
        stat: table.numbers(f"{parameter}_{stat}", option=option)
        for stat in ("min", "mean", "max")
    }
    starts = {
        stat: _optional_column(table, f"{parameter}_{stat}_start", option)
        for stat in ("min", "max")
    }
    rows: dict[tuple[int, str], int] = {}
    for row in range(table.n_rows):
        cell = table.data[year_column][row]
        year = _to_year(cell)
        if year is None:
            source.fail(
                f"row {row + 1}, column {year_column!r}: {_shown(cell)!r} is not a "
                "year (a whole number)",
                reason="bad_year",
                column=year_column,
                row=row + 1,
                value=_shown(cell),
            )
        label = table.data[period_column][row]
        period = str(label).strip().lower() if label is not None else ""
        if period not in _HALF_YEAR_PERIODS:
            source.fail(
                f"row {row + 1}, column {period_column!r}: {_shown(label)!r} is not "
                "winter, summer or annual",
                reason="bad_period",
                column=period_column,
                row=row + 1,
                value=_shown(label),
            )
        if (year, period) in rows:
            source.fail(
                f"row {row + 1}: the {period} values of {year} appear twice",
                reason="duplicate_period",
                row=row + 1,
                value=f"{year} {period}",
            )
        rows[(year, period)] = row
    if not rows:
        source.fail("the file has no data rows", reason="empty")
    starts_on = np.array(
        [
            f"{year}-05-01" if period == "summer" else f"{year - 1}-11-01"
            for year, period in rows  # in the order of the rows
        ]
    )
    for stat, column in numbers.items():
        name = table.resolve_column(f"{parameter}_{stat}", option=option)
        found = _UNIT.search(name)
        refuse_gap_codes(
            column,
            option=option,
            name=f"{parameter} {found[0]}" if found else parameter,
            column=name,
            path=table.source if option == "half_year_file" else None,
            dates=starts_on,
        )
    years = sorted({year for year, _ in rows})

    def values(period: str, stat: str) -> NDArray[np.float64]:
        out = np.full(len(years), np.nan)
        for at, year in enumerate(years):
            row = rows.get((year, period))
            if row is not None:
                out[at] = numbers[stat][row]
        return out

    def dates(period: str, stat: str) -> tuple[str | None, ...]:
        column = starts[stat]
        out: list[str | None] = []
        for year in years:
            row = rows.get((year, period))
            if column is None or row is None or math.isnan(numbers[stat][row]):
                out.append(None)
            else:
                out.append(_extreme_date(table.data[column][row], source, column, row))
        return tuple(out)

    def part(period: str) -> HalfYearPart:
        return HalfYearPart(
            min=values(period, "min"),
            mean=values(period, "mean"),
            max=values(period, "max"),
            min_dates=dates(period, "min"),
            max_dates=dates(period, "max"),
        )

    return HalfYearValues(
        years=np.array(years, dtype=np.int64),
        winter=part("winter"),
        summer=part("summer"),
        annual_mean=values("annual", "mean"),
    )
