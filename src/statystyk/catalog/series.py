"""Group ``series``: general statistics of a series.

The frequency analysis of annual maxima with the intervals of its quantiles, the
Mann-Kendall trend test with Sen's slope, the homogeneity tests, the harmonics of the
annual cycle, the seasonality of annual extremes, events beyond a threshold and
duration curves. The operations are in :mod:`statystyk.operations.series`. The
commands were Hydrolog 0.12.0's ``stats flood-frequency``, ``mann-kendall``,
``homogeneity``, ``harmonics``, ``seasonality``, ``threshold-events`` and
``duration-curve`` (docs/decisions/001).
"""

from __future__ import annotations

from dataclasses import replace

from szkarpawa import Command, Option, RangeCheck

from statystyk.catalog._attribution import ATTRIBUTION
from statystyk.catalog._series import (
    DATE_COLUMN,
    DATED_ONE_OF,
    DATED_OPTIONS,
    DATES,
    HALF_YEAR_FILE,
    HALF_YEAR_ONE_OF,
    HALF_YEARS,
    INPUT_FILE,
    MIN_YEAR_DAYS_OPTION,
    PERIOD_BOUNDS,
    SERIES_DOCUMENT,
    SERIES_DOCUMENT_PL,
    VALUE_COLUMN,
    VALUES,
    YEARS,
)

_FIXTURES = "tests/fixtures"
_OBSERWATOR_EXPORT = f"{_FIXTURES}/obserwator_series_export.csv"
_DAILY_FLOWS = f"{_FIXTURES}/daily_flows_3y.csv"
_ANNUAL_MAXIMA = f"{_FIXTURES}/annual_maxima.csv"
_STATION_DAILY = f"{_FIXTURES}/station_daily.csv"
_STATION_HALF_YEARS = f"{_FIXTURES}/station_half_years.csv"
# A synthetic station of 15 complete hydrological years (2009-2023): its daily
# discharge, for the interval of the median annual duration curve (it needs years).
_DAILY_FLOWS_15Y = f"{_FIXTURES}/daily_flows_15y.csv"
# Hourly series of one invented station of November 2026: the wind (direction from
# which it blows, speed; calms without a direction and with 0, a missing speed and a
# missing direction) and the waves (Hm0, Tp and the mean direction they come from).
_WIND_HOURLY = f"{_FIXTURES}/wind_hourly.csv"
_WAVES_HOURLY = f"{_FIXTURES}/waves_hourly.csv"
# A current at a mooring: the direction it flows to [degrees] and its speed [m/s].
_CURRENT_DIRECTIONS = [10.0, 45.0, 80.0, 190.0, 200.0, 215.0, 30.0, 20.0]
_CURRENT_SPEEDS = [0.12, 0.35, 0.08, 0.22, 0.41, 0.18, 0.05, 0.27]

# Errors of the commands that read a dated daily series.
_STATION_ERRORS = (
    "validation_error",
    "not_found",
    "data_error",
    "calculation_error",
    "forbidden",
)

_RETURN_PERIODS = Option(
    name="return_periods_years",
    type="number_list",
    unit="a",
    deprecated_names=("return_periods",),
    description_pl=(
        "Okresy powtarzalności T [lata], każdy większy od 1; domyślnie 2, 5, 10, 20, "
        "50, 100, 500, 1000."
    ),
    description=(
        "Return periods T [years], each greater than 1; default 2, 5, 10, 20, 50, "
        "100, 500, 1000."
    ),
    default=(2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 500.0, 1000.0),
    exclusive_minimum=1,
)

# The levels of the `intervals` of the frequency commands (ECO-091): one or a list.
_CONFIDENCE_LEVEL = Option(
    name="confidence_level",
    type="number_or_list",
    description_pl=(
        "Poziom ufności przedziałów kwantyli (`intervals`), z przedziału otwartego "
        "(0, 1), np. 0,95, albo lista różnych poziomów, np. 0,95 i 0,68 (wyniki w tej "
        "kolejności)."
    ),
    description=(
        "Confidence level of the quantiles' `intervals`, in the open interval (0, 1), "
        "e.g. 0.95, or a list of distinct levels, e.g. [0.95, 0.68] (results in that "
        "order)."
    ),
    default=0.95,
    exclusive_minimum=0,
    exclusive_maximum=1,
)

# The variable of IMGW-PIB's half-year file in the frequency commands.
_HALF_YEAR_PARAMETER = Option(
    name="parameter",
    type="choice",
    description_pl=(
        "Zmienna półroczy (`half_year_file` albo `half_years`): wskazuje ich kolumny; "
        "szeregu dobowego ani wartości nie zmienia."
    ),
    description=(
        "The variable of the half-years (`half_year_file` or `half_years`): it picks "
        "their columns; it does not change a daily series or values."
    ),
    choices=("Q", "H"),
    meanings={
        "Q": "Discharge: the columns Q_min, Q_max.",
        "H": "Stage: the columns H_min, H_max.",
    },
    meanings_pl={
        "Q": "Przepływ: kolumny Q_min, Q_max.",
        "H": "Stan wody: kolumny H_min, H_max.",
    },
    default="Q",
)
# The annual extremes of a frequency command: values, a daily series or the half-years.
_ANNUAL_ONE_OF = (("values",), ("input_file", "value_column"), *HALF_YEAR_ONE_OF)

# Series whose values are not dated: annual maxima or a series ordered in time.
_UNDATED_ONE_OF = (("values",), ("input_file", "value_column"))

# The series of annual maxima: the maxima themselves, or a daily series whose
# hydrological years give them.
_ANNUAL_VALUES = replace(
    VALUES,
    description_pl=(
        "Szereg w kolejności czasowej: maksima roczne (bez `dates`) albo wartości "
        "dobowe (z `dates`; maksima roczne są wtedy wybierane z lat hydrologicznych "
        "XI–X, zob. `min_year_days`). Długie szeregi podawaj w pliku (`input_file`)."
    ),
    description=(
        "Series in time order: annual maxima (without `dates`) or daily values (with "
        "`dates`; the annual maxima are then taken of the hydrological years Nov–Oct, "
        "see `min_year_days`). Give long series in a file (`input_file`)."
    ),
)
_ANNUAL_DATES = replace(
    DATES,
    description_pl=(
        "Daty wartości dobowych w formacie ISO `RRRR-MM-DD`, ściśle rosnące, tyle samo "
        "co `values`; pomiń, gdy `values` to maksima roczne."
    ),
    description=(
        "Dates of daily values in ISO format `YYYY-MM-DD`, strictly increasing, as "
        "many as `values`; omit when `values` are annual maxima."
    ),
)
_ANNUAL_DATE_COLUMN = replace(
    DATE_COLUMN,
    description_pl=(
        "Nazwa kolumny z datami ISO w `input_file` (np. `date`); podaj dla szeregu "
        "dobowego, pomiń dla maksimów rocznych."
    ),
    description=(
        "Name of the column with ISO dates in `input_file` (e.g. `date`); give it for "
        "a daily series, omit it for annual maxima."
    ),
)

# The pairs of a direction with its magnitude: inline lists or two columns of a file.
_DIRECTION_OPTIONS: tuple[Option, ...] = (
    Option(
        name="directions_deg",
        type="number_list",
        unit="deg",
        deprecated_names=("directions",),
        description_pl=(
            "Kierunki w stopniach od północy zgodnie z ruchem wskazówek zegara, od 0 "
            "do 360 (360 to północ). Szereg z brakami (pusta komórka) i długie szeregi "
            "podawaj w pliku (`input_file`)."
        ),
        description=(
            "Directions in degrees clockwise from north, 0 to 360 (360 is north). "
            "Give a series with missing values (an empty cell) or a long one in a file "
            "(`input_file`)."
        ),
    ),
    Option(
        name="magnitudes",
        type="number_list",
        description_pl=(
            "Wielkość dla każdego kierunku, co najmniej 0: prędkość wiatru lub prądu, "
            "wysokość fali; tyle samo co `directions_deg`."
        ),
        description=(
            "The magnitude of each direction, at least 0: the speed of the wind or a "
            "current, a wave height; as many as `directions_deg`."
        ),
    ),
    replace(
        INPUT_FILE,
        description_pl=(
            "Plik CSV (przecinek lub średnik, wiersz nagłówka) albo JSON z kierunkiem "
            "i wielkością w wierszach, np. eksport godzinowego wiatru albo boi z "
            "Obserwatora. Kolumny wskazują `direction_column` i `magnitude_column`."
        ),
        description=(
            "CSV file (comma or semicolon, header row) or JSON file with a direction "
            "and a magnitude per row, e.g. Obserwator's export of hourly wind or of a "
            "buoy. The columns are named by `direction_column` and `magnitude_column`."
        ),
    ),
    Option(
        name="direction_column",
        type="string",
        description_pl=(
            "Nazwa kolumny z kierunkami w `input_file` (bez jednostki w nawiasie "
            "kwadratowym wystarczy)."
        ),
        description=(
            "Name of the column with the directions in `input_file` (the name without "
            "the unit in square brackets is enough)."
        ),
    ),
    Option(
        name="magnitude_column",
        type="string",
        description_pl="Nazwa kolumny z wielkościami w `input_file`.",
        description="Name of the column with the magnitudes in `input_file`.",
    ),
)

_CONVENTION = Option(
    name="convention",
    type="choice",
    description_pl=(
        "Co mówią kierunki: skąd wielkość przychodzi (`from`: wiatr, fale) albo dokąd "
        "zmierza (`to`: prądy morskie). Nazywa wynik, niczego nie przelicza."
    ),
    description=(
        "What the directions give: where the quantity comes from (`from`: wind, "
        "waves) or goes to (`to`: sea currents). It names the result and converts "
        "nothing."
    ),
    choices=("from", "to"),
    meanings={
        "from": "The direction the quantity comes from (meteorological convention).",
        "to": "The direction the quantity goes to (oceanographic convention).",
    },
    meanings_pl={
        "from": "Kierunek, z którego wielkość przychodzi (konwencja meteorologiczna).",
        "to": "Kierunek, w którym wielkość zmierza (konwencja oceanograficzna).",
    },
    default="from",
)

COMMANDS: tuple[Command, ...] = (
    Command(
        name="series frequency",
        operation_id="statystyk_series_frequency",
        summary_pl=(
            "Oblicz kwantyle wezbrań dla okresów powtarzalności z maksimów rocznych"
        ),
        summary=("Compute flood quantiles for return periods from annual maxima"),
        description_pl=(
            "Dopasowuje rozkłady log-normalny, GEV, Pearsona III i Weibulla do "
            "maksimów rocznych (domyślnie L-momenty; największa wiarygodność, "
            "momenty, najmniejsze kwadraty albo wszystkie metody naraz) i podaje "
            "kwantyle z przedziałami ufności (`intervals`) i miarami zgodności (KS, "
            "A², AIC). Do przepływów miarodajnych; niżówki: `hydrolog stats low-flow`."
        ),
        description=(
            "Fits log-normal, GEV, Pearson III and Weibull distributions to annual "
            "maxima (L-moments by default; maximum likelihood, moments, least squares "
            "or all at once) and gives quantiles with `intervals` and goodness-of-fit "
            "(KS, A², AIC). Use for design discharges; low flows are Hydrolog's."
        ),
        computation_version=4,
        result_schema="statystyk-series-frequency/1",
        cardinality="bounded",
        rules=(
            (
                "Pass annual maxima without dates, a daily series with dates or "
                "`half_year_file`."
            ),
            (
                "Check `notices`: `extreme_left_out`, under 30 years, "
                "`interval_not_computed`."
            ),
            (
                "Rank by `aic`; KS p-value is indicative; a low A² proves nothing at "
                "`ad_inconclusive_levels`."
            ),
        ),
        rules_pl=(
            (
                "Podaj maksima roczne bez dat, szereg dobowy z datami albo "
                "`half_year_file`."
            ),
            (
                "Sprawdź `notices`: `extreme_left_out`, próby krótsze niż 30 lat, "
                "`interval_not_computed`."
            ),
            (
                "Porządkuj rozkłady wg `aic`; p-value KS jest orientacyjne; A² poniżej "
                "wartości krytycznej nie potwierdza rozkładu na poziomach "
                "`ad_inconclusive_levels`."
            ),
        ),
        errors=(
            "validation_error",
            "not_found",
            "data_error",
            "calculation_error",
            "forbidden",
        ),
        core=True,
        example_results=(
            {"n_years": 35, "best_distribution": "log_normal", "source": "values"},
            {
                "n_years": 3,
                "annual_maxima": [21.12, 13.99, 24.93],
                "hydrological_years": [2022, 2023, 2024],
                "best_distribution": "gev",
                "source": "daily",
            },
            {
                "n_years": 5,
                "annual_maxima": [72.18, 132.13, 102.57, 41.19, 76.55],
                "hydrological_years": [2019, 2020, 2021, 2022, 2023],
                "incomplete_years": [],
                "source": "half_years",
                "distributions": [
                    {
                        "distribution_name": "log_normal",
                        "intervals": [
                            {
                                "confidence_level": 0.95,
                                "ci_method": "parametric_bootstrap",
                                "ci_samples": 999,
                            },
                            {
                                "confidence_level": 0.68,
                                "ci_method": "parametric_bootstrap",
                            },
                        ],
                    }
                ],
            },
        ),
        function="statystyk.operations.series_frequency",
        options=(
            _ANNUAL_VALUES,
            _ANNUAL_DATES,
            INPUT_FILE,
            VALUE_COLUMN,
            _ANNUAL_DATE_COLUMN,
            HALF_YEAR_FILE,
            HALF_YEARS,
            _HALF_YEAR_PARAMETER,
            Option(
                name="distribution",
                type="choice",
                description_pl=("Rozkład do dopasowania."),
                description=("Distribution to fit."),
                choices=("all", "log_normal", "gev", "pearson3", "weibull"),
                meanings={
                    "all": "Fit the four distributions, sorted by AIC.",
                    "log_normal": "Log-normal, 2 parameters, location 0.",
                    "gev": "Generalized extreme value.",
                    "pearson3": "Pearson type III.",
                    "weibull": "Weibull.",
                },
                meanings_pl={
                    "all": "Dopasuj cztery rozkłady, posortowane wg AIC.",
                    "log_normal": "Log-normalny, 2 parametry, położenie 0.",
                    "gev": "Uogólniony rozkład wartości ekstremalnych (GEV).",
                    "pearson3": "Pearsona typu III.",
                    "weibull": "Weibulla.",
                },
                default="all",
            ),
            Option(
                name="fit_method",
                type="choice",
                description_pl="Metoda estymacji parametrów rozkładów.",
                description="Method that estimates the distribution parameters.",
                choices=("mle", "moments", "l_moments", "least_squares", "all"),
                meanings={
                    "mle": "Maximum likelihood.",
                    "moments": "Method of moments: mean, variance, skewness.",
                    "l_moments": "Method of L-moments (Hosking and Wallis 1997).",
                    "least_squares": "Least squares of quantiles at plotting points.",
                    "all": "Each distribution by each method, sorted by AIC.",
                },
                meanings_pl={
                    "mle": "Największa wiarygodność.",
                    "moments": "Metoda momentów: średnia, wariancja, skośność.",
                    "l_moments": "Metoda L-momentów (Hosking i Wallis 1997).",
                    "least_squares": "Najmniejsze kwadraty kwantyli w pozycjach "
                    "empirycznych.",
                    "all": "Każdy rozkład każdą metodą, posortowane wg AIC.",
                },
                default="l_moments",
            ),
            _RETURN_PERIODS,
            YEARS,
            MIN_YEAR_DAYS_OPTION,
            _CONFIDENCE_LEVEL,
            ATTRIBUTION,
        ),
        one_of=_ANNUAL_ONE_OF,
        typical_ranges=(RangeCheck("flood_frequency", "years", result="n_years"),),
        examples=(
            {
                "input_file": _ANNUAL_MAXIMA,
                "value_column": "Qmax",
                "distribution": "all",
                "return_periods_years": [10, 50, 100],
            },
            {
                "input_file": _DAILY_FLOWS,
                "value_column": "Q",
                "date_column": "date",
                "distribution": "gev",
            },
            {
                "half_year_file": _STATION_HALF_YEARS,
                "return_periods_years": [10, 100],
                "confidence_level": [0.95, 0.68],
            },
        ),
    ),
    Command(
        name="series trend",
        operation_id="statystyk_series_trend",
        summary_pl=(
            "Zbadaj trend monotoniczny szeregu testem Manna–Kendalla i oszacuj "
            "nachylenie Sena"
        ),
        summary=(
            "Test a series for a monotonic trend (Mann–Kendall) and estimate Sen's "
            "slope"
        ),
        description_pl=(
            "Nieparametryczny test Manna–Kendalla (S, Z, dwustronne p-value: dokładne "
            "poniżej 10 wartości, z rozkładu normalnego od 10; kierunek trendu) z "
            "nachyleniem Sena, wyrazem wolnym Conovera i przedziałem ufności "
            "nachylenia 1 − alpha wg Gilberta (od 10 wartości). Do trendów wartości "
            "rocznych i oceny stacjonarności przed `series frequency`. NaN jest "
            "pomijane. Wariancja S z poprawką na powtórzenia wartości (Kendall 1975)."
        ),
        description=(
            "Non-parametric Mann–Kendall test (S, Z, two-sided p-value, exact below "
            "10 values; trend direction) with Sen's slope, Conover's intercept and "
            "Gilbert's 1 − alpha slope interval (from 10 values). For trends of "
            "independent, e.g. annual, values and before `series frequency`. NaN is "
            "skipped. Var(S) is corrected for ties."
        ),
        computation_version=3,
        result_schema="statystyk-series-trend/1",
        rules=(
            "Pass 3 to 5,000 values in time order; `value_years` make the slope per "
            "year.",
            "A trend is detected when `p_value` is below `alpha`.",
            "Notice `serial_correlation`: too many trends are found.",
        ),
        rules_pl=(
            "Podaj od 3 do 5000 wartości w kolejności czasowej; z `value_years` "
            "nachylenie jest na rok.",
            "Trend jest wykryty, gdy `p_value` jest mniejsze niż `alpha`.",
            "Uwaga `serial_correlation`: trend wykrywa się zbyt często.",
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
                "s_statistic": -6.0,
                "p_value": 0.943392,
                "trend_detected": False,
                "trend_direction": "none",
                "significance_level": 0.05,
            },
            {
                "s_statistic": 29.0,
                "p_value": 0.0122661,
                "trend_detected": True,
                "trend_direction": "increasing",
                "significance_level": 0.05,
                "sen_slope": 17.5778,
            },
            {
                "s_statistic": -6.0,
                "sen_slope": -0.08,
                "sen_intercept": 290.48,
                "sen_slope_lower": -1.36249,
                "sen_slope_upper": 1.31055,
            },
            {
                "s_statistic": 4.0,
                "sen_slope": 0.958333,
                "sen_slope_lower": None,
                "sen_slope_upper": None,
            },
        ),
        function="statystyk.operations.series_trend",
        options=(
            replace(
                VALUES,
                description_pl=(
                    "Szereg w kolejności czasowej, np. maksima roczne (od 3 do 5000 "
                    "wartości). Długie szeregi podawaj w pliku (`input_file`)."
                ),
                description=(
                    "Series in time order, e.g. annual maxima (3 to 5,000 values). "
                    "Give long series in a file (`input_file`)."
                ),
            ),
            Option(
                name="value_years",
                type="number_list",
                deprecated_names=("years",),
                description_pl=(
                    "Lata wartości z `values`: liczby całkowite, ściśle rosnące (mogą "
                    "mieć luki), tyle samo co `values`. Nachylenie Sena jest wtedy na "
                    "rok, bez nich na krok szeregu."
                ),
                description=(
                    "Years of the `values`: whole numbers, strictly increasing (gaps "
                    "allowed), as many as `values`. Sen's slope is then per year, "
                    "without them per step of the series."
                ),
            ),
            replace(
                INPUT_FILE,
                description_pl=(
                    "Plik CSV (przecinek lub średnik, wiersz nagłówka) albo JSON z "
                    "szeregiem; wiersze w kolejności czasowej. Kolumny wskazują "
                    f"`value_column` i `year_column`. {SERIES_DOCUMENT_PL}"
                ),
                description=(
                    "CSV file (comma or semicolon, header row) or JSON file with the "
                    "series; rows in time order. The columns are named by "
                    f"`value_column` and `year_column`. {SERIES_DOCUMENT}"
                ),
            ),
            VALUE_COLUMN,
            Option(
                name="year_column",
                type="string",
                description_pl=(
                    "Nazwa kolumny z latami wartości w `input_file` (np. `year`): "
                    "nachylenie Sena jest wtedy na rok."
                ),
                description=(
                    "Name of the column with the years of the values in `input_file` "
                    "(e.g. `year`): Sen's slope is then per year."
                ),
            ),
            Option(
                name="alpha",
                type="number",
                description_pl=(
                    "Poziom istotności testu z przedziału otwartego (0, 1), np. 0,05; "
                    "przedział ufności nachylenia obejmuje 1 − alpha."
                ),
                description=(
                    "Significance level of the test, in the open interval (0, 1), "
                    "e.g. 0.05; the confidence interval of the slope covers 1 − alpha."
                ),
                default=0.05,
                exclusive_minimum=0,
                exclusive_maximum=1,
            ),
            Option(
                name="method",
                type="choice",
                description_pl=(
                    "Test trendu; `mann_kendall`, test Manna–Kendalla z nachyleniem "
                    "Sena, jest jedyny i domyślny."
                ),
                description=(
                    "The trend test; `mann_kendall`, the Mann–Kendall test with "
                    "Sen's slope, is the only one and the default."
                ),
                choices=("mann_kendall",),
                meanings={
                    "mann_kendall": (
                        "Mann–Kendall test with Sen's slope, Conover's intercept and "
                        "Gilbert's interval of the slope."
                    ),
                },
                meanings_pl={
                    "mann_kendall": (
                        "Test Manna–Kendalla z nachyleniem Sena, wyrazem wolnym "
                        "Conovera i przedziałem nachylenia wg Gilberta."
                    ),
                },
                default="mann_kendall",
            ),
            ATTRIBUTION,
        ),
        one_of=_UNDATED_ONE_OF,
        examples=(
            {
                "input_file": _ANNUAL_MAXIMA,
                "value_column": "Qmax",
                "alpha": 0.05,
            },
            {
                "values": [
                    312.0,
                    287.5,
                    401.2,
                    355.9,
                    298.4,
                    420.7,
                    389.1,
                    450.3,
                    433.8,
                    470.2,
                ],
            },
            {
                "input_file": _ANNUAL_MAXIMA,
                "value_column": "Qmax",
                "year_column": "year",
            },
            {"values": [3.0, 4.5, 4.0, 6.2], "value_years": [2021, 2022, 2023, 2024]},
        ),
    ),
    Command(
        name="series homogeneity",
        operation_id="statystyk_series_homogeneity",
        summary_pl=(
            "Zbadaj jednorodność maksimów rocznych testami Manna-Whitneya, "
            "Kołmogorowa-Smirnowa i Pettitta"
        ),
        summary=(
            "Test annual maxima for homogeneity (Mann-Whitney U, Kolmogorov-Smirnov, "
            "Pettitt)"
        ),
        description_pl=(
            "Porównuje maksima roczne sprzed i od roku `split_year` (domyślnie połowy "
            "ciągu) dwustronnymi testami Manna-Whitneya U i Kołmogorowa-Smirnowa dla "
            "dwóch prób; test Pettitta wskazuje najbardziej prawdopodobny punkt "
            "zmiany. Do sprawdzenia ciągu przed `series frequency`. Lata z "
            "mniej niż `min_year_days` dniami są pomijane."
        ),
        description=(
            "Compares the annual maxima before and after `split_year` (default: the "
            "halves) by the two-sided Mann-Whitney U and two-sample "
            "Kolmogorov-Smirnov tests; Pettitt's test finds the most probable change "
            "point. Use before `series frequency`."
        ),
        computation_version=5,
        result_schema="statystyk-series-homogeneity/1",
        rules=(
            (
                "Pass annual maxima (`value_years`/`year_column` for `split_year`), a "
                "daily series with dates or `half_year_file`."
            ),
            (
                "A test rejects homogeneity when `homogeneous` is false (`p_value` "
                "below `alpha`)."
            ),
            (
                "Set `split_year` by a known event, not by Pettitt's "
                "`change_point_year`."
            ),
        ),
        rules_pl=(
            (
                "Podaj maksima roczne (z `value_years` albo `year_column`, by użyć "
                "`split_year`), szereg dobowy z datami albo `half_year_file`."
            ),
            (
                "Test odrzuca jednorodność, gdy `homogeneous` jest fałszem (`p_value` "
                "mniejsze niż `alpha`)."
            ),
            (
                "Ustal `split_year` według znanego zdarzenia, a nie "
                "`change_point_year` testu Pettitta."
            ),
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
                "n_years": 35,
                "split_index": 11,
                "split_year": 2000,
                "before": {"last_year": 1999},
                "after": {"first_year": 2000},
                "mann_whitney": {"statistic": 124.0, "homogeneous": True},
                "pettitt": {"change_point_year": 2020, "homogeneous": True},
                "source": "values",
            },
            {"n_years": 3, "split_index": 1, "split_year": 2023, "source": "daily"},
            {
                "n_years": 10,
                "split_index": 5,
                "split_year": None,
                "before": {"first_year": None, "n": 5, "mean": 50.4, "median": 50.0},
                "after": {"last_year": None, "n": 5, "mean": 84.0, "median": 84.0},
                "mann_whitney": {"statistic": 0.0, "homogeneous": False},
                "kolmogorov_smirnov": {"statistic": 1.0, "homogeneous": False},
                "pettitt": {"change_point_index": 5, "homogeneous": True},
            },
            {
                "n_years": 5,
                "split_year": 2021,
                "source": "half_years",
                "hydrological_years": [2019, 2020, 2021, 2022, 2023],
            },
        ),
        function="statystyk.operations.series_homogeneity",
        options=(
            _ANNUAL_VALUES,
            _ANNUAL_DATES,
            Option(
                name="value_years",
                type="number_list",
                deprecated_names=("years",),
                description_pl=(
                    "Lata maksimów rocznych z `values`: liczby całkowite, ściśle "
                    "rosnące (mogą mieć luki), tyle samo co `values`; potrzebne do "
                    "`split_year`. Nie z `dates`."
                ),
                description=(
                    "Years of the annual maxima in `values`: whole numbers, strictly "
                    "increasing (gaps allowed), as many as `values`; needed for "
                    "`split_year`. Not with `dates`."
                ),
            ),
            replace(
                INPUT_FILE,
                description_pl=(
                    "Plik CSV (przecinek lub średnik, wiersz nagłówka) albo JSON z "
                    "szeregiem. Kolumny wskazują `value_column` oraz `date_column` "
                    f"albo `year_column`. {SERIES_DOCUMENT_PL}"
                ),
                description=(
                    "CSV file (comma or semicolon, header row) or JSON file with the "
                    "series. The columns are named by `value_column` and "
                    f"`date_column` or `year_column`. {SERIES_DOCUMENT}"
                ),
            ),
            VALUE_COLUMN,
            _ANNUAL_DATE_COLUMN,
            Option(
                name="year_column",
                type="string",
                description_pl=(
                    "Nazwa kolumny z latami maksimów rocznych w `input_file` (np. "
                    "`year`); potrzebna do `split_year`. Nie z `date_column`."
                ),
                description=(
                    "Name of the column with the years of the annual maxima in "
                    "`input_file` (e.g. `year`); needed for `split_year`. Not with "
                    "`date_column`."
                ),
            ),
            HALF_YEAR_FILE,
            HALF_YEARS,
            _HALF_YEAR_PARAMETER,
            Option(
                name="split_year",
                type="integer",
                description_pl=(
                    "Pierwszy rok drugiej części: maksima wcześniejszych lat tworzą "
                    "pierwszą część. Wymaga lat (`value_years`, `year_column` albo "
                    "dat); domyślnie pierwszą część tworzy pierwsza połowa wartości (n "
                    "// 2)."
                ),
                description=(
                    "First year of the second part: the annual maxima of earlier years "
                    "form the first part. Needs years (`value_years`, `year_column` or "
                    "dates); by default the first half of the values (n // 2) is the "
                    "first part."
                ),
            ),
            Option(
                name="alpha",
                type="number",
                description_pl=(
                    "Poziom istotności testów z przedziału otwartego (0, 1), np. 0,05."
                ),
                description=(
                    "Significance level of the tests, in the open interval (0, 1), "
                    "e.g. 0.05."
                ),
                default=0.05,
                exclusive_minimum=0,
                exclusive_maximum=1,
            ),
            *PERIOD_BOUNDS,
            MIN_YEAR_DAYS_OPTION,
            ATTRIBUTION,
        ),
        one_of=_ANNUAL_ONE_OF,
        examples=(
            {
                "input_file": _ANNUAL_MAXIMA,
                "value_column": "Qmax",
                "year_column": "year",
                "split_year": 2000,
            },
            {
                "input_file": _DAILY_FLOWS,
                "value_column": "Q",
                "date_column": "date",
            },
            {
                "values": [52.0, 48.0, 55.0, 50.0, 47.0, 81.0, 86.0, 79.0, 90.0, 84.0],
            },
            {"half_year_file": _STATION_HALF_YEARS, "parameter": "H"},
        ),
    ),
    Command(
        name="series harmonics",
        operation_id="statystyk_series_harmonics",
        summary_pl=(
            "Dopasuj harmoniki cyklu rocznego szeregu dobowego (średnia, amplituda, "
            "termin maksimum)"
        ),
        summary=(
            "Fit harmonics of the annual cycle of a daily series (mean, amplitude, "
            "day of maximum)"
        ),
        description_pl=(
            "Metoda najmniejszych kwadratów: średnia i 1–4 harmoniki o okresie "
            "365,25 d na dniu roku hydrologicznego (1 = 1 XI) dla całego okresu i "
            "każdego roku z co najmniej 300 wartościami: amplituda harmoniki, dzień "
            "jej pierwszego maksimum i udział w wariancji. Dni z danymi nie mogą "
            "mieć luki 365,25/(2·harmoniki) dni lub dłuższej, a wartości muszą się "
            "różnić. Do cyklu rocznego temperatury wody lub powietrza albo "
            "przepływu; średnie dobowe: `aggregate daily`."
        ),
        description=(
            "Least squares fit of the mean and 1–4 harmonics of period 365.25 d on "
            "the day of the hydrological year (1 = 1 Nov), over the period and each "
            "year of 300+ values: each harmonic's amplitude, day of its first maximum "
            "and share of the variance. Needs no gap of 365.25/(2·harmonics) days and "
            "values not all equal. For the annual cycle of water or air temperature "
            "or flow; daily means: `aggregate daily`."
        ),
        computation_version=2,
        result_schema="statystyk-series-harmonics/1",
        cardinality="bounded",
        rules=(
            "Give a daily series with dates.",
            "`phase_day` counts from 1 November; amplitudes are in the series' unit.",
        ),
        rules_pl=(
            "Podaj szereg dobowy z datami.",
            "`phase_day` liczy się od 1 listopada; amplitudy są w jednostce szeregu.",
        ),
        errors=_STATION_ERRORS,
        example_results=(
            {
                "n_harmonics": 2,
                "period_days": 365.25,
                "period_years": 5,
                "period": {
                    "mean": 9.61454,
                    "harmonics": [{"amplitude": 8.89921, "phase_day": 268.62}],
                    "r_squared": 0.991154,
                    "n_values": 1811,
                },
                "years": [
                    {
                        "year": 2019,
                        "mean": 9.55694,
                        "harmonics": [{"amplitude": 8.95614}],
                        "n_values": 365,
                    }
                ],
            },
        ),
        function="statystyk.operations.series_harmonics",
        options=(
            *DATED_OPTIONS,
            Option(
                name="harmonics",
                type="integer",
                description_pl=(
                    "Liczba harmonik cyklu rocznego, od 1 do 4 (2: roczna i półroczna)."
                ),
                description=(
                    "Number of harmonics of the annual cycle, 1 to 4 (2: the annual "
                    "and the half-year one)."
                ),
                default=2,
                minimum=1,
                maximum=4,
            ),
            YEARS,
            ATTRIBUTION,
        ),
        one_of=DATED_ONE_OF,
        examples=(
            {
                "input_file": _STATION_DAILY,
                "value_column": "T",
                "date_column": "date",
                "harmonics": 2,
            },
        ),
    ),
    Command(
        name="series seasonality",
        operation_id="statystyk_series_seasonality",
        summary_pl=(
            "Oblicz średni termin i koncentrację dat maksimów albo minimów rocznych"
        ),
        summary=(
            "Compute the mean date and concentration of the annual maxima or minima"
        ),
        description_pl=(
            "Daty maksimum (albo minimum) rocznego każdego roku "
            "hydrologicznego (XI–X) albo z pliku półroczy IMGW-PIB jako kąty na roku: "
            "średni termin, koncentracja r (0 rozproszone, 1 jeden dzień; Bayliss i "
            "Jones 1993, Burn 1997) i udziały półrocza zimowego (XI–IV) i letniego "
            "(V–X). Same wartości: `hydrolog stats characteristic`."
        ),
        description=(
            "Dates of the annual maximum (or minimum) of each hydrological "
            "year (Nov–Oct) or of IMGW-PIB's half-year file as angles on the year: "
            "their mean date, concentration r (0 spread, 1 one day; Bayliss and Jones "
            "1993, Burn 1997) and the shares of the winter (Nov–Apr) and summer "
            "(May–Oct) half-years. For the values use `hydrolog stats characteristic`."
        ),
        computation_version=4,
        result_schema="statystyk-series-seasonality/1",
        cardinality="bounded",
        rules=(
            "Give a daily series with dates or `half_year_file`.",
            "A daily series skips years with under `min_year_days` days.",
            "`mean_day` counts from 1 January.",
        ),
        rules_pl=(
            "Podaj szereg dobowy z datami albo `half_year_file`.",
            "Szereg dobowy pomija lata z mniej niż `min_year_days` dniami.",
            "`mean_day` liczy się od 1 stycznia.",
        ),
        errors=_STATION_ERRORS,
        example_results=(
            {
                "source": "daily",
                "statistic": "max",
                "period_years": 5,
                "years": [{"year": 2019, "value": 66.83, "date": "2019-05-22"}],
                "mean_day": 172.683,
                "mean_date": "06-22",
                "concentration": 0.608904,
                "winter_share": 0.2,
            },
            {
                "source": "half_years",
                "statistic": "min",
                "period_years": 5,
                "years": [{"year": 2019, "value": 0.54, "date": "2019-09-21"}],
                "mean_date": "09-21",
                "concentration": 0.959527,
            },
        ),
        function="statystyk.operations.series_seasonality",
        options=(
            *DATED_OPTIONS,
            HALF_YEAR_FILE,
            HALF_YEARS,
            Option(
                name="parameter",
                type="choice",
                description_pl=(
                    "Zmienna szeregu; wskazuje kolumny `half_year_file` albo "
                    "`half_years`."
                ),
                description=(
                    "The variable of the series; it picks the columns of "
                    "`half_year_file` or `half_years`."
                ),
                choices=("Q", "H", "T"),
                meanings={
                    "Q": "Discharge.",
                    "H": "Stage.",
                    "T": "Water temperature.",
                },
                meanings_pl={
                    "Q": "Przepływ.",
                    "H": "Stan wody.",
                    "T": "Temperatura wody.",
                },
                default="Q",
            ),
            Option(
                name="statistic",
                type="choice",
                description_pl="Ekstremum roczne, którego daty są badane.",
                description="The annual extreme whose dates are studied.",
                choices=("max", "min"),
                meanings={
                    "max": "Annual maxima (floods).",
                    "min": "Annual minima (low flows).",
                },
                meanings_pl={
                    "max": "Maksima roczne (wezbrania).",
                    "min": "Minima roczne (niżówki).",
                },
                default="max",
            ),
            YEARS,
            MIN_YEAR_DAYS_OPTION,
            ATTRIBUTION,
        ),
        one_of=(*DATED_ONE_OF, *HALF_YEAR_ONE_OF),
        examples=(
            {
                "input_file": _STATION_DAILY,
                "value_column": "Q",
                "date_column": "date",
            },
            {
                "half_year_file": _STATION_HALF_YEARS,
                "parameter": "Q",
                "statistic": "min",
            },
        ),
    ),
    Command(
        name="series threshold-events",
        operation_id="statystyk_series_threshold_events",
        summary_pl=(
            "Znajdź epizody i dni powyżej albo poniżej progu w szeregu dobowym"
        ),
        summary="Find the events and days above or below a threshold in a daily series",
        description_pl=(
            "Ciągi dni z wartością równą progowi `threshold` lub wyższą (albo niższą) "
            "z początkiem, końcem, czasem trwania i kulminacją oraz dni poza progiem w "
            "każdym roku hydrologicznym (XI–X). Do stanów ostrzegawczych i "
            "charakterystycznych; niedobory ciągów niżówkowych: `hydrolog stats "
            "low-flow-sequences`. Dzień "
            "bez danych kończy epizod, chyba że `max_gap_days` go łączy."
        ),
        description=(
            "Runs of days with a value at or above `threshold` (or below it) with "
            "start, end, duration and peak, and the days beyond the threshold in each "
            "hydrological year (Nov–Oct). Use for warning and characteristic levels; "
            "for low-flow deficits use `hydrolog stats low-flow-sequences`. A day "
            "without a value ends an event unless `max_gap_days` bridges it."
        ),
        computation_version=2,
        result_schema="statystyk-series-threshold-events/1",
        cardinality="bounded",
        rules=(
            "Give `threshold` in the unit of the series.",
            "`above` counts values >= threshold, `below` values < threshold.",
            "An event counts in the year in which it starts.",
        ),
        rules_pl=(
            "Podaj `threshold` w jednostce szeregu.",
            "`above` liczy wartości >= threshold, `below` wartości < threshold.",
            "Epizod liczy się w roku, w którym się zaczyna.",
        ),
        errors=_STATION_ERRORS,
        example_results=(
            {
                "threshold": 180.0,
                "direction": "above",
                "days_beyond": 24,
                "n_events": 8,
                "max_duration_days": 6,
                "events": [
                    {
                        "start_date": "2019-03-14",
                        "end_date": "2019-03-15",
                        "peak": 192.0,
                    }
                ],
                "years": [{"year": 2019, "days_beyond": 5, "n_events": 2}],
            },
            {
                "direction": "below",
                "first_year": 2021,
                "last_year": 2022,
                "days_beyond": 59,
                "n_events": 24,
                "max_duration_days": 15,
            },
        ),
        function="statystyk.operations.series_threshold_events",
        options=(
            *DATED_OPTIONS,
            Option(
                name="threshold",
                type="number",
                description_pl=(
                    "Próg w jednostce szeregu (np. stan [cm], Q [m³/s], T [°C])."
                ),
                description=(
                    "The threshold, in the unit of the series (H [cm], Q [m³/s], "
                    "T [°C])."
                ),
                required=True,
            ),
            Option(
                name="direction",
                type="choice",
                description_pl="Dni na progu lub powyżej albo poniżej progu.",
                description="Days at or above the threshold, or below it.",
                choices=("above", "below"),
                meanings={
                    "above": "A day with a value >= threshold is beyond it.",
                    "below": "A day with a value < threshold is beyond it.",
                },
                meanings_pl={
                    "above": "Dzień z wartością >= threshold jest poza progiem.",
                    "below": "Dzień z wartością < threshold jest poza progiem.",
                },
                default="above",
            ),
            Option(
                name="min_duration_days",
                type="integer",
                description_pl="Najkrótszy raportowany epizod w dobach, co najmniej 1.",
                description="Shortest event reported, in days, at least 1.",
                default=1,
                minimum=1,
                unit="d",
            ),
            Option(
                name="max_gap_days",
                type="integer",
                description_pl=(
                    "Epizody rozdzielone mniejszą liczbą dób (bez danych albo nie poza "
                    "progiem) łączą się w jeden; 0 nie łączy."
                ),
                description=(
                    "Events parted by fewer days (without a value or not beyond the "
                    "threshold) merge into one; 0 merges none."
                ),
                default=0,
                minimum=0,
                unit="d",
            ),
            YEARS,
            ATTRIBUTION,
        ),
        one_of=DATED_ONE_OF,
        examples=(
            {
                "input_file": _STATION_DAILY,
                "value_column": "H",
                "date_column": "date",
                "threshold": 180,
            },
            {
                "input_file": _STATION_DAILY,
                "value_column": "T",
                "date_column": "date",
                "threshold": 1.0,
                "direction": "below",
                "years": "2021-2022",
            },
        ),
    ),
    Command(
        name="series duration-curve",
        operation_id="statystyk_series_duration_curve",
        summary_pl=(
            "Oblicz krzywą czasu trwania szeregu dobowego z liczebnościami klas i "
            "klasą modalną"
        ),
        summary=(
            "Compute the duration curve of a daily series with class counts and the "
            "modal class"
        ),
        description_pl=(
            "Wartość osiągana lub przekraczana przez p % dni (pozycje Weibulla "
            "m/(n+1)) w okresie albo jednym miesiącu oraz dni każdej klasy (o równej "
            "szerokości albo logarytmicznej) z sumami „z wyższymi” i „z niższymi” i "
            "podziałem na miesiące hydrologiczne, a także mediana krzywych rocznych "
            "z przedziałami ufności (`intervals`). Strefy Rybczyńskiego: "
            "`hydrometrics water-level-zones`."
        ),
        description=(
            "The value equalled or exceeded on p % of the days (Weibull positions "
            "m/(n+1)) over the period or one month, and the days of each class (equal "
            "width or logarithmic) with the cumulative days including higher and "
            "lower, split by hydrological month, and the median annual curve with its "
            "`intervals`. For Rybczyński zones use `hydrometrics water-level-zones`."
        ),
        computation_version=2,
        result_schema="statystyk-series-duration-curve/1",
        cardinality="bounded",
        rules=(
            "Use `bin_width` 10 (cm) for H and `bin_method` log for Q.",
            "Classes run from the highest; check `notices` for "
            "`interval_not_computed`.",
        ),
        rules_pl=(
            "Użyj `bin_width` 10 (cm) dla H i `bin_method` log dla Q.",
            "Klasy idą od najwyższej; sprawdź `notices`: `interval_not_computed`.",
        ),
        errors=_STATION_ERRORS,
        example_results=(
            {
                "n_values": 1811,
                "median": 75.0,
                "exceedance_percents": [1.0, 5.0, 10.0],
                "values": [189.88, 115.4, 90.0],
                "modal_class": {"lower": 80.0, "upper": 90.0, "days": 529},
                "classes": [
                    {
                        "lower": 320.0,
                        "upper": 330.0,
                        "days": 1,
                        "days_with_higher": 1,
                        "days_with_lower": 1811,
                    }
                ],
            },
            {
                "month": 9,
                "n_values": 150,
                "bin_method": "log",
                "values": [1.335, 0.61, 0.58],
                "modal_class": {"lower": 0.54, "days": 60},
            },
            {
                "period_years": 15,
                "bin_method": "log",
                "intervals": [
                    {"confidence_level": 0.95, "ci_method": "order_statistics"},
                    {"confidence_level": 0.68, "ci_method": "order_statistics"},
                ],
            },
        ),
        function="statystyk.operations.series_duration_curve",
        options=(
            *DATED_OPTIONS,
            YEARS,
            Option(
                name="month",
                type="integer",
                description_pl=(
                    "Tylko dni tego miesiąca kalendarzowego (1–12, 11 = listopad); "
                    "domyślnie wszystkie dni."
                ),
                description=(
                    "Only the days of this calendar month (1–12, 11 = November); by "
                    "default every day."
                ),
                minimum=1,
                maximum=12,
            ),
            Option(
                name="exceedances_percent",
                deprecated_names=("exceedance_percents",),
                type="number_list",
                description_pl=(
                    "Procenty przekroczenia tabeli, każdy z przedziału (0, 100); "
                    "domyślnie 1, 5, 10, 30, 50, 70, 90, 95, 99."
                ),
                description=(
                    "Exceedance percentages of the table, each in (0, 100); default "
                    "1, 5, 10, 30, 50, 70, 90, 95, 99."
                ),
                default=(1.0, 5.0, 10.0, 30.0, 50.0, 70.0, 90.0, 95.0, 99.0),
                exclusive_minimum=0,
                exclusive_maximum=100,
                unit="%",
            ),
            Option(
                name="bin_method",
                type="choice",
                description_pl="Sposób podziału wartości na klasy.",
                description="How the values are divided into classes.",
                choices=("width", "log"),
                meanings={
                    "width": "Classes of `bin_width` from a multiple of it.",
                    "log": "`bin_count` logarithmic classes (for discharge).",
                },
                meanings_pl={
                    "width": "Klasy o szerokości `bin_width` od jej wielokrotności.",
                    "log": "`bin_count` klas logarytmicznych (dla przepływów).",
                },
                default="width",
            ),
            Option(
                name="bin_width",
                type="number",
                description_pl=(
                    "Tylko dla `bin_method` width: szerokość klasy w jednostce "
                    "szeregu, dodatnia; domyślnie 10 (np. 10 cm)."
                ),
                description=(
                    "Only for `bin_method` width: width of a class, in the unit of the "
                    "series, positive; default 10 (10 cm)."
                ),
                exclusive_minimum=0,
            ),
            Option(
                name="bin_count",
                type="integer",
                description_pl=(
                    "Tylko dla `bin_method` log: liczba klas logarytmicznych między "
                    "najmniejszą dodatnią a największą wartością, co najmniej 2; "
                    "domyślnie 40."
                ),
                description=(
                    "Only for `bin_method` log: number of logarithmic classes between "
                    "the smallest positive and the largest value, at least 2; default "
                    "40."
                ),
                minimum=2,
            ),
            replace(
                _CONFIDENCE_LEVEL,
                description_pl=(
                    "Poziom ufności przedziałów mediany krzywych rocznych "
                    "(`intervals`), z przedziału otwartego (0, 1), np. 0,95, albo "
                    "lista różnych poziomów, np. 0,95 i 0,68 (wyniki w tej kolejności)."
                ),
                description=(
                    "Confidence level of the `intervals` of the median annual curve, "
                    "in the open interval (0, 1), e.g. 0.95, or a list of distinct "
                    "levels, e.g. [0.95, 0.68] (results in that order)."
                ),
            ),
            ATTRIBUTION,
        ),
        one_of=DATED_ONE_OF,
        examples=(
            {
                "input_file": _STATION_DAILY,
                "value_column": "H",
                "date_column": "date",
                "bin_width": 10,
            },
            {
                "input_file": _STATION_DAILY,
                "value_column": "Q",
                "date_column": "date",
                "month": 9,
                "exceedances_percent": [50, 70, 90],
                "bin_method": "log",
                "bin_count": 20,
            },
            {
                "input_file": _DAILY_FLOWS_15Y,
                "value_column": "Q",
                "date_column": "date",
                "bin_method": "log",
                "confidence_level": [0.95, 0.68],
            },
        ),
    ),
    Command(
        name="series rose",
        operation_id="statystyk_series_rose",
        summary_pl="Policz różę kierunków: pary kierunku i wielkości w sektorach",
        summary="Count a direction rose: pairs of direction and magnitude by sector",
        description_pl=(
            "Udziały par (wiatr, prąd, fale) w równych sektorach kierunku (sektor 0 na "
            "północy) i klasach wielkości [b_k, b_k+1), ostatnia otwarta. Wielkość "
            "poniżej `calm` to cisza, liczona osobno bez względu na kierunek. Udziały "
            "są ułamkami wszystkich par z ciszami. Okres wybiera wywołujący."
        ),
        description=(
            "Shares of pairs (wind, current, waves) in equal direction sectors (sector "
            "0 on north) and magnitude classes [b_k, b_k+1), the last open. A "
            "magnitude below `calm` is a calm, counted apart whatever its direction. "
            "Shares are fractions of all pairs, calms included. The caller picks the "
            "period."
        ),
        computation_version=3,
        result_schema="statystyk-series-rose/1",
        cardinality="bounded",
        rules=(
            "Give `bounds` from the calm threshold (or 0) up.",
            "`convention`: `from` for wind and waves, `to` for currents.",
            "Directions in tens of degrees: 12, 18 or 36 `sectors`.",
            "Check `notices` for pairs left out.",
        ),
        rules_pl=(
            "Podaj `bounds` od progu ciszy (albo 0) w górę.",
            "`convention`: `from` dla wiatru i fal, `to` dla prądów.",
            "Kierunki co 10 stopni: 12, 18 albo 36 `sectors`.",
            "Sprawdź `notices`: pominięte pary.",
        ),
        errors=_STATION_ERRORS,
        example_results=(
            {
                "sectors": 16,
                "total": 94,
                "missing": 2,
                "calm_count": 3,
                "prevailing_sector": 10,
                "prevailing_direction": 225.0,
                "class_counts": [2, 22, 19, 25, 18, 5],
            },
            {
                "sectors": 8,
                "total": 71,
                "prevailing_direction": 270.0,
                "sector_counts": [0, 0, 0, 0, 0, 20, 35, 16],
            },
            {
                "convention": "to",
                "prevailing_direction": 0.0,
                "sector_shares": [0.25, 0.25, 0.125, 0.0, 0.25, 0.125, 0.0, 0.0],
            },
        ),
        function="statystyk.operations.series_rose",
        options=(
            *_DIRECTION_OPTIONS,
            Option(
                name="bounds",
                type="number_list",
                required=True,
                description_pl=(
                    "Dolne granice klas wielkości, ściśle rosnące, co najmniej 0 (np. "
                    "skala Beauforta w m/s albo co 0,5 m wysokości fali); klasa k to "
                    "[b_k, b_k+1), ostatnia jest otwarta. Wielkość, która nie jest "
                    "ciszą, musi sięgać pierwszej granicy."
                ),
                description=(
                    "Lower bounds of the magnitude classes, strictly increasing, at "
                    "least 0 (e.g. the Beaufort scale in m/s, or 0.5 m steps of wave "
                    "height); class k is [b_k, b_k+1), the last one is open. A "
                    "magnitude that is not a calm must reach the first bound."
                ),
            ),
            Option(
                name="sectors",
                type="integer",
                description_pl=(
                    "Liczba równych sektorów kierunku, od 4 do 360, np. 8, 16 albo 36; "
                    "sektor 0 jest wyśrodkowany na północy."
                ),
                description=(
                    "Number of equal direction sectors, 4 to 360, e.g. 8, 16 or 36; "
                    "sector 0 is centred on north."
                ),
                default=16,
                minimum=4,
                maximum=360,
            ),
            Option(
                name="calm",
                type="number",
                description_pl=(
                    "Próg ciszy: wielkość poniżej niego to cisza, liczona osobno bez "
                    "względu na kierunek (np. 0,5 m/s dla wiatru); domyślnie brak "
                    "ciszy."
                ),
                description=(
                    "Calm threshold: a magnitude below it is a calm, counted apart "
                    "whatever its direction (e.g. 0.5 m/s for the wind); by default "
                    "there are no calms."
                ),
                minimum=0,
            ),
            _CONVENTION,
            ATTRIBUTION,
        ),
        one_of=(
            ("directions_deg", "magnitudes"),
            ("input_file", "direction_column", "magnitude_column"),
        ),
        examples=(
            {
                "input_file": _WIND_HOURLY,
                "direction_column": "wind_direction",
                "magnitude_column": "wind_speed",
                "bounds": [0.5, 2.0, 4.0, 6.0, 8.0, 10.0],
                "calm": 0.5,
            },
            {
                "input_file": _WAVES_HOURLY,
                "direction_column": "VMDR",
                "magnitude_column": "VHM0",
                "sectors": 8,
                "bounds": [0.0, 0.5, 1.0, 1.5, 2.0],
            },
            {
                "directions_deg": _CURRENT_DIRECTIONS,
                "magnitudes": _CURRENT_SPEEDS,
                "sectors": 8,
                "bounds": [0.0, 0.1, 0.2, 0.3],
                "convention": "to",
            },
        ),
    ),
    Command(
        name="series mean-vector",
        operation_id="statystyk_series_mean_vector",
        summary_pl="Oblicz wektor średni kierunków z wielkościami i jego stałość",
        summary="Compute the mean vector of directions and its steadiness",
        description_pl=(
            "Średnie składowe wektorów, kierunek i długość wektora wypadkowego, "
            "średnia wielkość i stałość (persystencja): 1, gdy wektory wskazują jeden "
            "kierunek, 0, gdy się znoszą (EPA 2000). Bez `magnitudes` wektory są "
            "jednostkowe. Kierunek wypadkowy jest w konwencji kierunków."
        ),
        description=(
            "The vectors' mean components, the direction and length of the resultant, "
            "the mean magnitude and the steadiness (persistence): 1 when the vectors "
            "point one way, 0 when they cancel (EPA 2000). Without `magnitudes` they "
            "are unit vectors. The resultant direction is in the directions' "
            "convention."
        ),
        computation_version=3,
        result_schema="statystyk-series-mean-vector/1",
        rules=(
            "Read `resultant_direction` with `steadiness`: near 0 it says little.",
            "`calm` as in `series rose`: a calm without a direction is a zero vector.",
            "Check `notices` for pairs left out.",
        ),
        rules_pl=(
            "Czytaj `resultant_direction` ze `steadiness`: blisko 0 mówi niewiele.",
            "`calm` jak w `series rose`: cisza bez kierunku to wektor zerowy.",
            "Sprawdź `notices`: pominięte pary.",
        ),
        errors=_STATION_ERRORS,
        example_results=(
            {
                "resultant_direction": 243.580477,
                "resultant_magnitude": 4.72696,
                "mean_magnitude": 5.80957,
                "steadiness": 0.813651,
                "count": 94,
                "calm_count": 3,
                "calms_without_direction": 2,
                "missing": 2,
            },
            {
                "unit_vectors": True,
                "resultant_direction": 245.840031,
                "steadiness": 0.799712,
                "count": 93,
            },
            {
                "convention": "to",
                "resultant_direction": 111.718231,
                "mean_magnitude": 0.21,
                "steadiness": 0.117111,
            },
        ),
        function="statystyk.operations.series_mean_vector",
        options=(
            *_DIRECTION_OPTIONS,
            Option(
                name="calm",
                type="number",
                description_pl=(
                    "Próg ciszy, jak w `series rose`: wielkość poniżej niego to cisza. "
                    "Cisza bez kierunku (pusta komórka albo kod) wchodzi jako wektor "
                    "zerowy; domyślnie ciszą jest tylko wielkość 0. Nie bez wielkości."
                ),
                description=(
                    "Calm threshold, as in `series rose`: a magnitude below it is a "
                    "calm. A calm without a direction (an empty cell or a code) counts "
                    "as a zero vector; by default only a magnitude of 0 is a calm. Not "
                    "without magnitudes."
                ),
                minimum=0,
            ),
            _CONVENTION,
            ATTRIBUTION,
        ),
        one_of=(("directions_deg",), ("input_file", "direction_column")),
        examples=(
            {
                "input_file": _WIND_HOURLY,
                "direction_column": "wind_direction",
                "magnitude_column": "wind_speed",
                "calm": 0.5,
            },
            {"input_file": _WIND_HOURLY, "direction_column": "wind_direction"},
            {
                "directions_deg": _CURRENT_DIRECTIONS,
                "magnitudes": _CURRENT_SPEEDS,
                "convention": "to",
            },
        ),
    ),
    Command(
        name="series joint-frequency",
        operation_id="statystyk_series_joint_frequency",
        summary_pl="Policz łączną tablicę częstości dwóch wielkości w klasach",
        summary="Count the joint frequency table of two magnitudes by class",
        description_pl=(
            "Pary w klasach pierwszej (wiersze) i drugiej wielkości (kolumny), ich "
            "udziały i sumy brzegowe: tablica rozrzutu, np. wysokości fali Hm0 i "
            "okresu szczytowego Tp (WMO-No. 702, 9.3.3). Klasy [b_k, b_k+1), ostatnia "
            "otwarta."
        ),
        description=(
            "Pairs in the classes of the first (rows) and the second magnitude "
            "(columns), their shares and the margins: the scatter table, e.g. of the "
            "wave height Hm0 and the peak period Tp (WMO-No. 702, 9.3.3). Classes "
            "[b_k, b_k+1), the last open."
        ),
        computation_version=2,
        result_schema="statystyk-series-joint-frequency/1",
        cardinality="bounded",
        rules=(
            "Start each list of bounds at 0 or at the smallest value.",
            "Check `notices` for pairs left out.",
        ),
        rules_pl=(
            "Zacznij każdą listę granic od 0 albo od najmniejszej wartości.",
            "Sprawdź `notices`: pominięte pary.",
        ),
        errors=_STATION_ERRORS,
        example_results=(
            {
                "total": 70,
                "missing": 2,
                "x_counts": [11, 12, 21, 19, 7, 0],
                "y_counts": [0, 3, 48, 19, 0],
            },
            {"counts": [[1, 0], [1, 2]], "x_shares": [0.25, 0.75], "total": 4},
        ),
        function="statystyk.operations.series_joint_frequency",
        options=(
            Option(
                name="x_values",
                type="number_list",
                description_pl=(
                    "Pierwsza wielkość (wiersze tablicy), np. wysokości fali Hm0 [m]; "
                    "tyle samo co `y_values`. Długie szeregi podawaj w pliku."
                ),
                description=(
                    "The first magnitude (the table's rows), e.g. wave heights Hm0 "
                    "[m]; as many as `y_values`. Give long series in a file."
                ),
            ),
            Option(
                name="y_values",
                type="number_list",
                description_pl=(
                    "Druga wielkość (kolumny tablicy), np. okresy szczytowe Tp [s], "
                    "po jednej dla każdej z `x_values`."
                ),
                description=(
                    "The second magnitude (the table's columns), e.g. peak periods Tp "
                    "[s], one per `x_values`."
                ),
            ),
            replace(
                INPUT_FILE,
                description_pl=(
                    "Plik CSV (przecinek lub średnik, wiersz nagłówka) albo JSON z obu "
                    "wielkościami w wierszach, np. eksport boi z Obserwatora. Kolumny "
                    "wskazują `x_column` i `y_column`."
                ),
                description=(
                    "CSV file (comma or semicolon, header row) or JSON file with both "
                    "magnitudes per row, e.g. a buoy's export from Obserwator. The "
                    "columns are named by `x_column` and `y_column`."
                ),
            ),
            Option(
                name="x_column",
                type="string",
                description_pl="Nazwa kolumny pierwszej wielkości w `input_file`.",
                description="Column of the first magnitude in `input_file`.",
            ),
            Option(
                name="y_column",
                type="string",
                description_pl="Nazwa kolumny drugiej wielkości w `input_file`.",
                description="Column of the second magnitude in `input_file`.",
            ),
            Option(
                name="x_bounds",
                type="number_list",
                required=True,
                description_pl=(
                    "Dolne granice klas pierwszej wielkości, ściśle rosnące, co "
                    "najmniej 0; ostatnia klasa jest otwarta."
                ),
                description=(
                    "Lower bounds of the classes of the first magnitude, strictly "
                    "increasing, at least 0; the last class is open."
                ),
            ),
            Option(
                name="y_bounds",
                type="number_list",
                required=True,
                description_pl=(
                    "Dolne granice klas drugiej wielkości, ściśle rosnące, co najmniej "
                    "0; ostatnia klasa jest otwarta."
                ),
                description=(
                    "Lower bounds of the classes of the second magnitude, strictly "
                    "increasing, at least 0; the last class is open."
                ),
            ),
            ATTRIBUTION,
        ),
        one_of=(("x_values", "y_values"), ("input_file", "x_column", "y_column")),
        examples=(
            {
                "input_file": _WAVES_HOURLY,
                "x_column": "VHM0",
                "y_column": "VTPK",
                "x_bounds": [0.0, 0.5, 1.0, 1.5, 2.0, 2.5],
                "y_bounds": [0.0, 2.0, 4.0, 6.0, 8.0],
            },
            {
                "x_values": [0.2, 0.7, 1.4, 0.6],
                "y_values": [3.0, 5.5, 6.0, 4.0],
                "x_bounds": [0.0, 0.5],
                "y_bounds": [0.0, 5.0],
            },
        ),
    ),
)
