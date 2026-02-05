"""A tiny terminal game: Guess the Number.

Run:
  python game_guess.py

Rules:
- The computer picks a number 1..100.
- You guess; it tells you higher/lower.
- Try to win in as few attempts as possible.

This file is intentionally dependency-free so it works in Colab & locally.
"""

from __future__ import annotations

import random


def main() -> None:
    print("Guess the Number (1..100)")
    print("Commands: /quit, /help")

    secret = random.randint(1, 100)
    tries = 0

    while True:
        s = input("guess> ").strip()
        if not s:
            continue
        if s in {"/q", "/quit", "/exit"}:
            print("bye")
            return
        if s == "/help":
            print("Type a number 1..100. I'll say higher/lower.")
            continue

        try:
            n = int(s)
        except ValueError:
            print("Please type an integer (or /help).")
            continue

        if not (1 <= n <= 100):
            print("Out of range. Pick 1..100.")
            continue

        tries += 1

        if n < secret:
            print("higher")
        elif n > secret:
            print("lower")
        else:
            print(f"correct! tries={tries}")
            return


if __name__ == "__main__":
    main()
