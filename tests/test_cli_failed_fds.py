import os
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    "args", [("--help",), ("--version",), ("--ver",), ("--vers",), ("parse", "EUR 1.25"), ("find",)]
)
@pytest.mark.parametrize("unbuffered", [False, True])
def test_closed_stdout_reader_uses_status_one(args: tuple[str, ...], unbuffered: bool) -> None:
    reader, writer = os.pipe()
    os.close(reader)
    with os.fdopen(writer, "wb") as stream:
        result = subprocess.run(
            [sys.executable, *(["-u"] if unbuffered else []), "-m", "moneyparse", *args],
            stdout=stream,
            stderr=subprocess.PIPE,
            input=b"EUR 1.25",
            env={**os.environ, "PYTHONPATH": "src"},
            check=False,
            timeout=10,
        )
    assert result.returncode == 1
    assert result.stderr == b""


@pytest.mark.skipif(not Path("/dev/full").exists(), reason="requires /dev/full")
def test_stdout_full_uses_status_one() -> None:
    with Path("/dev/full").open("wb") as stream:
        result = subprocess.run(
            [sys.executable, "-m", "moneyparse", "--help"],
            stdout=stream,
            stderr=subprocess.PIPE,
            env={**os.environ, "PYTHONPATH": "src"},
            check=False,
            timeout=10,
        )
    assert result.returncode == 1
    assert result.stderr == b""


@pytest.mark.parametrize(
    ("replacement", "args", "diagnostic"),
    [
        ("stdin", ("find",), b"standard input is unavailable"),
        ("stderr", ("parse", "unparseable"), b""),
        ("stdout", ("--help",), b""),
        ("stdout", ("--version",), b""),
        ("stdout", ("--ver",), b""),
        ("stdout", ("--vers",), b""),
    ],
)
def test_missing_stream_does_not_fall_back_to_another(
    replacement: str, args: tuple[str, ...], diagnostic: bytes
) -> None:
    script = (
        f"import sys; sys.{replacement} = None; "
        "from moneyparse._cli import entrypoint; sys.exit(entrypoint())"
    )
    result = subprocess.run(
        [sys.executable, "-c", script, *args],
        capture_output=True,
        env={**os.environ, "PYTHONPATH": "src"},
        check=False,
        timeout=10,
    )
    assert result.returncode == 1
    assert result.stdout == b""
    if diagnostic:
        assert diagnostic in result.stderr
        assert b"Traceback" not in result.stderr
    else:
        assert result.stderr == b""


@pytest.mark.parametrize("unbuffered", [False, True])
def test_closed_stderr_reader_does_not_send_diagnostic_to_stdout(unbuffered: bool) -> None:
    reader, writer = os.pipe()
    os.close(reader)
    with os.fdopen(writer, "wb") as stream:
        result = subprocess.run(
            [sys.executable, *(["-u"] if unbuffered else []), "-m", "moneyparse", "parse", "nope"],
            stdout=subprocess.PIPE,
            stderr=stream,
            env={**os.environ, "PYTHONPATH": "src"},
            check=False,
            timeout=10,
        )
    assert result.returncode == 1
    assert result.stdout == b""


@pytest.mark.skipif(os.name == "nt", reason="requires POSIX descriptor inheritance")
def test_truly_closed_stdin_uses_a_bounded_diagnostic() -> None:
    script = (
        "import os, sys; os.close(0); "
        "os.execl(sys.executable, sys.executable, '-m', 'moneyparse', 'find')"
    )
    result = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        env={**os.environ, "PYTHONPATH": "src"},
        check=False,
        timeout=10,
    )
    assert result.returncode == 1
    assert result.stdout == b""
    assert b"standard input" in result.stderr
    assert b"Traceback" not in result.stderr


def test_direct_main_preserves_caller_stream_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    import io

    from moneyparse._cli import main

    def text_io(data: bytes = b"") -> io.TextIOWrapper:
        return io.TextIOWrapper(io.BytesIO(data), encoding="ascii", newline="")

    streams = (text_io(b"x\r\nEUR 1.25"), text_io(), text_io())
    for name, stream in zip(("stdin", "stdout", "stderr"), streams, strict=True):
        monkeypatch.setattr(sys, name, stream)
    assert main(["find", "--json"]) == 0
    assert all(stream.encoding == "ascii" and not stream.closed for stream in streams)


@pytest.mark.parametrize("option", ["--version", "--ver", "--vers"])
def test_version_and_abbreviations_write_only_to_stdout(option: str) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "moneyparse", option],
        capture_output=True,
        env={**os.environ, "PYTHONPATH": "src"},
        check=False,
        timeout=10,
    )
    assert result.returncode == 0
    assert result.stdout.splitlines() == [b"moneyparse 1.0.0"]
    assert result.stderr == b""


def test_empty_find_does_not_require_stdout() -> None:
    script = (
        "import sys; sys.stdout = None; "
        "from moneyparse._cli import entrypoint; sys.exit(entrypoint())"
    )
    result = subprocess.run(
        [sys.executable, "-c", script, "find"],
        input=b"no amount here",
        capture_output=True,
        env={**os.environ, "PYTHONPATH": "src"},
        check=False,
        timeout=10,
    )
    assert (result.returncode, result.stdout, result.stderr) == (0, b"", b"")
