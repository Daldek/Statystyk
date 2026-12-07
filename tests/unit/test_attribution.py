"""The providers' lines in every product (Nogat DEV §20, ADR-0028).

The lines are legal texts that must stay byte for byte as the providers' terms and
Nogat's standard give them, so the first tests quote them in full.
"""

import json
from pathlib import Path

import pytest

import statystyk
from statystyk._attribution import (
    CHMU_PROCESSED,
    CHMU_SOURCE,
    IMGW_PROCESSED,
    IMGW_SOURCE,
    PMAXTP_MONOGRAPH,
    PMAXTP_PROCESSED,
    PMAXTP_SOURCE,
    TERMS_DANEPUBLICZNE,
    TERMS_HYDRO,
    TERMS_PMAXTP,
    Attribution,
)
from statystyk.catalog.inputs import read_table
from statystyk.cli import main

FIXTURES = Path(__file__).parents[1] / "fixtures"
OLD_OBSERWATOR_CHMU_PROCESSED = (
    "Dane ČHMÚ zostały przetworzone (normalizacja i zmiana formatu)"
)
"""Obserwator's CP before Nogat ECO-071, which said what it did with ČHMÚ's data."""
OLD_HYDROLOG_CHMU_PROCESSED = (
    "Dane ČHMÚ zostały przetworzone (obliczenia hydrologiczne programem Hydrolog)"
)
"""Hydrolog's own CP before Nogat ECO-071."""
RETIRED_NOTICE = (
    "Dane IMGW-PIB można wykorzystywać nieodpłatnie do celów prywatnych "
    "(niezarobkowych). Wykorzystanie w działalności gospodarczej, na stronach z "
    "reklamami lub do celów wymienionych w regulaminie (m.in. planowanie w "
    "gospodarowaniu wodami, art. 317 Prawa wodnego) wymaga umowy z IMGW-PIB."
)
"""N, IMGW-PIB's terms summarised, which products carried before Nogat ECO-065."""


class TestTheLines:
    """The lines are those of DEV §20, byte for byte."""

    def test_imgw_pib(self):
        assert IMGW_SOURCE == (
            "Źródłem pochodzenia danych jest Instytut Meteorologii i Gospodarki Wodnej "
            "– Państwowy Instytut Badawczy"
        )
        assert IMGW_PROCESSED == (
            "Dane Instytutu Meteorologii i Gospodarki Wodnej – Państwowego Instytutu "
            "Badawczego zostały przetworzone"
        )

    def test_pmaxtp(self):
        assert PMAXTP_SOURCE == (
            "Źródłem pochodzenia danych jest Instytut Meteorologii i Gospodarki Wodnej "
            "– Państwowy Instytut Badawczy, dane pochodzą ze strony "
            "https://klimat.imgw.pl/opady-maksymalne"
        )
        assert PMAXTP_PROCESSED == (
            "Dane Instytutu Meteorologii i Gospodarki Wodnej – Państwowego Instytutu "
            "Badawczego pochodzące ze strony https://klimat.imgw.pl/opady-maksymalne "
            "zostały przetworzone"
        )
        assert PMAXTP_MONOGRAPH == (
            "„Modele probabilistyczne opadów maksymalnych o określonym czasie trwania "
            "i prawdopodobieństwie przewyższenia – Projekt PMAXTP”, red. Bogdan "
            "Ozga-Zieliński, Instytut Meteorologii i Gospodarki Wodnej – Państwowy "
            "Instytut Badawczy, Warszawa 2022"
        )

    def test_chmu(self):
        assert CHMU_SOURCE == (
            "Źródło danych: Český hydrometeorologický ústav (ČHMÚ), "
            "https://opendata.chmi.cz, licencja CC BY 4.0 "
            "(https://creativecommons.org/licenses/by/4.0/)"
        )
        assert CHMU_PROCESSED == "Dane ČHMÚ zostały przetworzone"

    def test_the_terms_lines(self):
        assert TERMS_DANEPUBLICZNE == (
            "Regulamin danych IMGW-PIB: https://danepubliczne.imgw.pl/regulations"
        )
        assert TERMS_HYDRO == (
            "Regulamin serwisu hydrologicznego IMGW-PIB: https://hydro.imgw.pl/#/regulamin"
        )
        assert TERMS_PMAXTP == (
            "Regulamin danych PMAXTP: https://klimat.imgw.pl/opady-maksymalne"
        )


class TestRecognition:
    """An input's lines become the complete lines of their providers."""

    def test_a_source_line_brings_the_processed_line_and_the_terms(self):
        attribution = Attribution.from_lines([IMGW_SOURCE])

        assert attribution.lines == (IMGW_SOURCE, IMGW_PROCESSED)
        assert attribution.terms_notice == (TERMS_DANEPUBLICZNE,)

    def test_pmaxtps_source_line_brings_its_own_lines_not_imgws(self):
        attribution = Attribution.from_lines([PMAXTP_SOURCE])

        assert attribution.lines == (PMAXTP_SOURCE, PMAXTP_PROCESSED, PMAXTP_MONOGRAPH)
        assert attribution.terms_notice == (TERMS_PMAXTP,)

    def test_hydro_imgw_pl_takes_imgws_lines_and_its_own_terms(self):
        attribution = Attribution.of("imgw_hydro")

        assert attribution.lines == (IMGW_SOURCE, IMGW_PROCESSED)
        assert attribution.terms_notice == (TERMS_HYDRO,)

    def test_a_final_full_stop_and_blanks_do_not_hide_a_line(self):
        attribution = Attribution.from_lines([f"  {IMGW_SOURCE}. "])

        assert attribution.lines == (IMGW_SOURCE, IMGW_PROCESSED)

    def test_an_older_chmu_credit_becomes_the_complete_one(self):
        """Obserwator's credit without the licence's link."""
        older = (
            "Źródło danych: Český hydrometeorologický ústav (ČHMÚ), "
            "https://opendata.chmi.cz, licencja CC BY 4.0"
        )
        attribution = Attribution.from_lines([older])

        assert attribution.lines == (CHMU_SOURCE, CHMU_PROCESSED)
        assert attribution.terms_notice == ()

    @pytest.mark.parametrize(
        "given",
        [
            [OLD_OBSERWATOR_CHMU_PROCESSED],
            [OLD_HYDROLOG_CHMU_PROCESSED, CHMU_PROCESSED],
            [OLD_OBSERWATOR_CHMU_PROCESSED, f"{OLD_HYDROLOG_CHMU_PROCESSED}."],
            ["Dane ČHMÚ zostały przetworzone ()", CHMU_SOURCE],
        ],
    )
    def test_an_older_cp_with_its_detail_is_the_one_cp(self, given):
        """Nogat ECO-071: whatever its parentheses say, written once, without them."""
        attribution = Attribution.from_lines(given)

        assert attribution.lines == (CHMU_SOURCE, CHMU_PROCESSED)

    def test_a_line_that_only_begins_like_cp_is_another_line(self):
        """Only the parenthetical form of ECO-071 is CP; other words stay verbatim."""
        other = "Dane ČHMÚ zostały przetworzone przez Przykład sp. z o.o."

        assert Attribution.from_lines([other]).lines == (other,)

    def test_lines_of_several_providers_take_the_order_of_dev_20_4(self):
        attribution = (
            Attribution.of("chmu")
            | Attribution.from_lines(["Inny dostawca danych"])
            | Attribution.of("pmaxtp")
            | Attribution.from_lines([IMGW_PROCESSED])
        )

        assert attribution.lines == (
            IMGW_SOURCE,
            IMGW_PROCESSED,
            PMAXTP_SOURCE,
            PMAXTP_PROCESSED,
            PMAXTP_MONOGRAPH,
            CHMU_SOURCE,
            CHMU_PROCESSED,
            "Inny dostawca danych",
        )
        assert attribution.terms_notice == (TERMS_DANEPUBLICZNE, TERMS_PMAXTP)

    def test_terms_lines_given_with_the_lines_are_sorted_out(self):
        """The option takes both kinds mixed; an unknown terms link stays one."""
        other = "Regulamin serwisu Przykład: https://example.org/terms"
        attribution = Attribution.from_lines([TERMS_PMAXTP, other, PMAXTP_SOURCE])

        assert attribution.lines == (PMAXTP_SOURCE, PMAXTP_PROCESSED, PMAXTP_MONOGRAPH)
        assert attribution.terms_notice == (TERMS_PMAXTP, other)

    @pytest.mark.parametrize(
        ("retired", "lines", "terms"),
        [
            (
                "Dane pochodzą z serwisu hydrologicznego IMGW-PIB https://hydro.imgw.pl",
                (IMGW_SOURCE, IMGW_PROCESSED),
                (TERMS_HYDRO,),
            ),
            (RETIRED_NOTICE, (), ()),
            (
                "Regulamin: https://danepubliczne.imgw.pl/regulations",
                (),
                (TERMS_DANEPUBLICZNE,),
            ),
            ("Regulamin: https://hydro.imgw.pl/#/regulamin", (), (TERMS_HYDRO,)),
            ("Regulamin: https://klimat.imgw.pl/opady-maksymalne", (), (TERMS_PMAXTP,)),
            ("Regulamin: https://example.org/terms", (), ()),
        ],
    )
    def test_a_line_retired_by_eco_065_is_read_as_what_it_stood_for(
        self, retired, lines, terms
    ):
        """H names hydro.imgw.pl, an old address its new line, N and others go."""
        for given in (
            Attribution.from_lines([retired]),
            Attribution.from_lines([], [retired]),
        ):
            assert given.lines == lines
            assert given.terms_notice == terms

    def test_no_line_is_no_attribution(self):
        attribution = Attribution.from_lines(["", "   ", None])

        assert not attribution
        assert attribution.to_dict() == {}


class TestFiles:
    """The CSV columns of DEV-20.5, as the tables of Nogat's tools hold them."""

    def test_a_short_tables_last_cell_holds_the_rest_of_the_lines(self, tmp_path):
        """A table with fewer rows than lines joins the rest into its last cell."""
        path = tmp_path / "short.csv"
        path.write_text(
            "time_min,discharge_m3s,attribution,terms_notice\n"
            f'0,0.5,"{PMAXTP_SOURCE}",{TERMS_PMAXTP}\n'
            f'10,2.5,"{PMAXTP_PROCESSED}\n{PMAXTP_MONOGRAPH}",\n',
            encoding="utf-8",
        )

        table = read_table(path)

        assert table.data["discharge_m3s"] == ["0.5", "2.5"]
        assert table.attribution.to_dict() == Attribution.of("pmaxtp").to_dict()

    def test_the_attribution_columns_are_not_data(self, tmp_path):
        path = tmp_path / "with-lines.csv"
        path.write_text(
            "time_min,discharge_m3s,attribution,terms_notice\n"
            f"0,0.5,{IMGW_SOURCE},{TERMS_DANEPUBLICZNE}\n"
            f"10,2.5,{IMGW_PROCESSED},\n"
            "20,1.0,,\n",
            encoding="utf-8",
        )

        table = read_table(path)

        assert table.columns == ("time_min", "discharge_m3s")
        assert table.attribution.lines == (IMGW_SOURCE, IMGW_PROCESSED)


def _observer_export(
    path: Path, *, lines: list[str], terms: list[str], legacy: bool = False
) -> Path:
    """Write a daily series as Obserwator's ``series export`` does, with its lines.

    The values are ``daily_flows_3y.csv`` (three hydrological years); the columns
    ``attribution`` and ``terms_notice`` hold one line per row (DEV-20.5). ``legacy``
    writes an export of Obserwator 3.0.x, whose columns ``attribution_source`` and
    ``attribution_processed`` before them hold the first two lines in the first row.
    """
    rows = (FIXTURES / "daily_flows_3y.csv").read_text(encoding="utf-8").splitlines()
    old = ["attribution_source", "attribution_processed"] if legacy else []
    out = [",".join(["date", "year", "Q [m3/s]", "Q_flag", *old, "attribution"])]
    out[0] += ",terms_notice"
    for number, row in enumerate(rows[1:]):
        date, value = row.split(",")
        year = int(date[:4]) + (1 if date[5:7] in ("11", "12") else 0)
        pair = (lines[:2] if number == 0 else ["", ""]) if legacy else []
        line = lines[number] if number < len(lines) else ""
        term = terms[number] if number < len(terms) else ""
        cells = [date, str(year), value, "value", *pair, line, term]
        out.append(",".join(f'"{cell}"' if "," in cell else cell for cell in cells))
    path.write_text("\r\n".join(out) + "\r\n", encoding="utf-8")
    return path


class TestResults:
    """The envelope of a run carries the lines of its data (ADR-0028)."""

    @pytest.mark.parametrize("legacy", [False, True])
    def test_frequency_of_an_obserwator_export_carries_s_and_p(self, tmp_path, legacy):
        """Today's export or Obserwator 3.0.x's, whose two more columns are lines."""
        export = _observer_export(
            tmp_path / "q_daily.csv",
            lines=[IMGW_SOURCE, IMGW_PROCESSED],
            terms=[TERMS_DANEPUBLICZNE],
            legacy=legacy,
        )

        envelope = statystyk.run_command(
            "series frequency",
            input_file=str(export),
            value_column="Q",
            date_column="date",
        ).to_dict()

        assert envelope["attribution"] == [IMGW_SOURCE, IMGW_PROCESSED]
        assert envelope["terms_notice"] == [TERMS_DANEPUBLICZNE]
        assert envelope["result"]["n_years"] == 3

    def test_an_export_with_obserwators_two_columns_only_gets_the_terms(self):
        """An export made before the columns of DEV-20.5: S and P, the terms added."""
        envelope = statystyk.run_command(
            "aggregate daily",
            input_file=str(FIXTURES / "obserwator_series_export.csv"),
            value_column="Q",
            date_column="date",
        ).to_dict()

        assert envelope["attribution"] == [IMGW_SOURCE, IMGW_PROCESSED]
        assert envelope["terms_notice"] == [TERMS_DANEPUBLICZNE]

    @pytest.mark.parametrize(
        "processed", [CHMU_PROCESSED, OLD_OBSERWATOR_CHMU_PROCESSED]
    )
    def test_a_chmu_export_carries_its_credit_and_one_cp(self, tmp_path, processed):
        """Obserwator's export of today or of before Nogat ECO-071."""
        export = _observer_export(
            tmp_path / "chmu.csv", lines=[CHMU_SOURCE, processed], terms=[]
        )

        envelope = statystyk.run_command(
            "series trend", input_file=str(export), value_column="Q"
        ).to_dict()

        assert envelope["attribution"] == [CHMU_SOURCE, CHMU_PROCESSED]
        assert "terms_notice" not in envelope

    def test_values_without_a_source_carry_nothing(self):
        envelope = statystyk.run_command(
            "series trend", values=[3.0, 5.0, 4.0, 6.0, 8.0, 7.0]
        ).to_dict()

        assert "attribution" not in envelope
        assert "terms_notice" not in envelope

    def test_the_command_line_takes_the_lines_as_a_json_array(self, capsys):
        code = main(
            [
                "series",
                "trend",
                "--values",
                "3,5,4,6,8,7",
                "--attribution",
                json.dumps([IMGW_SOURCE], ensure_ascii=False),
                "--json",
            ]
        )

        envelope = json.loads(capsys.readouterr().out)
        assert code == 0
        assert envelope["attribution"][0] == IMGW_SOURCE
        assert envelope["inputs"]["attribution"] == [IMGW_SOURCE]

    def test_the_human_output_prints_the_lines_before_the_notices(self, capsys):
        code = main(
            [
                "aggregate",
                "daily",
                "--input-file",
                str(FIXTURES / "obserwator_series_export.csv"),
                "--value-column",
                "Q",
                "--date-column",
                "date",
                "--lang",
                "en",
            ]
        )

        out = capsys.readouterr().out
        assert code == 0
        sources = out.index("Data sources:")
        assert out.index(f"  {IMGW_SOURCE}\n") > sources
        assert out.index(f"  {TERMS_DANEPUBLICZNE}") > out.index(f"  {IMGW_PROCESSED}")
        assert "Notices:" not in out or out.index("Notices:") > sources


STATION_ANALYSES = [
    pytest.param("series threshold-events", {"threshold": 7.0}, id="threshold-events"),
    pytest.param("series duration-curve", {}, id="duration-curve"),
    pytest.param("series seasonality", {"statistic": "min"}, id="seasonality"),
    pytest.param("series harmonics", {"harmonics": 1}, id="harmonics"),
]
"""The commands of the station analyses (plan 2026-11-13) and their own options."""


class TestStationAnalyses:
    """The station analyses carry the lines of the series they read (ADR-0028)."""

    @pytest.mark.parametrize(("command", "options"), STATION_ANALYSES)
    def test_an_obserwator_export_gives_its_lines(self, tmp_path, command, options):
        export = _observer_export(
            tmp_path / "q_daily.csv",
            lines=[IMGW_SOURCE, IMGW_PROCESSED],
            terms=[TERMS_DANEPUBLICZNE],
        )

        envelope = statystyk.run_command(
            command,
            input_file=str(export),
            value_column="Q",
            date_column="date",
            **options,
        ).to_dict()

        assert envelope["attribution"] == [IMGW_SOURCE, IMGW_PROCESSED]
        assert envelope["terms_notice"] == [TERMS_DANEPUBLICZNE]

    @pytest.mark.parametrize(("command", "options"), STATION_ANALYSES)
    def test_a_series_given_inline_takes_the_option(self, command, options):
        """A handed-off series has no file: its source line comes as `attribution`."""
        rows = (FIXTURES / "daily_flows_3y.csv").read_text("utf-8").splitlines()[1:]
        dates, values = zip(*(row.split(",") for row in rows), strict=True)

        envelope = statystyk.run_command(
            command,
            values=[float(value) for value in values],
            dates=list(dates),
            attribution=[IMGW_SOURCE],
            **options,
        ).to_dict()

        assert envelope["attribution"] == [IMGW_SOURCE, IMGW_PROCESSED]
        assert envelope["terms_notice"] == [TERMS_DANEPUBLICZNE]

    def test_a_batch_line_has_its_own_calls_lines_the_batch_all(self, tmp_path):
        """A line carries the lines of its own call only; the batch's envelope all."""
        _observer_export(
            tmp_path / "q_daily.csv",
            lines=[IMGW_SOURCE, IMGW_PROCESSED],
            terms=[TERMS_DANEPUBLICZNE],
        )
        calls = [
            {
                "command": "series trend",
                "options": {"values": [3.0, 5.0, 4.0, 6.0, 8.0, 7.0]},
            },
            {
                "command": "series duration-curve",
                "options": {
                    "input_file": "q_daily.csv",
                    "value_column": "Q",
                    "date_column": "date",
                },
            },
            {
                "command": "series trend",
                "options": {"values": [7.0, 8.0, 6.0, 4.0, 5.0, 3.0]},
            },
        ]
        batch = tmp_path / "calls.jsonl"
        batch.write_text("".join(json.dumps(c) + "\n" for c in calls), "utf-8")

        envelope = statystyk.run_command(
            "commands batch", input_file=str(batch), output=str(tmp_path / "out.jsonl")
        ).to_dict()

        lines = [
            json.loads(line)
            for line in (tmp_path / "out.jsonl").read_text("utf-8").splitlines()
        ]
        assert "attribution" not in lines[0]
        assert lines[1]["attribution"] == [IMGW_SOURCE, IMGW_PROCESSED]
        assert lines[1]["terms_notice"] == [TERMS_DANEPUBLICZNE]
        assert "attribution" not in lines[2]
        assert envelope["attribution"] == [IMGW_SOURCE, IMGW_PROCESSED]
        assert envelope["terms_notice"] == [TERMS_DANEPUBLICZNE]
