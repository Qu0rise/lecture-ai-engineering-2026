import json

from app import tools


def test_make_quiz_out_of_range():
    for n in (0, -1, 14, 99):
        msg = tools.make_quiz(n)
        assert f"第{n}回はありません" in msg
        assert "1〜13" in msg


def test_make_quiz_in_range_without_terms():
    have = {e["lecture"] for e in tools.load_glossary()}
    missing = [n for n in range(1, 14) if n not in have]
    if missing:
        assert "範囲内" in tools.make_quiz(missing[0])


def test_make_quiz_returns_question_and_answer():
    n = min(e["lecture"] for e in tools.load_glossary())
    quiz = json.loads(tools.make_quiz(n))
    assert set(quiz) == {"question", "answer"}
