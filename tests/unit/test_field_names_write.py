"""Results carry the present names of the data model (Nogat DAT-4.1, DAT-7.1)."""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pytest
from szkarpawa import InvalidParameterError

from statystyk.tool import TOOL
from tests.unit.test_field_names_read import SERIES


def test_the_duration_curve_writes_the_present_names_alone():
    days = np.arange("2022-11-01", "2023-11-01", dtype="datetime64[D]")
    options = {
        "dates": days.astype(str).tolist(),
        "values": [1.0 + day % 40 for day in range(days.size)],
        "exceedances_percent": [10, 50],
    }

    result = TOOL.run_command("series duration-curve", options).to_dict()

    assert result["computation_version"] == 4
    assert result["result"]["exceedances_percent"] == [10.0, 50.0]
    assert len(result["result"]["curve_exceedances_percent"]) == len(
        result["result"]["curve_values"]
    )
    assert not [name for name in result["result"] if name.endswith("_percents")]


@pytest.mark.parametrize(
    ("command", "options"),
    [
        ("series trend", {"years": [2001, 2002, 2003, 2004]}),
        ("series harmonics", {"first_year": 2001}),
        ("series duration-curve", {"exceedance_percents": [50]}),
        ("series frequency", {"return_periods": [10]}),
    ],
)
def test_the_options_of_the_former_convention_are_gone(command, options):
    with pytest.raises(InvalidParameterError) as caught:
        TOOL.run_command(command, {"values": [3.0, 4.5, 4.0, 6.2], **options})

    assert caught.value.details["reason"] == "unknown_option"


def test_the_former_years_of_values_are_not_taken_for_a_period():
    """``series homogeneity --years`` named the years of the values once."""
    options = {"values": [3.0, 4.5, 4.0, 6.2], "years": "2001-2004"}
    with pytest.raises(InvalidParameterError) as caught:
        TOOL.run_command("series homogeneity", options)

    assert caught.value.details == {"option": "years", "reason": "not_applicable"}


class TestTheOriginOfASeries:
    @staticmethod
    def _inputs(path):
        options = {"input_file": str(path), "value_column": "Q"}
        return TOOL.run_command("series trend", options).to_dict()["provenance"]

    def test_of_a_handoff(self, tmp_path):
        path = tmp_path / "raba.json"
        origin = {
            "source": "imgw",
            "station": "149180010",
            "dataset": "pl.imgw.hydro_daily",
            "series_version": "series/versions/x/2026-12-20_1a2b3c4d",
        }
        document = {
            "schema": "nogat-handoff/1",
            "provenance": {"series": origin},
            "payload": {**SERIES, "provider": "IMGW"},
        }
        path.write_text(json.dumps(document), encoding="utf-8")

        (entry,) = self._inputs(path)["inputs"]

        assert entry == {
            "option": "input_file",
            "provider": "IMGW",
            "station_code": "149180010",
            "dataset": "pl.imgw.hydro_daily",
            "version": "series/versions/x/2026-12-20_1a2b3c4d",
            "variable": "Q",
            "unit": "m3/s",
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }

    def test_of_a_csv_is_its_column_and_its_hash(self, tmp_path):
        path = tmp_path / "raba.csv"
        path.write_text("Q [m3/s]\n1\n3\n2\n4\n", encoding="utf-8")

        (entry,) = self._inputs(path)["inputs"]

        assert entry["variable"] == "Q"
        assert entry["unit"] == "m3/s"
        assert "provider" not in entry
