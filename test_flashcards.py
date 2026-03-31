import pytest
import os
from main import Flashcard, Deck

@pytest.fixture(autouse=True)
def cleanup():
    yield
    if os.path.exists("flashcards.json"):
        os.remove("flashcards.json")

def test_flashcard_creation():
    c = Flashcard("Q?", "A!", "python")
    assert c.question == "Q?"
    assert c.times_seen == 0

def test_record_correct():
    c = Flashcard("Q?", "A!")
    c.record_answer(True)
    assert c.times_seen == 1
    assert c.times_correct == 1
    assert c.accuracy == 100.0

def test_record_incorrect():
    c = Flashcard("Q?", "A!")
    c.record_answer(False)
    assert c.accuracy == 0.0

def test_accuracy_mixed():
    c = Flashcard("Q?", "A!")
    c.record_answer(True)
    c.record_answer(False)
    assert c.accuracy == pytest.approx(50.0)

def test_needs_review_new_card():
    c = Flashcard("Q?", "A!")
    assert c.needs_review is True

def test_needs_review_high_accuracy():
    c = Flashcard("Q?", "A!")
    for _ in range(5): c.record_answer(True)
    assert c.needs_review is False

def test_deck_add():
    d = Deck()
    d.add("Q?", "A!", "test")
    assert len(d.cards) == 1

def test_deck_delete():
    d = Deck()
    d.add("Q?", "A!")
    d.delete(0)
    assert len(d.cards) == 0

def test_deck_delete_invalid():
    d = Deck()
    with pytest.raises(IndexError):
        d.delete(99)

def test_deck_by_topic():
    d = Deck()
    d.add("Q1?", "A1!", "python")
    d.add("Q2?", "A2!", "math")
    assert len(d.by_topic("python")) == 1
