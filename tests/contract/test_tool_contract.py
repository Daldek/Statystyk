"""Szkarpawa's contract suite on Statystyk (Nogat ERR-3, AGI-5.13, AGI-6.6, AGI-7.1).

The errors of the command line, the MCP server and the OpenAPI document against the
catalog, and the library: every public name, what importing the package loads and a
consumer under ``mypy --strict``.
"""

from szkarpawa.testing.contract import ToolContract

from statystyk.tool import TOOL


class TestStatystyk(ToolContract):
    tool = TOOL
    consumer = """
import numpy as np
from szkarpawa import OperationOutput, Tool

import statystyk

tool: Tool = statystyk.TOOL
positions: statystyk.EmpiricalFrequency = statystyk.compute_plotting_positions(
    [10.0, 12.0, 9.0]
)
output: OperationOutput = statystyk.series_frequency(
    values=[10.0, 12.0, 9.0], distribution="gev"
)
starts, ends = statystyk.threshold_runs(np.array([True, False]), min_duration_days=2)
levels: tuple[float, ...] = statystyk.confidence_levels([0.9, 0.95])
direction: float | None = statystyk.mean_vector(
    [0.0, 90.0], convention="to"
).resultant_direction
"""
