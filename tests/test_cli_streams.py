import json
import os
import pickle
import subprocess
import sys

import pytest

from moneyparse import AmbiguousCurrencyError, AmbiguousSeparatorError


@pytest.mark.parametrize(
    "error", [AmbiguousCurrencyError("$", ("USD", "CAD")), AmbiguousSeparatorError("sample", ",")]
)
def test_ambiguity_error_round_trip(error: ValueError) -> None:
    restored = pickle.loads(pickle.dumps(error))
    assert type(restored) is type(error)
    assert restored.args == error.args
    assert vars(restored) == vars(error)


def _find(data: bytes, *options: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        [sys.executable, "-m", "moneyparse", "find", *options],
        input=data,
        capture_output=True,
        env={**os.environ, "PYTHONPATH": "src"},
        timeout=10,
        check=False,
    )


def test_stdin_offsets_count_crlf_tab_and_form_feed() -> None:
    data = b"tag\r\n\t\fEUR 1.25"
    result = _find(data, "--json")
    assert result.returncode == 0
    [match] = json.loads(result.stdout)
    assert (match["start"], match["end"]) == (7, 15)
    assert match["text"] == "EUR 1.25"


@pytest.mark.parametrize(
    ("data", "options", "reason"),
    [
        (b"secret_\xff", (), b"not valid UTF-8"),
        (b"secret_" + b"x" * 1_000_000, (), b"exceeds 1,000,000 characters"),
        (b"", ("--secret_123",), b"invalid arguments"),
    ],
    ids=["invalid-encoding", "oversize", "invalid-arguments"],
)
def test_stdin_errors_are_bounded_and_do_not_echo_input(
    data: bytes, options: tuple[str, ...], reason: bytes
) -> None:
    result = _find(data, *options)
    assert result.returncode == 1
    assert not result.stdout
    assert reason in result.stderr
    assert b"secret_" not in result.stderr
    assert len(result.stderr) < 400
