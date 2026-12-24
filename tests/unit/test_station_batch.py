"""The batch and IMGW-PIB's half-years in frequency commands.

``commands batch`` is Szkarpawa's, tested there on its toy tool; the tests here run
Statystyk's commands in it: their lines, the paths of their files and the path policy.
"""

from __future__ import annotations

import json
import shlex
import shutil
from pathlib import Path

import pytest
from szkarpawa import CalculationError, InvalidParameterError

from statystyk import run_command as run
from statystyk.catalog.inputs import read_table
from statystyk.cli import main
from statystyk.tool import TOOL

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
DAILY = "station_daily.csv"
HALF_YEARS = "station_half_years.csv"
# A synthetic station of 15 complete years (2009-2023).
HALF_YEARS_15Y = "station_half_years_15y.csv"
# The calls of a station's batch, by name and by operation id, on DAILY and HALF_YEARS.
BATCH = "station_batch.jsonl"
# The winter and summer maxima and minima of Q in station_half_years.csv, 2019-2023.
Q_MAXIMA = [72.18, 132.13, 102.57, 41.19, 76.55]


@pytest.fixture
def station(tmp_path: Path) -> Path:
    """A directory with the station's files, as Obserwator would write them."""
    for name in (DAILY, HALF_YEARS, HALF_YEARS_15Y):
        shutil.copy(FIXTURES / name, tmp_path / name)
    return tmp_path


def write_calls(directory: Path, *lines: object) -> Path:
    """A JSON Lines file of calls; a ``str`` line is written as it is."""
    path = directory / "calls.jsonl"
    text = [line if isinstance(line, str) else json.dumps(line) for line in lines]
    path.write_text("\n".join(text) + "\n", encoding="utf-8")
    return path


def call(command: str, **options: object) -> dict[str, object]:
    return {"command": command, "options": options}


def batch(calls: Path, **options: object) -> tuple[dict, list[dict]]:
    """Run a batch; its envelope and the documents of its output lines."""
    output = calls.parent / "results.jsonl"
    envelope = TOOL.run_command(
        "commands batch",
        {"input_file": str(calls), "output": str(output), **options},
    ).to_dict()
    lines = output.read_text(encoding="utf-8").splitlines()
    return envelope, [json.loads(line) for line in lines]


class TestBatch:
    def test_each_line_is_what_the_command_line_prints_for_the_call_alone(
        self, station, monkeypatch, capsys
    ):
        lines = (FIXTURES / BATCH).read_text(encoding="utf-8").splitlines()
        calls = [json.loads(line) for line in lines]
        calls += [
            call("series frequency", values=[1.0, 2.0]),  # calculation_error
            call(
                "series threshold-events",
                input_file="missing.csv",
                value_column="Q",
                date_column="date",
                threshold=1,
            ),
        ]
        path = write_calls(station, *calls)
        monkeypatch.chdir(station)
        _, documents = batch(path)
        output = (station / "results.jsonl").read_text(encoding="utf-8").splitlines()

        for line, (text, item) in enumerate(zip(output, calls, strict=True), start=1):
            command = TOOL.get_command(str(item["command"]))
            argv = shlex.split(TOOL.format_command(command, item["options"]))[1:]
            argv.append("--json")
            code = main(argv)
            out, err = capsys.readouterr()
            alone = out if code == 0 else err.splitlines()[-1] + "\n"
            assert text + "\n" == alone, f"line {line}"
        assert [d["schema"] for d in documents] == [
            "statystyk-result/1",
            "statystyk-result/1",
            "statystyk-result/1",
            "statystyk-error/1",
            "statystyk-error/1",
        ]
        assert [d["result"]["schema"] for d in documents[:3]] == [
            "statystyk-aggregate-monthly/1",
            "statystyk-series-threshold-events/1",
            "statystyk-series-frequency/1",
        ]
        assert [d["code"] for d in documents[3:]] == ["calculation_error", "not_found"]

    def test_relative_paths_are_taken_from_the_directory_of_the_calls(
        self, station, tmp_path_factory, monkeypatch
    ):
        path = write_calls(
            station, call("series frequency", half_year_file=HALF_YEARS_15Y)
        )
        monkeypatch.chdir(tmp_path_factory.mktemp("elsewhere"))
        envelope, documents = batch(path)

        assert envelope["status"] == "ok"
        assert documents[0]["inputs"]["half_year_file"] == str(station / HALF_YEARS_15Y)

    def test_the_path_policy_of_the_batch_covers_every_call(
        self, station, tmp_path_factory
    ):
        outside = tmp_path_factory.mktemp("outside") / HALF_YEARS_15Y
        shutil.copy(station / HALF_YEARS_15Y, outside)
        path = write_calls(
            station,
            call("series frequency", half_year_file=HALF_YEARS_15Y),
            call("series frequency", half_year_file=str(outside)),
        )
        envelope = TOOL.run_command(
            "commands batch",
            {"input_file": str(path), "output": str(station / "results.jsonl")},
            allowed_dirs=[station],
        ).to_dict()
        assert envelope["result"]["failed"] == [
            {"line": 2, "command": "series frequency", "code": "forbidden"}
        ]

    def test_inline_relative_paths_are_taken_from_the_working_directory(
        self, station, monkeypatch
    ):
        monkeypatch.chdir(station)
        envelope = TOOL.run_command(
            "commands batch",
            {"calls": [call("series frequency", half_year_file=HALF_YEARS_15Y)]},
        ).to_dict()

        assert envelope["status"] == "ok"
        assert envelope["result"]["results"][0]["result"]["source"] == "half_years"


class TestHalfYearsInTheFrequencyCommands:
    def test_frequency_fits_the_larger_half_year_maxima(self, station):
        half = run(
            "series frequency", half_year_file=str(station / HALF_YEARS)
        ).to_dict()["result"]
        given = run("series frequency", values=Q_MAXIMA).to_dict()["result"]

        assert half["source"] == "half_years" and given["source"] == "values"
        assert half["annual_maxima"] == Q_MAXIMA
        assert half["hydrological_years"] == [2019, 2020, 2021, 2022, 2023]
        assert half["incomplete_years"] == []
        assert half["distributions"] == given["distributions"]

    def test_a_year_with_one_half_year_is_left_out_and_named(self, station):
        path = station / HALF_YEARS_15Y
        rows = path.read_text(encoding="utf-8").splitlines()
        header = rows[0].split(",")
        column = header.index("Q_max [m3/s]")
        at = rows.index(next(row for row in rows if row.startswith("2012,summer,")))
        cells = rows[at].split(",")
        cells[column] = ""
        rows[at] = ",".join(cells)
        path.write_text("\n".join(rows) + "\n", encoding="utf-8")

        result = run("series frequency", half_year_file=str(path)).to_dict()
        assert result["result"]["hydrological_years"] == [
            year for year in range(2009, 2024) if year != 2012
        ]
        assert result["result"]["incomplete_years"] == [2012]

    def test_homogeneity_takes_the_years_of_the_file(self, station):
        result = run(
            "series homogeneity",
            half_year_file=str(station / HALF_YEARS),
            split_year=2021,
        ).to_dict()["result"]
        given = run(
            "series homogeneity",
            values=Q_MAXIMA,
            value_years=[2019, 2020, 2021, 2022, 2023],
            split_year=2021,
        ).to_dict()["result"]

        assert (result["source"], result["hydrological_years"]) == (
            "half_years",
            [2019, 2020, 2021, 2022, 2023],
        )
        assert (given["source"], given["hydrological_years"]) == ("values", None)
        for test in ("mann_whitney", "kolmogorov_smirnov", "pettitt"):
            assert result[test] == given[test]

    def test_the_period_chooses_the_years_of_a_daily_series_or_the_file(self, station):
        half = run(
            "series frequency",
            half_year_file=str(station / HALF_YEARS),
            years="2020-2022",
        ).to_dict()["result"]
        assert half["hydrological_years"] == [2020, 2021, 2022]

        # Days are missing in 2021 and 2022, so every day asked for leaves 2019, 2020
        # and 2023: from 2020 on two.
        options = {
            "input_file": str(station / DAILY),
            "value_column": "Q",
            "date_column": "date",
        }
        every = run("series homogeneity", **options).to_dict()
        assert every["result"]["hydrological_years"] == [2019, 2020, 2021, 2022, 2023]
        options["min_year_days"] = 366
        daily = run("series homogeneity", **options).to_dict()
        assert daily["result"]["hydrological_years"] == [2019, 2020, 2023]
        with pytest.raises(CalculationError) as short:
            run("series homogeneity", **options, years="2020-")
        assert short.value.details["count"] == 2

    def test_a_period_needs_years_and_the_sources_exclude_each_other(self, station):
        with pytest.raises(InvalidParameterError) as caught:
            run("series frequency", values=Q_MAXIMA, years="2020-")
        assert caught.value.details == {
            "option": "years",
            "reason": "not_applicable",
        }
        with pytest.raises(InvalidParameterError) as both:
            run(
                "series seasonality",
                half_year_file=str(station / HALF_YEARS),
                dates=["2020-01-01"],
            )
        assert both.value.details["reason"] == "conflict"
        with pytest.raises(CalculationError) as empty:
            run(
                "series frequency",
                half_year_file=str(station / HALF_YEARS),
                years="2030-",
            )
        assert empty.value.details["reason"] == "no_values_in_period"

    @pytest.mark.parametrize(
        "command", ["series seasonality", "series frequency", "series homogeneity"]
    )
    def test_inline_half_years_give_the_result_of_a_json_half_year_file(
        self, station, command
    ):
        records = read_table(station / HALF_YEARS).records()
        path = station / "half_years.json"
        path.write_text(json.dumps(records), encoding="utf-8")

        from_file = TOOL.run_command(command, {"half_year_file": str(path)}).to_dict()
        inline = TOOL.run_command(command, {"half_years": records}).to_dict()

        assert from_file["status"] == "ok"
        assert from_file["inputs"]["half_year_file"] == str(path)
        assert inline["inputs"]["half_years"] == records
        [origin] = from_file.pop("provenance")["inputs"]
        assert origin["option"] == "half_year_file"
        del from_file["inputs"], inline["inputs"]
        assert inline == from_file

    def test_a_flaw_of_inline_half_years_is_their_validation_error(self):
        with pytest.raises(InvalidParameterError) as caught:
            TOOL.run_command(
                "series frequency",
                {"half_years": [{"year": 2020, "period": "spring", "Q_min": 1}]},
            )
        assert caught.value.details == {
            "reason": "missing_column",
            "column": "Q_mean",
            "available": ["year", "period", "Q_min"],
            "option": "half_years",
        }
        assert str(caught.value) == "Option 'half_years': no column 'Q_mean'"
