"""The reference corpus guards each command's computation_version (Nogat CMP-2.9).

``tests/reference/<group>/<verb>.json`` holds the recorded cases of every command:
its catalog examples, which are the inputs that Hydrolog 0.12.0's corpus has for the
same command (``hydrolog stats <old name>``), and cases of its branches (half-year
inputs, periods, fit methods, errors). A result that changes under an unchanged
``computation_version`` fails here and names the command; record again only after
raising the version, or in the bounded case of a dependency update::

    python -m szkarpawa.testing.corpus record --tool statystyk.tool:TOOL \\
        --directory tests/reference
"""

from pathlib import Path

from szkarpawa.testing import corpus

from statystyk.tool import TOOL

REFERENCE = Path(__file__).resolve().parents[1] / "reference"


def test_the_reference_corpus_holds():
    corpus.assert_corpus(TOOL, REFERENCE)
