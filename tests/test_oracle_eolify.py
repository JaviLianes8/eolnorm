"""Compare the ASCII set with eolify 0.1.7 on LF and CRLF text and streams."""

from __future__ import annotations

import json
import os
import random
import subprocess
import sys

import pytest

from eolnorm import Normalizer, Style, normalize

PIECES = ["a", "\N{EURO SIGN}", " ", "\r\n", "\n", "\r", "\r\r\n", "\n\r", "\x85", "\x0c"]
STYLES: list[Style] = ["lf", "crlf"]

# The ABI3 wheel is unavailable on free-threaded Python. The same oracle can run on a
# separate interpreter without changing the interpreter running eolnorm.
_PROGRAM = """
import importlib.metadata, io, json, sys
import eolify

assert importlib.metadata.version("eolify") == "0.1.7"
style, operation = sys.argv[1:]
mode = getattr(eolify.Mode, style.upper())
samples = json.load(sys.stdin)
if operation == "text":
    out = [eolify.normalize_text(text, mode) for text in samples]
else:
    out = []
    for sample in samples:
        target = io.BytesIO()
        eolify.normalize_stream(io.BytesIO(bytes.fromhex(sample)), target, mode)
        out.append(target.getvalue().hex())
json.dump(out, sys.stdout)
"""


def reference(style: Style, operation: str, inputs: list[str]) -> list[str]:
    python = os.environ.get("EOLNORM_ORACLE_PYTHON")
    if python is None:
        pytest.importorskip("eolify")
        python = sys.executable
    reference = subprocess.run(
        [python, "-I", "-c", _PROGRAM, style, operation],
        input=json.dumps(inputs).encode("ascii"),
        capture_output=True,
        check=True,
        timeout=120,
    )
    decoded = json.loads(reference.stdout)
    assert isinstance(decoded, list) and all(isinstance(item, str) for item in decoded)
    return list(decoded)


@pytest.mark.parametrize("style", STYLES)
def test_text_agrees_with_eolify(style: Style) -> None:
    rng = random.Random(style)
    samples = [
        "".join(rng.choice(PIECES) for _ in range(rng.randrange(0, 30))) for _ in range(5000)
    ]
    for text, output in zip(samples, reference(style, "text", samples), strict=True):
        assert normalize(text, style) == output, repr(text)


@pytest.mark.parametrize("style", STYLES)
def test_streams_agree_with_eolify(style: Style) -> None:
    rng = random.Random(style + "stream")
    samples, outputs = [], []
    for _ in range(1000):
        data = bytes(rng.choices(b"a\r\n\xff", k=rng.randrange(0, 40)))
        stream, out, start = Normalizer(style), b"", 0
        while start < len(data):
            end = start + rng.randrange(1, 6)
            out += stream.feed(data[start:end])
            start = end
        samples.append(data.hex())
        outputs.append((out + stream.feed(b"", final=True)).hex())
    for sample, output, expected in zip(
        samples, outputs, reference(style, "stream", samples), strict=True
    ):
        assert output == expected, sample
