import json, pathlib
import pytest
from backend.story_parser import parse_story

CASES = json.loads((pathlib.Path(__file__).parent / "parser_cases.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("text,want,absent", CASES)
def test_plain_sentences(text, want, absent):
    got = parse_story(text)
    assert {k: got.get(k) for k in want} == want
    assert not set(absent) & set(got)
