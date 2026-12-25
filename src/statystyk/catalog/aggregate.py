"""Group ``aggregate``: daily and monthly statistics of a dated series.

``aggregate daily`` gives the maximum, mean, median, minimum and count of each day of
the hydrological year over the years; ``aggregate monthly`` those of each calendar
month with the standard deviation, coefficient of variation, skewness and the
confidence interval of the month's long-term mean. The operations are in
:mod:`statystyk.operations.aggregate`.
"""

from __future__ import annotations

from szkarpawa import Command, Option

from statystyk.catalog._attribution import ATTRIBUTION
from statystyk.catalog._series import DATED_ONE_OF, DATED_OPTIONS

_DAILY_FLOWS = "tests/fixtures/daily_flows_3y.csv"

COMMANDS: tuple[Command, ...] = (
    Command(
        name="aggregate daily",
        operation_id="statystyk_aggregate_daily",
        summary_pl=("Oblicz statystyki dobowe z wielolecia szeregu dobowego"),
        summary=("Compute day-of-year statistics over all years of a daily series"),
        description_pl=(
            "Maksimum, średnia, mediana, minimum i liczba obserwacji dla każdej "
            "doby roku hydrologicznego (1 = 1 XI, do 366) ze wszystkich lat. Doby są "
            "liczone: od 1 III doba roku przestępnego ma numer o 1 większy, więc "
            "dalsza doba łączy dwie daty, a doba 366 jest tylko z lat przestępnych. "
            "Do krzywych reżimu dobowego; wartości miesięczne daje "
            "`aggregate monthly`. "
            "Wymaga dat; NaN jest pomijane. Wynik to tablice o jednakowej długości."
        ),
        description=(
            "Maximum, mean, median, minimum and count for each day of the "
            "hydrological year (1 = 1 Nov, up to 366) over all years. Days are "
            "counted: from 1 Mar a leap year's day is one higher, so a later day pools "
            "two dates and day 366 holds leap years only. Use for daily regime "
            "curves; for monthly values use `aggregate monthly`. Needs dates; NaN is "
            "skipped. Results are arrays of equal length."
        ),
        computation_version=3,
        result_schema="statystyk-aggregate-daily/1",
        cardinality="bounded",
        rules=(
            "Give dates with the values, or a file with a date column.",
            "Check `notices` for skipped missing values.",
            "Days without observations are not in the arrays.",
        ),
        rules_pl=(
            "Podaj daty z wartościami albo plik z kolumną dat.",
            "Sprawdź `notices` pod kątem pominiętych braków danych.",
            "Doby bez obserwacji nie występują w tablicach.",
        ),
        errors=(
            "validation_error",
            "not_found",
            "data_error",
            "calculation_error",
            "forbidden",
        ),
        example_results=(
            {
                "day_of_year": [1.0, 2.0, 3.0],
                "max_values": [2.88, 2.67, 7.7],
                "min_values": [2.57, 2.58, 2.64],
                "count": [3.0, 3.0, 3.0],
            },
        ),
        function="statystyk.operations.aggregate_daily",
        options=(*DATED_OPTIONS, ATTRIBUTION),
        one_of=DATED_ONE_OF,
        examples=(
            {
                "input_file": _DAILY_FLOWS,
                "value_column": "Q",
                "date_column": "date",
            },
        ),
    ),
    Command(
        name="aggregate monthly",
        operation_id="statystyk_aggregate_monthly",
        summary_pl=(
            "Oblicz statystyki miesięczne z przedziałem ufności średniej (t-Studenta)"
        ),
        summary=(
            "Compute monthly statistics with a t-Student confidence interval of the"
            " mean"
        ),
        description_pl=(
            "Dla miesięcy 1–12: maksimum, średnia, mediana, minimum, odchylenie "
            "standardowe, współczynnik zmienności, skośność i przedział ufności "
            "średniej wieloletniej ze średnich miesiąca w kolejnych latach (wartości "
            "dobowe nie są niezależne). Współczynnik zmienności jest `null` dla "
            "miesiąca z wartością poniżej 0 albo z samych zer (wymaga prawdziwego "
            "zera, jak przepływ). Do tabel reżimu miesięcznego; wartości dobowe daje "
            "`aggregate daily`. Wymaga dat i wartości we wszystkich 12 miesiącach."
        ),
        description=(
            "For months 1–12: maximum, mean, median, minimum, standard deviation, "
            "variation coefficient, skewness and the confidence interval of the "
            "long-term mean from the yearly means of the month. The variation "
            "coefficient is null for a month with a value below 0 or all 0. Use for "
            "monthly regime tables; for daily values use `aggregate daily`."
        ),
        computation_version=4,
        result_schema="statystyk-aggregate-monthly/1",
        cardinality="bounded",
        rules=(
            "Give values for all 12 months, else calculation_error.",
            (
                "Check `notices`: `single_value_month`, `single_year_month`, "
                "`short_months_left_out`."
            ),
            "Results are in the unit of the series.",
        ),
        rules_pl=(
            (
                "Podaj wartości ze wszystkich 12 miesięcy, inaczej wystąpi "
                "calculation_error."
            ),
            (
                "Sprawdź `notices` (`single_value_month`, `single_year_month`): taki "
                "miesiąc ma `null` w miarach rozrzutu albo w przedziale ufności; "
                "`short_months_left_out`: miesiące z brakami pominięte w przedziale."
            ),
            "Wyniki są w jednostce szeregu.",
        ),
        errors=(
            "validation_error",
            "not_found",
            "data_error",
            "calculation_error",
            "forbidden",
        ),
        example_results=(
            {
                "months": [1.0, 2.0, 3.0],
                "mean_values": [6.09946, 6.86659, 7.22269],
                "ci_lower": [5.18291, 6.29446, 6.92101],
                "confidence_level": 0.9,
            },
        ),
        function="statystyk.operations.aggregate_monthly",
        options=(
            *DATED_OPTIONS,
            Option(
                name="confidence_level",
                type="number",
                description_pl=(
                    "Poziom ufności przedziału średniej, z przedziału otwartego "
                    "(0, 1), np. 0,95."
                ),
                description=(
                    "Confidence level of the interval of the mean, in the open "
                    "interval (0, 1), e.g. 0.95."
                ),
                default=0.95,
                exclusive_minimum=0,
                maximum=1,
            ),
            ATTRIBUTION,
        ),
        one_of=DATED_ONE_OF,
        examples=(
            {
                "input_file": _DAILY_FLOWS,
                "value_column": "Q",
                "date_column": "date",
                "confidence_level": 0.9,
            },
        ),
    ),
)
