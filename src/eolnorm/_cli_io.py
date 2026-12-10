"""Command line plumbing: output that survives a reader leaving early, bounded messages."""

from __future__ import annotations

import argparse
import contextlib
import errno
import os
import re
import sys
from typing import TYPE_CHECKING, NoReturn

if TYPE_CHECKING:
    from _typeshed import SupportsWrite

# Each part of a message on standard error (a path, an argument, an error text) is cut
# here, so a huge one is never echoed back whole. Report lines on standard output name
# each path in full: they are the tool's data.
MESSAGE_LIMIT = 300

# C0 and C1 controls, DEL and the Unicode line and paragraph separators: a name holding one
# could move the cursor, retitle the terminal or start a line of its own.
_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")


def cut(text: str) -> str:
    return text if len(text) <= MESSAGE_LIMIT else text[:MESSAGE_LIMIT] + "..."


def printable(text: str) -> str:
    """``text`` with every control character written as its Python escape, such as ``\\x1b``."""
    return _CONTROL.sub(lambda found: found.group().encode("unicode_escape").decode(), text)


def reason(error: BaseException) -> str:
    """The words for ``error`` in a message: the system's own for an operating system error."""
    if isinstance(error, OSError) and error.strerror:
        return cut(printable(str(error.strerror)))
    return cut(printable(str(error)))


def _reader_left(error: BaseException) -> bool:
    # A closed pipe is EPIPE on POSIX and often EINVAL on Windows; a stream object that
    # was closed raises ValueError.
    return isinstance(error, ValueError) or getattr(error, "errno", None) in (
        errno.EPIPE,
        errno.EINVAL,
    )


def _silence(stream: object) -> None:
    # Point the descriptor at the null device: Python flushes the standard streams at
    # exit, and a failed flush there would print a warning and exit 120.
    try:
        fd = stream.fileno()  # type: ignore[attr-defined]
        null = os.open(os.devnull, os.O_WRONLY)
    except (AttributeError, OSError, ValueError):
        return
    if null != fd:  # a closed descriptor is reused by open(): then it is the null device
        os.dup2(null, fd)
        os.close(null)


class Output:
    """Standard output and error for one run of the tool.

    A reader that goes away (``eolnorm ... | head``) only silences the stream: the work
    goes on and the exit status is the one the work earned. Any other failure to write
    standard output is reported on standard error and makes the run exit 2.
    """

    def __init__(self) -> None:
        self.failed = False
        self._silenced: set[str] = set()
        for stream in (sys.stdout, sys.stderr):
            # A path the console cannot encode must not turn a finished fix into a failure.
            with contextlib.suppress(AttributeError, OSError, ValueError):
                stream.reconfigure(errors="backslashreplace")  # type: ignore[union-attr]

    def message(self, text: str, *, error: bool = False) -> None:
        self._write("stderr" if error else "stdout", text)

    def line(self, text: str) -> None:
        self._write("stdout", text + "\n")

    def note(self, text: str) -> None:
        self._write("stderr", text + "\n")

    def data(self, data: bytes) -> None:
        """Write raw bytes to standard output, after any text written before."""
        stream = sys.stdout
        if "stdout" in self._silenced:
            return
        try:
            stream.flush()
            stream.buffer.write(data)
            stream.buffer.flush()
        except (AttributeError, OSError, ValueError) as error:
            self._lost("stdout", stream, error)

    def finish(self, code: int) -> int:
        """Flush both streams; return 2 if standard output failed, else ``code``."""
        for name in ("stdout", "stderr"):
            self._write(name, "")
        return 2 if self.failed else code

    def _write(self, name: str, text: str) -> None:
        stream = getattr(sys, name)
        if name in self._silenced or (stream is None and not text):
            return
        try:
            if stream is None:  # the descriptor was closed before the run started
                raise OSError(errno.EBADF, "it is closed")
            if text:
                stream.write(text)
            stream.flush()
        except (AttributeError, OSError, ValueError) as error:
            self._lost(name, stream, error)

    def _lost(self, name: str, stream: object, error: BaseException) -> None:
        self._silenced.add(name)
        _silence(stream)
        if name == "stdout" and not _reader_left(error):
            self.failed = True
            self.note(f"eolnorm: cannot write standard output: {reason(error)}")


class Parser(argparse.ArgumentParser):
    """An argument parser that shares the tool's output and fixed diagnostics."""

    def __init__(self, output: Output, *, prog: str, description: str) -> None:
        self._output = output
        super().__init__(prog=prog, description=description)

    def _print_message(self, message: str | None, file: SupportsWrite[str] | None = None) -> None:
        if not message:
            return
        if file is sys.stdout:
            self._output.message(message)
        elif file is sys.stderr or file is None:
            self._output.message(message, error=True)
        else:
            super()._print_message(message, file)

    def _get_formatter(self) -> argparse.HelpFormatter:
        if sys.version_info >= (3, 14):
            # The default color probe calls isatty() before Output can handle a closed reader.
            return argparse.HelpFormatter(self.prog, color=False)
        return super()._get_formatter()

    def error(self, message: str) -> NoReturn:
        fixed = {
            "unknown text encoding",
            "--check needs --to",
            "--keep-lone-cr needs --to",
            "- filters standard input and needs --to, alone, without --check",
            "the following arguments are required: PATH",
            "argument --encoding: expected one argument",
        }
        if message.startswith("argument --to:"):
            message = "argument --to: choose lf, crlf, cr"
        elif message.startswith("argument --breaks:"):
            message = "argument --breaks: choose ascii, unicode, splitlines"
        elif message not in fixed:
            message = "invalid arguments; use --help"
        self._output.message(self.format_usage(), error=True)
        self._output.note(f"{self.prog}: error: {message}")
        raise SystemExit(2)
