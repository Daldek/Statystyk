"""Documents in the old and in the present field names are read alike (DAT-1.1)."""

from __future__ import annotations

import json

import pytest

from statystyk import InputDataError
from statystyk.catalog.inputs import read_table
from statystyk.tool import TOOL

SERIES = {
    "schema": "hydrolog-series/1",
    "name": "Raba — Q max",
    "variable": "Q",
    "unit": "m3/s",
    "step": "year",
    "statistic": "max",
    "year_type": "hydrological",
    "years": [2001, 2002, 2003, 2004],
    "values": [10.0, 14.5, 12.5, 16.0],
}
FORMS = {
    "without a station": {},
    "old": {"station": "149180010"},
    "present": {
        "provider": "IMGW",
        "station_code": "149180010",
        "dataset": "pl.imgw.hydro_daily",
        "interval": {
            "zone": "UTC",
            "start": "06:00",
            "length": "P1D",
            "label": "start",
        },
    },
    "both": {"station": "149180010", "station_code": "149180010"},
}


def _trend(tmp_path, document):
    path = tmp_path / "raba.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    options = {"input_file": str(path), "value_column": "Q"}
    return TOOL.run_command("series trend", options)


def _handoff(payload):
    return {
        "schema": "nogat-handoff/1",
        "created_at": "2026-12-24T10:15:00Z",
        "producer": {"tool": "archiwista", "version": "0.4.0"},
        "subject": "Raba",
        "provenance": {"series": {"source": "imgw"}},
        "payload": payload,
    }


@pytest.mark.parametrize("wrap", [dict, _handoff], ids=["alone", "handed off"])
@pytest.mark.parametrize("form", FORMS)
def test_a_series_in_either_form_gives_the_same_result(tmp_path, form, wrap):
    plain = _trend(tmp_path, SERIES)

    result = _trend(tmp_path, wrap({**SERIES, **FORMS[form]}))

    assert result.to_dict()["result"] == plain.to_dict()["result"]
    assert result.notices == plain.notices


def test_the_providers_own_year_stands_beside_the_year(tmp_path):
    """The statistics count by ``years``, whatever the provider's year is (DAT-3.4)."""
    document = {**SERIES, "provider_year": [2000, 2001, 2002, 2003]}
    path = tmp_path / "raba.json"
    path.write_text(json.dumps(document), encoding="utf-8")

    table = read_table(path)

    assert table.columns == ("year", "Q", "provider_year")
    assert table.data["provider_year"] == [2000, 2001, 2002, 2003]
    result = _trend(tmp_path, document).to_dict()
    assert result["result"] == _trend(tmp_path, SERIES).to_dict()["result"]
    short = json.dumps({**document, "provider_year": [2000]})
    path.write_text(short, encoding="utf-8")
    with pytest.raises(InputDataError) as caught:
        read_table(path)
    assert caught.value.details["reason"] == "length_mismatch"


def test_an_unknown_field_of_a_persons_file_is_passed_over_and_named(tmp_path):
    plain = _trend(tmp_path, SERIES).to_dict()

    result = _trend(tmp_path, {**SERIES, "statoin": "149180010"}).to_dict()

    assert result["result"] == plain["result"]
    said = [n for n in result["notices"] if n["code"] == "unknown_field"]
    assert [n["details"] for n in said] == [{"fields": ["statoin"]}]


def test_an_unknown_field_of_a_handoff_is_passed_over_in_silence(tmp_path):
    """A program wrote it: its next version may add a field (DAT-6.1)."""
    result = _trend(tmp_path, _handoff({**SERIES, "added_later": 1}))

    assert "unknown_field" not in [n.code for n in result.notices]
