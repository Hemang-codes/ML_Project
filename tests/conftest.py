import os
import sys

import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)


@pytest.fixture(scope="session", autouse=True)
def _build_fixtures():
    from make_fixtures import CVS, OUT, build
    os.makedirs(OUT, exist_ok=True)
    for name, spec in CVS.items():
        build(name, spec)


@pytest.fixture(scope="session")
def cv():
    """cv('01_Riya_Sharma') -> (extracted_text, parsed, analysis)"""
    from analyzer import analyze
    from resume_parser import extract_text, parse_resume
    cache = {}

    def load(name):
        if name not in cache:
            path = os.path.join(HERE, "fixtures", name + ".pdf")
            text = extract_text(open(path, "rb").read(), path)
            cache[name] = (text, parse_resume(text), analyze(text))
        return cache[name]
    return load
