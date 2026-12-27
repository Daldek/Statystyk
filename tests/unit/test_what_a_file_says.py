"""A file that says its numbers are not what a command takes them for (ADR-006)."""

import json
from pathlib import Path

import numpy as np
import pytest
from szkarpawa import InputDataError, InvalidParameterError

from statystyk.tool import TOOL

YEARS = range(1991, 2021)
VALUES = [round(20.0 + 7.0 * np.sin(year * 1.7), 2) for year in YEARS]


def _codes(command: str, path: Path, **options: object) -> list[str]:
    run = TOOL.run_command(
        command, {"input_file": str(path), "value_column": "Q", **options}
    )
    return [item["code"] for item in run.to_dict()["notices"]]


def _file(path: Path, rows: list[str], header: str = "year,Q [m3/s]") -> Path:
    path.write_text("\n".join([header, *rows]), encoding="utf-8")
    return path


ANNUAL = [f"{year},{value}" for year, value in zip(YEARS, VALUES, strict=True)]
FREQUENCY = {"distribution": "log_normal", "fit_method": "moments"}


@pytest.mark.parametrize(
    ("command", "options"),
    [("series frequency", FREQUENCY), ("series homogeneity", {})],
)
class TestSeveralValuesAYear:
    """Values that are not one a year, by a column that no option names."""

    def test_a_daily_file_without_its_date_column(self, tmp_path, command, options):
        days = np.arange("2019-11-01", "2021-11-01", dtype="datetime64[D]").astype(str)
        rows = [f"{day},{n % 9 + 1}" for n, day in enumerate(days)]
        path = _file(tmp_path / "a.csv", rows, "date,Q [m3/s]")
        assert "several_values_a_year" in _codes(command, path, **options)

    def test_half_years(self, tmp_path, command, options):
        rows = [f"{row}\n{row}" for row in ANNUAL]
        path = _file(tmp_path / "a.csv", rows)
        assert "several_values_a_year" in _codes(command, path, **options)

    def test_the_maxima_of_calendar_years_with_their_dates(
        self, tmp_path, command, options
    ):
        """In two years of three the maxima fall in one hydrological year."""
        rows = [
            f"{year}-{(12, 3, 7)[year % 3]:02d}-04,{value}"
            for year, value in zip(YEARS, VALUES, strict=True)
        ]
        path = _file(tmp_path / "a.csv", rows, "date,Q [m3/s]")
        codes = _codes(command, path, **options)
        assert not {"several_values_a_year", "rows_not_in_time_order"} & set(codes)


class TestRowsNotInTimeOrder:
    """A file sorted from the newest year."""

    @pytest.mark.parametrize("command", ["series trend", "series homogeneity"])
    def test_it_is_told_where_the_order_matters(self, tmp_path, command):
        path = _file(tmp_path / "a.csv", ANNUAL[::-1])
        assert "rows_not_in_time_order" in _codes(command, path)
        path = _file(tmp_path / "b.csv", ANNUAL)
        assert "rows_not_in_time_order" not in _codes(command, path)

    def test_the_order_changes_no_fit(self, tmp_path):
        path = _file(tmp_path / "a.csv", ANNUAL[::-1])
        codes = _codes("series frequency", path, **FREQUENCY)
        assert "rows_not_in_time_order" not in codes


def test_annual_minima_are_not_fitted_as_maxima(tmp_path):
    document = {
        "schema": "hydrolog-series/1",
        "name": "A",
        "variable": "Q",
        "unit": "m3/s",
        "step": "year",
        "statistic": "min",
        "year_type": "hydrological",
        "years": list(YEARS),
        "values": VALUES,
    }
    path = tmp_path / "a.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(InputDataError) as caught:
        _codes("series frequency", path, **FREQUENCY)
    assert caught.value.details["reason"] == "annual_minima"
    assert _codes("series trend", path) is not None
    path.write_text(json.dumps(document | {"statistic": "max"}), encoding="utf-8")
    assert "several_values_a_year" not in _codes("series frequency", path, **FREQUENCY)


@pytest.mark.parametrize(
    ("command", "options"),
    [("series rose", {"bounds": [0.0, 5.0]}), ("series mean-vector", {})],
)
@pytest.mark.parametrize(
    ("header", "refused"),
    [
        ("dir [deg]", False),
        ("dir [°]", False),
        ("dir (from)", False),
        ("dir", False),
        ("dir [rad]", True),
        ("dir (rad)", True),
        ("dir_rad", True),
        ("dir_deg", False),
        ("dir [10 deg]", True),
    ],
)
def test_directions_are_in_degrees(tmp_path, command, options, header, refused):
    path = _file(tmp_path / "a.csv", ["1.5,3", "3.1,4"], f"{header},v")
    options = {
        "input_file": str(path),
        "direction_column": header,
        "magnitude_column": "v",
        **options,
    }
    if not refused:
        assert TOOL.run_command(command, options).to_dict()["result"]
        return
    with pytest.raises(InvalidParameterError) as caught:
        TOOL.run_command(command, options)
    assert caught.value.details["reason"] == "unit_mismatch"
    assert caught.value.details["column"] == header


@pytest.mark.parametrize("command", ["series trend", "series homogeneity"])
def test_a_separator_of_thousands_is_refused(tmp_path, command):
    rows = ["1991,987.5", '1992,"1,234"', "1993,1021.0", "1994,1100.4"]
    path = _file(tmp_path / "a.csv", rows)
    with pytest.raises(InputDataError) as caught:
        _codes(command, path)
    assert caught.value.details["reason"] == "thousands_separator"
    assert (caught.value.details["row"], caught.value.details["value"]) == (2, "1,234")
    path = _file(tmp_path / "b.csv", ["1991;1,234", "1992;2,5", "1993;3", "1994;0,4"])
    path.write_text(path.read_text().replace("year,Q", "year;Q"), encoding="utf-8")
    assert _codes(command, path) is not None
