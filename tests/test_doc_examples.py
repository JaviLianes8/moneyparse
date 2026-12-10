import inspect
import re
from decimal import Decimal
from pathlib import Path

import pytest

import moneyparse


@pytest.mark.parametrize("filename", ["README.md", "GUIDE.md"])
def test_python_examples(filename: str) -> None:
    text = (Path(__file__).resolve().parents[1] / filename).read_text(encoding="utf-8")
    scope = {name: getattr(moneyparse, name) for name in moneyparse.__all__}
    scope["Decimal"] = Decimal
    count = 0
    for block in re.findall(r"```python\n(.*?)\n```", text, re.S):
        decl = re.fullmatch(r"(\w+)\((.+)\) -> [\w\[\]]+", block, re.S)
        if decl:
            name, params = decl.groups()
            declared = [p.strip().split("=")[0] for p in params.split(",") if p.strip() != "*"]
            assert declared == list(inspect.signature(scope[name]).parameters)
        else:
            exec(compile(block, filename, "exec"), scope)
            count += 1
    assert count > 0
