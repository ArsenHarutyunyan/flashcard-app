"""
Project 4: Flashcard Study App
Topics: OOP, recursion (quiz logic), JSON, spaced repetition idea
Day 4-5
"""
import json
import os
import random
from datetime import datetime

SAVE_FILE = "flashcards.json"


class Flashcard:
    def __init__(self, question: str, answer: str, topic: str = "general"):
        self.question = question
        self.answer = answer
        self.topic = topic
        self.times_seen: int = 0
        self.times_correct: int = 0
        self.created_at: str = datetime.now().strftime("%Y-%m-%d")

    @property
    def accuracy(self) -> float:
        if self.times_seen == 0:
            return 0.0
        return self.times_correct / self.times_seen * 100

    @property
    def needs_review(self) -> bool:
        """Cards with low accuracy or never seen need review most."""
        return self.times_seen == 0 or self.accuracy < 70

    def record_answer(self, correct: bool):
        self.times_seen += 1
        if correct:
            self.times_correct += 1

    def to_dict(self) -> dict:
        return {
            "question": self.question, "answer": self.answer,
            "topic": self.topic, "times_seen": self.times_seen,
            "times_correct": self.times_correct, "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Flashcard":
        c = cls(data["question"], data["answer"], data.get("topic", "general"))
        c.times_seen = data.get("times_seen", 0)
        c.times_correct = data.get("times_correct", 0)
        c.created_at = data.get("created_at", "")
        return c

    def __str__(self) -> str:
        acc = f"{self.accuracy:.0f}%" if self.times_seen > 0 else "new"
        return f"[{self.topic}] {self.question[:40]:<40}  accuracy: {acc}"


class Deck:
    def __init__(self):
        self.cards: list[Flashcard] = []
        self.load()

    def add(self, question: str, answer: str, topic: str = "general") -> Flashcard:
        card = Flashcard(question, answer, topic)
        self.cards.append(card)
        self.save()
        return card

    def delete(self, index: int) -> Flashcard:
        if not (0 <= index < len(self.cards)):
            raise IndexError(f"Card #{index + 1} does not exist.")
        card = self.cards.pop(index)
        self.save()
        return card

    def topics(self) -> list[str]:
        return sorted(set(c.topic for c in self.cards))

    def by_topic(self, topic: str) -> list[Flashcard]:
        return [c for c in self.cards if c.topic == topic]

    def review_queue(self) -> list[Flashcard]:
        """Cards that need review first (never seen or low accuracy)."""
        weak = [c for c in self.cards if c.needs_review]
        strong = [c for c in self.cards if not c.needs_review]
        random.shuffle(weak)
        random.shuffle(strong)
        return weak + strong

    # ── Recursive quiz ────────────────────────
    def quiz(self, cards: list[Flashcard], score: int = 0, total: int = 0) -> tuple[int, int]:
        """
        Recursively go through flashcards one by one.
        Base case: no cards left → return score.
        """
        if not cards:
            return score, total

        card = cards[0]
        remaining = cards[1:]

        print(f"\n  ❓ {card.question}")
        input("     (Press Enter to reveal answer...)")
        print(f"  💡 {card.answer}")

        response = input("  Did you get it right? (y/n): ").strip().lower()
        correct = response == "y"
        card.record_answer(correct)
        self.save()

        new_score = score + (1 if correct else 0)
        print(f"  {'✅ Correct!' if correct else '❌ Incorrect'}")

        return self.quiz(remaining, new_score, total + 1)

    def stats(self):
        if not self.cards:
            print("  No cards yet.")
            return
        total = len(self.cards)
        seen = sum(1 for c in self.cards if c.times_seen > 0)
        avg_acc = sum(c.accuracy for c in self.cards) / total if total else 0
        weak = sum(1 for c in self.cards if c.needs_review)
        print(f"  Total cards   : {total}")
        print(f"  Studied       : {seen}/{total}")
        print(f"  Need review   : {weak}")
        print(f"  Avg accuracy  : {avg_acc:.1f}%")

    def save(self):
        with open(SAVE_FILE, "w") as f:
            json.dump([c.to_dict() for c in self.cards], f, indent=2)

    def load(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE) as f:
                    self.cards = [Flashcard.from_dict(d) for d in json.load(f)]
            except Exception:
                self.cards = []


HELP = """
Commands:
  list                  → Show all cards
  add                   → Add a new card
  quiz                  → Study all cards (smart order)
  quiz <topic>          → Study only one topic
  topics                → Show all topics
  stats                 → Show your progress
  delete <number>       → Remove a card
  quit                  → Exit
"""

# Starter cards so the app works right away
STARTER_CARDS = [
    ("What is a decorator in Python?",
     "A function that wraps another function to add behavior", "python"),
    ("What does OOP stand for?",
     "Object-Oriented Programming", "python"),
    ("What is recursion?",
     "A function that calls itself, with a base case to stop", "python"),
    ("What is the difference between a list and a tuple?",
     "Lists are mutable, tuples are immutable", "python"),
    ("What does __init__ do in a class?",
     "It is the constructor — called when an object is created", "python"),
]


def main():
    deck = Deck()

    # Add starter cards if deck is empty
    if not deck.cards:
        print("  📦 Loading starter cards...")
        for q, a, t in STARTER_CARDS:
            deck.add(q, a, t)

    print("\n🃏 Flashcard Study App")
    print(f"   {len(deck.cards)} cards in deck.")
    print(HELP)

    while True:
        try:
            cmd = input(">>> ").strip()
            if not cmd:
                continue
            parts = cmd.split(maxsplit=1)
            action = parts[0].lower()
            arg = parts[1] if len(parts) > 1 else ""

            if action in ("quit", "exit", "q"):
                print("Good studying! Bye!")
                break

            elif action == "list":
                if not deck.cards:
                    print("  No cards.")
                for i, card in enumerate(deck.cards, 1):
                    print(f"  {i:>2}. {card}")

            elif action == "topics":
                topics = deck.topics()
                if not topics:
                    print("  No topics yet.")
                for t in topics:
                    count = len(deck.by_topic(t))
                    print(f"  • {t} ({count} cards)")

            elif action == "add":
                question = input("  Question: ").strip()
                answer   = input("  Answer  : ").strip()
                topic    = input("  Topic (default: general): ").strip() or "general"
                card = deck.add(question, answer, topic)
                print(f"  ➕ Card added to [{card.topic}]")

            elif action == "quiz":
                if arg:
                    cards = deck.by_topic(arg)
                    if not cards:
                        print(f"  No cards for topic '{arg}'")
                        continue
                else:
                    cards = deck.review_queue()

                if not cards:
                    print("  No cards to study.")
                    continue

                print(f"\n  📚 Starting quiz: {len(cards)} cards")
                score, total = deck.quiz(cards)
                print(f"\n  ─── Quiz complete ───")
                print(f"  Score: {score}/{total}  ({score/total*100:.0f}%)")

            elif action == "stats":
                deck.stats()

            elif action == "delete":
                idx = int(arg) - 1
                card = deck.delete(idx)
                print(f"  🗑️  Deleted: {card.question[:40]}")

            elif action == "help":
                print(HELP)

            else:
                print(f"  Unknown command. Type 'help'.")

        except (ValueError, IndexError) as e:
            print(f"  ❌ {e}")
        except KeyboardInterrupt:
            print("\nBye!")
            break


if __name__ == "__main__":
    main()

# ─── TODO ────────────────────────────────────
# 1. Add import from a text file (question,answer per line)
# 2. Implement true spaced repetition (review harder cards more often)
# 3. Add a timed quiz mode
# 4. Show cards you got wrong at the end of the quiz
