"""Word Heist and Math Blitz. Owner: Member 1."""

import random

from common import GAMES


WORDS = ["SOLAR", "RECYCLE", "FOREST", "OCEAN", "WATER", "WIND"]


def make_word():
    word = random.choice(WORDS)

    scrambled = word

    while scrambled == word:
        scrambled = "".join(random.sample(word, len(word)))

    return {
        "answer": word,
        "prompt": "Unscramble this word: " + scrambled
    }


def make_math():
    a, b = random.randint(3, 12), random.randint(3, 12)

    return {
        "answer": a * b + a,
        "prompt": f"What is {a} x {b} + {a}?"
    }


GAMES.update({
    "word": make_word,
    "math": make_math
})