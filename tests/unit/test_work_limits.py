"""A few values of a call must not keep a server busy for hours or fill its memory.

Each limit is at least five times the largest use known. The tests pin both sides, what
a client of the server is refused and what still runs, and that the command line and
Python have no such limit: there the computer is the caller's own.
"""

import datetime as dt

import pytest

pytest.importorskip("starlette")

from starlette.testclient import TestClient  # noqa: E402
from szkarpawa.server import create_app  # noqa: E402

from statystyk.tool import TOOL  # noqa: E402


def days(count, first="1900-01-01"):
    start = dt.date.fromisoformat(first)
    return [(start + dt.timedelta(i)).isoformat() for i in range(count)]


def varied(count):
    """Return values of 1 to 100 that repeat late and follow no trend."""
    return [1.0 + (i * 7919 % 9901) / 100 for i in range(count)]


CENTURY = {"values": varied(36_500), "dates": days(36_500)}
FAR = {"values": [1.0, 2.0], "dates": ["0001-01-01", "9999-12-30"]}
STEPS = [0.001 * i for i in range(1, 401)]
WIND = {"directions_deg": [10.0, 200.0], "magnitudes": [0.5, 1.0]}
PAIRS = {"x_values": [1.0, 2.0], "y_values": [1.0, 2.0]}

UNLIMITED = (
    "series frequency",
    {
        "values": varied(60),
        "return_periods_years": [2.0 + i for i in range(1_001)],
    },
    "return_periods_years",
)
REFUSED = [
    ("series duration-curve", {**CENTURY, "bin_width": 1e-7}, "bin_width"),
    (
        "series duration-curve",
        {**CENTURY, "bin_method": "log", "bin_count": 10**9},
        "bin_count",
    ),
    ("series frequency", {"values": varied(5_001)}, "values"),
    UNLIMITED,
    ("series trend", {"values": varied(5_001)}, "values"),
    ("series rose", {**WIND, "sectors": 360, "bounds": STEPS}, "bounds"),
    (
        "series joint-frequency",
        {**PAIRS, "x_bounds": STEPS, "y_bounds": STEPS},
        "x_bounds",
    ),
    ("series threshold-events", {**FAR, "threshold": 1.0}, "dates"),
]
LARGE = [
    # a century of daily levels in classes of a centimetre
    ("series duration-curve", {**CENTURY, "bin_width": 0.01}),
    ("series threshold-events", {**CENTURY, "threshold": 50.0}),
    ("series frequency", {"values": varied(500)}),
    ("series trend", {"values": varied(1_000)}),
    ("series rose", {**WIND, "sectors": 36, "bounds": STEPS[:100]}),
]


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    """A client of the tool's server, whose runs its worker process computes."""
    app = create_app(TOOL, workers=1, request_limit=10_000)
    with TestClient(app, base_url="http://localhost") as made:
        yield made


def post(client, command, options):
    """Return the answer of the server to a call."""
    return client.post(f"/api/v1/{command.replace(' ', '/')}", json=options)


@pytest.mark.parametrize(("command", "options", "option"), REFUSED)
def test_a_client_that_asks_for_too_much_work_is_refused(
    client, command, options, option
):
    answer = post(client, command, options)

    details = answer.json()["details"]
    assert answer.status_code == 400
    assert (details["option"], details["reason"]) == (option, "too_much_work")
    assert details["count"] > details["maximum"]


@pytest.mark.parametrize(("command", "options"), LARGE)
def test_the_largest_realistic_call_still_runs(client, command, options):
    answer = post(client, command, options)

    assert (answer.status_code, answer.json()["status"]) == (200, "ok")


def test_on_the_own_computer_there_is_no_limit():
    command, options, _ = UNLIMITED

    assert TOOL.run_command(command, options).to_dict()["status"] == "ok"
