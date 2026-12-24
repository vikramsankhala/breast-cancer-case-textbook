import json
from pathlib import Path

import pytest

from mondaylist.assistant import Answer, ask, grounded
from mondaylist.rag import Library, chunk_markdown, recall_at_k

BOOK = Path(__file__).parents[1] / "docs" / "case_notes.md"
GOLDEN = [
    ("What does censored mean?", "Censoring"),
    ("How many patients progressed?", "The data"),
    ("Why is the trial half of the score hard?", "Domain shift"),
    ("When is the final submission deadline?", "Dates"),
    ("How is the C-index worked out?", "The score"),
    ("Can I use a scan from day 120?", "Leakage"),
]


class FakeModel:
    """Returns prepared replies, so tests are fast, free and repeatable."""

    def __init__(self, *replies):
        self.replies, self.prompts = list(replies), []

    def complete(self, system, user):
        self.prompts.append(user)
        return self.replies.pop(0)


@pytest.fixture(scope="module")
def library():
    return Library(chunk_markdown(BOOK.read_text()))


def test_retrieval_gate(library):
    assert recall_at_k(library, GOLDEN, k=3) >= 0.8


def test_answer_with_a_real_citation_is_accepted(library):
    found = library.search("What does censored mean?")[0]
    reply = json.dumps(
        {"answer": "Follow-up stopped before progression.", "citations": [found.id]}
    )
    answer = ask(FakeModel(reply), library, "What does censored mean?")
    assert answer.citations == [found.id] and grounded(answer, library) >= 0.6


@pytest.mark.parametrize(
    "bad",
    [
        "not json",
        '{"answer": "Sure!", "citations": ["c999"]}',
        '{"answer": "Sure!", "citations": []}',
    ],
)
def test_unsupported_answers_are_refused(library, bad):
    assert ask(FakeModel(bad, bad), library, "Anything").answer == "I do not know"


def test_made_up_answer_scores_low(library):
    lie = Answer(answer="Ribociclib cures everyone within 12 weeks", citations=["c001"])
    assert grounded(lie, library) < 0.6
