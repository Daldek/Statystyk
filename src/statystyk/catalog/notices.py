"""The registry of Statystyk's notices: every code its commands put in an envelope.

Every notice of a ``statystyk-result/1`` envelope has a code of :data:`NOTICES` with
its level, its English template and the keys of its ``details``, so a client words each
notice by its code and falls back to the English ``message``:

* an operation builds its notices with :func:`notice`;
* a warning of the statistics (a subclass of :class:`szkarpawa.SzkarpawaWarning`,
  :mod:`statystyk._warnings`) caught by :func:`szkarpawa.capture_warnings` becomes a
  notice of its class's code, whose spec the class gives
  (:func:`szkarpawa.warning_spec`).

The registry starts with Szkarpawa's own codes (:data:`szkarpawa.FRAMEWORK_NOTICES`:
the ranges of the formulas, ``deprecated``, the REST server's, the warnings of other
libraries), then the codes of the operations, then those of the warnings.
"""

from __future__ import annotations

from typing import Any, Final

from szkarpawa import (
    FRAMEWORK_NOTICES,
    Notice,
    NoticeRegistry,
    NoticeSpec,
    warning_spec,
)

from statystyk._warnings import STATYSTYK_WARNINGS

__all__ = ["NOTICES", "notice"]

_SPECS: Final[tuple[NoticeSpec, ...]] = (
    NoticeSpec(
        "missing_values_removed",
        "warning",
        "{missing} of {total} values are missing (NaN) and were removed before the "
        "analysis",
        ("missing", "total", "first_date"),
        template_pl=(
            "Brakuje {missing} z {total} wartości (NaN); usunięto je przed analizą"
        ),
    ),
    NoticeSpec(
        "several_values_a_year",
        "warning",
        "The file has {rows} rows of {years} year(s) by its column {column}, which no "
        "option names: each value was taken as an annual maximum. With `date_column` "
        "the maxima are taken from the years of a daily series",
        ("column", "rows", "years"),
        template_pl=(
            "Plik ma {rows} wierszy z tylu lat: {years} (kolumna {column}, której nie "
            "wskazuje żadna opcja), a każdą wartość przyjęto jako maksimum roczne. "
            "Maksima szeregu dobowego są wybierane z lat, gdy podano `date_column`"
        ),
    ),
    NoticeSpec(
        "rows_not_in_time_order",
        "warning",
        "Row {row} of the file is earlier than the one before by its column {column}, "
        "which no option names: the values were taken in the order of the rows, so the "
        "direction of a trend and the place of a change may be wrong",
        ("column", "row"),
        template_pl=(
            "Wiersz {row} pliku jest wcześniejszy od poprzedniego (kolumna {column}, "
            "której nie wskazuje żadna opcja), a wartości wzięto w kolejności wierszy: "
            "kierunek trendu i miejsce zmiany mogą być błędne"
        ),
    ),
    NoticeSpec(
        "single_value_month",
        "warning",
        "Month(s) {months} hold a single value: their standard deviation, coefficient "
        "of variation, skewness and confidence interval are undefined (null)",
        ("months",),
        template_pl=(
            "Miesiące {months} mają po jednej wartości: ich odchylenie standardowe, "
            "współczynnik zmienności, skośność i przedział ufności są nieokreślone "
            "(null)"
        ),
    ),
    NoticeSpec(
        "single_year_month",
        "warning",
        "Month(s) {months} hold values of a single year: the confidence interval of "
        "their mean, built on the means of the month in separate years, is undefined "
        "(null)",
        ("months",),
        template_pl=(
            "Miesiące {months} mają wartości z jednego roku: przedział ufności ich "
            "średniej, liczony ze średnich miesiąca w kolejnych latach, jest "
            "nieokreślony (null)"
        ),
    ),
    NoticeSpec(
        "short_months_left_out",
        "warning",
        "The confidence interval of the mean of month(s) {months} leaves out "
        "{left_out} month(s) of single years that lack 11 or more days, or 5 or more "
        "in a row (WMO-No. 1203, 4.4.1); with fewer than two years left it is "
        "undefined (null). The other statistics count every value",
        ("months", "left_out", "without_interval"),
        template_pl=(
            "Przedział ufności średniej miesięcy {months} pomija miesiące pojedynczych "
            "lat ({left_out}), w których brakuje co najmniej 11 dni albo 5 kolejnych "
            "(WMO-No. 1203, 4.4.1); gdy zostaje mniej niż dwa lata, jest nieokreślony "
            "(null). Pozostałe statystyki liczą każdą wartość"
        ),
    ),
    NoticeSpec(
        "homogeneity_rejected",
        "warning",
        "Homogeneity of the series rejected at alpha = {alpha:g} by: {tests}",
        ("tests", "alpha"),
        template_pl=(
            "Jednorodność szeregu odrzucona przy alpha = {alpha:g} przez testy: {tests}"
        ),
    ),
    NoticeSpec(
        "pettitt_cannot_reject",
        "warning",
        "Pettitt's test cannot reject homogeneity of {values} values at alpha = "
        "{alpha:g}, whatever they are: its smallest p-value for so short a series is "
        "{smallest_p_value:.3g}",
        ("values", "smallest_p_value", "alpha"),
        template_pl=(
            "Test Pettitta nie może odrzucić jednorodności {values} wartości przy "
            "alpha = {alpha:g}, jakiekolwiek by były: najmniejsza wartość p tak "
            "krótkiego szeregu to {smallest_p_value:.3g}"
        ),
    ),
    NoticeSpec(
        "serial_correlation",
        "warning",
        "Neighbouring values are correlated beyond the change the test looks for "
        "(lag-1 correlation {lag_one_correlation:.2f}, limit for independent values "
        "{upper_limit:.2f}), or the series holds a change of another shape. The test "
        "takes the values as independent; correlated ones are rejected too often: at "
        "alpha = 0.05, in simulated series of 30 to 60 values without any change, "
        "about 10 % at a correlation of 0.2, 20 % at 0.4 and 30 to 40 % at 0.6",
        ("lag_one_correlation", "upper_limit", "values"),
        template_pl=(
            "Sąsiednie wartości są skorelowane silniej, niż tłumaczy to szukana zmiana "
            "(korelacja o przesunięciu 1: {lag_one_correlation:.2f}, granica dla "
            "wartości niezależnych: {upper_limit:.2f}), albo szereg ma zmianę o innym "
            "kształcie. Test zakłada wartości niezależne, a skorelowane odrzuca zbyt "
            "często: przy alpha = 0,05 w symulowanych szeregach 30–60 wartości bez "
            "żadnej zmiany około 10 % przy korelacji 0,2, 20 % przy 0,4 i 30–40 % przy "
            "0,6"
        ),
    ),
    NoticeSpec(
        "directions_in_tens",
        "warning",
        "Every direction is a multiple of 10 degrees, and the {sectors} sectors hold "
        "{fewest} to {most} of these directions each: the sectors with more of them, "
        "and the prevailing direction, are favoured. Sectors whose width is a multiple "
        "of 10 degrees (12, 18 or 36 of them) have no such bias",
        ("sectors", "most", "fewest"),
        template_pl=(
            "Każdy kierunek jest wielokrotnością 10 stopni, a {sectors} sektorów "
            "mieści od {fewest} do {most} takich kierunków: sektory, które mają ich "
            "więcej, i kierunek przeważający są uprzywilejowane. Sektory o szerokości "
            "podzielnej przez 10 stopni (12, 18 albo 36 sektorów) nie mają tego błędu"
        ),
    ),
    NoticeSpec(
        "short_reference_period",
        "info",
        "The reference period {first_year}-{last_year} has {years} year(s) with "
        "values; at least {minimum} years are recommended",
        ("years", "first_year", "last_year", "minimum"),
        template_pl=(
            "Okres {first_year}–{last_year} ma wartości w tylu latach: {years}; zaleca "
            "się co najmniej {minimum}"
        ),
    ),
    NoticeSpec(
        "short_years_left_out",
        "info",
        "{count} hydrological year(s) of the period have fewer than {minimum} days "
        "with a value to use and no values of their own: {years}",
        ("count", "minimum", "years"),
        template_pl=(
            "Lata hydrologiczne okresu, w których mniej niż {minimum} dni ma wartość "
            "({count}), nie mają własnych wartości: {years}"
        ),
    ),
    NoticeSpec(
        "record_cuts_years",
        "warning",
        "The record has values from {first_date} to {last_date}, only a part of the "
        "hydrological year(s) {years} (1 November - 31 October), which have no annual "
        "values: the means, medians and fits over the years leave them out",
        ("years", "first_date", "last_date"),
        template_pl=(
            "Zapis ma wartości od {first_date} do {last_date}, a więc tylko część lat "
            "hydrologicznych {years} (1 listopada – 31 października); nie mają one "
            "wartości rocznych i nie wchodzą do średnich, median ani dopasowań"
        ),
    ),
    NoticeSpec(
        "years_with_one_half_left_out",
        "info",
        "{count} hydrological year(s) of the period have the {statistic}imum of one "
        "half-year only (winter, November to April, or summer, May to October) and no "
        "annual value: {years}",
        ("count", "statistic", "years"),
        template_pl=(
            "Lata hydrologiczne okresu ze skrajną wartością ({statistic}) tylko "
            "jednego półrocza (zima: listopad–kwiecień, lato: maj–październik) nie "
            "mają wartości rocznej ({count}): {years}"
        ),
    ),
    NoticeSpec(
        "years_with_missing_days",
        "warning",
        "{count} of the {total} hydrological years used have days without a value "
        "(the fewest days with one: {fewest_days}); their annual values are included "
        "and may be milder than the true ones: {years}",
        ("count", "total", "years", "days_with_data", "fewest_days"),
        template_pl=(
            "{count} z {total} użytych lat hydrologicznych ma dni bez wartości "
            "(najmniej dni z wartością: {fewest_days}); ich wartości roczne są "
            "uwzględnione, a mogą być łagodniejsze od prawdziwych: {years}"
        ),
    ),
    NoticeSpec(
        "extreme_left_out",
        "warning",
        "Hydrological year(s) left out have a more extreme {statistic}imum than every "
        "year used: {years}, {values} on {dates}. The annual values and what is fitted "
        "to them do not know it; a lower `min_year_days` takes in a year of a daily "
        "series with too few days",
        ("statistic", "years", "values", "dates", "days_with_data"),
        template_pl=(
            "Pominięte lata hydrologiczne mają wartość ({statistic}) skrajniejszą niż "
            "każdy użyty rok: {years}, {values} w dniach {dates}. Wartości roczne i "
            "dopasowania jej nie uwzględniają; mniejsze `min_year_days` włącza rok "
            "szeregu dobowego, w którym brakuje dni"
        ),
    ),
    NoticeSpec(
        "years_without_fit",
        "info",
        "{count} hydrological year(s) of the period have the days with a value a fit "
        "needs but no fit of {harmonics} harmonic(s) of their own: their values are "
        "all equal or leave a gap of {max_gap_days} days or more: {years}",
        ("count", "harmonics", "max_gap_days", "years"),
        template_pl=(
            "Lata hydrologiczne okresu ({count}) mają dość dni z wartością, ale nie "
            "mają własnego dopasowania {harmonics} harmonik: ich wartości są równe "
            "albo mają przerwę {max_gap_days} dni lub dłuższą: {years}"
        ),
    ),
    NoticeSpec(
        "undated_extremes",
        "warning",
        "{count} annual extreme(s) have no date in the half-year file and were left "
        "out: {years}",
        ("count", "years"),
        template_pl=(
            "Roczne wartości skrajne bez daty w pliku półroczy ({count}) pominięto: "
            "{years}"
        ),
    ),
    *(warning_spec(warning) for warning in STATYSTYK_WARNINGS),
)

NOTICES: Final[NoticeRegistry] = FRAMEWORK_NOTICES.extended(_SPECS)
"""Every notice code of Statystyk and its spec (read-only), the framework's first."""


def notice(code: str, /, **details: Any) -> Notice:
    """Build a notice of a registered code from its details.

    Parameters
    ----------
    code : str
        A code of :data:`NOTICES` that is not ``own_text``.
    **details : Any
        Exactly the detail keys of the code (``NOTICES[code].details``); a value may
        be ``None``.

    Returns
    -------
    Notice
        The level of the code, its message (the template filled with the details)
        and the details in the order of the registry (``None`` when the code has
        none).

    Raises
    ------
    ValueError
        If the code is not in :data:`NOTICES`, carries the text of its emitter
        (``own_text``), or the details are not exactly its keys.

    Examples
    --------
    >>> item = notice("single_value_month", months=[2])
    >>> item.code, item.to_dict()["details"]
    ('single_value_month', {'months': [2]})
    """
    return NOTICES.notice(code, **details)
