"""The Polish texts of Statystyk's own errors, by ``details.reason`` (Nogat AGI-9.2).

The command line shows them to a person; the error document stays in English. The
reasons of the options, the files and the tables are Szkarpawa's.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Final

__all__ = ["ERROR_TEXTS_PL"]

ERROR_TEXTS_PL: Final[Mapping[str, Sequence[tuple[str, str]]]] = {
    "too_few_values": (
        (
            "Za mało wartości: {count}, a potrzeba co najmniej {minimum}",
            "Podaj dłuższy szereg",
        ),
    ),
    "calculation_error": (
        (
            "Za mało wartości: {count}, a potrzeba co najmniej {minimum}",
            "Podaj dłuższy szereg",
        ),
        (
            "Wszystkie wartości szeregu ({n_values}) są puste",
            "Sprawdź kolumnę wartości",
        ),
        (
            "Statystyki miesięczne wymagają wartości w każdym miesiącu roku; brak ich "
            "w miesiącach: {missing_months}",
            "Podaj szereg obejmujący co najmniej jeden pełny rok",
        ),
    ),
    "constant_values": (("Wszystkie wartości są równe: nie ma czego badać", ""),),
    "no_complete_years": (
        (
            "Żaden rok hydrologiczny nie ma dość dni z wartością",
            "Zmniejsz --min-year-days albo podaj dłuższy szereg",
        ),
    ),
    "no_dated_extremes": (
        (
            "Półrocza nie mają w tym okresie rocznej wartości skrajnej z datą",
            "Rok potrzebuje obu półroczy i kolumny z datą",
        ),
    ),
    "no_values_in_month": (("W wybranym miesiącu nie ma wartości", ""),),
    "duplicate_level": (
        ("Opcja {flag}: poziom ufności {value} podano dwa razy", "Podaj go raz"),
    ),
    "not_increasing": (("Opcja {flag}: wartości mają rosnąć", ""),),
    "years_not_increasing": (
        (
            "Plik {path}, wiersz {row}: rok {value} nie jest późniejszy od "
            "poprzedniego",
            "Lata mają rosnąć i nie mogą się powtarzać",
        ),
        (
            "Opcja {flag}, pozycja {row}: rok {value} nie jest późniejszy od "
            "poprzedniego",
            "Lata mają rosnąć i nie mogą się powtarzać",
        ),
    ),
    "bad_year": (
        (
            "Plik {path}, wiersz {row}, kolumna {column}: {value} to nie jest rok",
            "Rok to liczba całkowita",
        ),
    ),
    "negative": (
        ("Opcja {flag}, element {index} (licząc od 0): {value} jest ujemne", ""),
    ),
    "below_first_bound": (
        (
            "Opcja {flag}, element {index} (licząc od 0): {value} leży poniżej "
            "pierwszej granicy klas",
            "Zacznij granice od 0 albo od najmniejszej wartości",
        ),
    ),
    "annual_series": (
        (
            "Plik {path} ma wartości roczne, a komenda potrzebuje dobowych z datami",
            "Przekaż wartości dobowe stacji",
        ),
    ),
    "annual_minima": (
        (
            "Plik {path} ma minima roczne, a komenda dopasowuje rozkłady do maksimów",
            "Przekaż maksima roczne; niżówki: hydrolog stats low-flow",
        ),
    ),
    "unit_mismatch": (
        (
            "Kolumna {column} pliku {path} jest w jednostce {unit}, a komenda "
            "potrzebuje stopni",
            "Podaj kierunki w stopniach i popraw jednostkę w nazwie kolumny",
        ),
    ),
    "thousands_separator": (
        (
            "Plik {path}, kolumna {column}: liczby mają i kropki, i przecinki, więc "
            "{value} w wierszu {row} może mieć separator tysięcy",
            "Zapisz liczby bez separatora tysięcy",
        ),
    ),
    "handoff_payload": (("Przekazanie {path} nie niesie szeregu, lecz {value}", ""),),
    "precondition_failed": (
        (
            "Metoda {formula} nie stosuje się do tych danych: nie spełniają warunku "
            "{constraint}",
            "Wybierz inną metodę albo inne dane",
        ),
    ),
    "not_converged": (
        (
            "Szukanie parametrów ({formula}) nie zbiegło się w {runs} próbach",
            "Wybierz inną metodę dopasowania",
        ),
    ),
    "wrong_type": (("Plik {path}: pole {field} szeregu ma zły typ", ""),),
    "invalid_value": (
        ("Plik {path}: niedozwolona wartość pola {field} szeregu: {value}", ""),
    ),
    "unknown_field": (("Plik {path}: nieznane pola szeregu: {fields}", ""),),
    "missing_field": (("Plik {path}: brakuje pól szeregu: {fields}", ""),),
    "ragged_columns": (("Plik {path}: kolumny mają różne długości", ""),),
    "shape": (("Plik {path} nie ma układu, który Statystyk czyta", ""),),
    "bad_period": (
        (
            "Plik {path}, wiersz {row}, kolumna {column}: {value} to nie jest winter, "
            "summer ani annual",
            "",
        ),
    ),
    "duplicate_period": (
        ("Plik {path}, wiersz {row}: wartości {value} występują dwa razy", ""),
    ),
}
"""Statystyk's wordings; a reason that is not here is shown in English."""
