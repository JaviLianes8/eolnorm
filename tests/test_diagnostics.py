"""Validation errors do not reproduce the caller's values or custom type names."""

from __future__ import annotations

import errno
import io
import sys
from pathlib import Path
from typing import cast

import pytest

from eolnorm import Breaks, Normalizer, Style, counts, normalize, scan_file
from eolnorm._cli import main

_MARKER = "synthetic-private-marker"


@pytest.mark.parametrize("size", [1, 2000])
def test_style_boundary_and_codec_values_are_not_echoed(tmp_path: Path, size: int) -> None:
    marker = _MARKER * size
    with pytest.raises(ValueError, match=r"^unknown style: choose lf, crlf, cr$"):
        normalize("x", cast(Style, marker))
    with pytest.raises(
        ValueError, match=r"^unknown boundary set: choose ascii, unicode, splitlines$"
    ):
        Normalizer(breaks=cast(Breaks, marker))
    with pytest.raises(ValueError, match=r"^unknown text encoding$"):
        scan_file(tmp_path / "not-read.txt", encoding=marker)


def test_user_defined_type_names_are_not_echoed() -> None:
    custom = type(_MARKER, (), {})()
    with pytest.raises(TypeError, match=r"^expected str or bytes, got object$"):
        counts(cast(str, custom))


@pytest.mark.parametrize(
    "arguments",
    [
        ["--to", _MARKER, "x"],
        ["--breaks", _MARKER, "x"],
        ["--encoding", _MARKER, "x"],
        ["x", "--" + _MARKER],
        ["--version=" + _MARKER],
    ],
)
def test_cli_argument_errors_do_not_echo_the_value(
    arguments: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as caught:
        main(arguments)
    assert caught.value.code == 2
    streams = capsys.readouterr()
    assert not streams.out
    assert "eolnorm: error: " in streams.err
    assert _MARKER not in streams.err


def test_filesystem_errors_keep_the_standard_path(tmp_path: Path) -> None:
    requested = tmp_path / "known-file.txt"
    with pytest.raises(FileNotFoundError) as caught:
        scan_file(requested)
    assert caught.value.filename == str(requested)
    assert requested.name in str(caught.value)


def test_cli_help_does_not_add_terminal_color(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("PYTHON_COLORS", "1")
    with pytest.raises(SystemExit) as caught:
        main(["--help"])
    result = capsys.readouterr()
    assert caught.value.code == 0 and not result.err
    assert "--keep-lone-cr" in result.out and "\x1b" not in result.out


@pytest.mark.parametrize("option", ["--help", "--version"])
def test_info_on_a_closed_output_is_quiet(
    option: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    closed = io.StringIO()
    closed.close()
    monkeypatch.setattr(sys, "stdout", closed)
    with pytest.raises(SystemExit) as caught:
        main([option])
    assert caught.value.code == 0
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize("option", ["--help", "--version"])
def test_another_info_write_failure_reports_exit_two(
    option: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    class Failing(io.StringIO):
        def write(self, text: str) -> int:
            raise OSError(errno.EIO, "output lost")

    monkeypatch.setattr(sys, "stdout", Failing())
    with pytest.raises(SystemExit) as caught:
        main([option])
    assert caught.value.code == 2
    assert capsys.readouterr().err == "eolnorm: cannot write standard output: output lost\n"


def test_usage_when_standard_error_is_closed_keeps_status(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    closed = io.StringIO()
    closed.close()
    monkeypatch.setattr(sys, "stderr", closed)
    with pytest.raises(SystemExit) as caught:
        main(["--to", _MARKER, "x"])
    assert caught.value.code == 2
    assert capsys.readouterr().out == ""
