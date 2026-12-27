"""The command line keeps the convention of the ecosystem (Nogat AGI §3, AGI-3.21).

The checks are Nogat's reference module, ``szkarpawa.nogat_cli``, which runs the program
as a user does.
"""

import sys
from pathlib import Path

import pytest
from szkarpawa.nogat_cli import CHECKS, OldName, Program, problems

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
VALUES = ("--values", "3,4.5,4,6.2")
DAILY = (
    *("--input-file", str(FIXTURES / "daily_flows_3y.csv")),
    *("--value-column", "Q", "--date-column", "date"),
)
PROGRAM = Program(
    tool="statystyk",
    argv=(sys.executable, "-m", "statystyk.cli"),
    call=("series", "trend", *VALUES, "--alpha", "0.05"),
    single=("--alpha", "0.05"),
    missing_file=("series", "trend", "--input-file", "none.csv", "--value-column", "Q"),
    write=("commands", "guide", "--format", "llms", "--output", "llms.txt"),
    old_names=(
        OldName(
            ("series", "homogeneity", *DAILY, "--first-year", "2021"),
            "--first-year",
            "--years",
            ("series", "homogeneity", *DAILY, "--years", "2021-"),
        ),
        OldName(
            ("series", "homogeneity", *DAILY, "--last-year", "2024"),
            "--last-year",
            "--years",
            ("series", "homogeneity", *DAILY, "--years", "-2024"),
        ),
    ),
    waits={"box": "no command takes a box"},
)


@pytest.mark.parametrize("check", CHECKS)
def test_the_program_keeps_the_convention(check):
    if check in PROGRAM.waits:
        pytest.skip(PROGRAM.waits[check])
    assert problems(PROGRAM, check) == []
