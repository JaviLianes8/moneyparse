"""Standard stream handling for the installed command."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable
from io import TextIOWrapper
from typing import NoReturn, Protocol, TextIO


class _Writable(Protocol):
    def write(self, text: str, /) -> object: ...


class Parser(argparse.ArgumentParser):
    """Argument parser whose usage errors exit with 1, like every other error."""

    def error(self, message: str) -> NoReturn:
        if sys.stderr is not None:
            self.print_usage(sys.stderr)
            self.exit(1, f"{self.prog}: error: invalid arguments (see --help)\n")
        self.exit(1)

    def _print_message(self, message: str | None, file: _Writable | None = None) -> None:
        target = sys.stderr if file is None else file
        if message and target is not None:
            target.write(message)

    def print_help(self, file: _Writable | None = None) -> None:
        if file is None and sys.stdout is None:
            raise OSError("standard output is unavailable")
        super().print_help(file)


class VersionAction(argparse.Action):
    """Report the version on stdout, never falling back to argparse's stderr."""

    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: object,
        option_string: str | None = None,
    ) -> None:
        if sys.stdout is None:
            raise OSError("standard output is unavailable")
        print(self.const, file=sys.stdout)
        parser.exit()


def _discard_failed_output(stream: TextIO) -> None:
    # CPython retries a failed buffered flush at shutdown and otherwise exits 120.
    # This runs only for a failing stream owned by the command-line process.
    try:
        fd = stream.fileno()
        with open(os.devnull, "wb", buffering=0) as sink:
            os.dup2(sink.fileno(), fd)
        stream.flush()
    except (OSError, ValueError):
        pass


def _finish_stream(stream: TextIO | None) -> bool:
    if stream is None:
        return True
    try:
        stream.flush()
    except (OSError, ValueError):
        _discard_failed_output(stream)
        return False
    return True


def run_command(main: Callable[[], int]) -> int:
    """Configure process-owned streams and preserve the CLI status during shutdown."""
    status = 1
    try:
        if isinstance(sys.stdin, TextIOWrapper):
            sys.stdin.reconfigure(encoding="utf-8", errors="strict", newline="")
        for stream in (sys.stdout, sys.stderr):
            if isinstance(stream, TextIOWrapper):
                stream.reconfigure(encoding="utf-8")
        status = main()
    except SystemExit as exc:
        status = int(exc.code is not None and exc.code != 0)
    except (OSError, ValueError):
        status = 1
    stdout_ok = _finish_stream(sys.stdout)
    stderr_ok = _finish_stream(sys.stderr)
    return status if stdout_ok and stderr_ok else 1
