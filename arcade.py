"""Arcade: Number Guesser (5 levels + streaks), the play routes used by Word Heist and
Math Blitz, and Memory Flip. Owner: Member 3 (Recipes C and J).
The server keeps the answer and the card layout, so the browser cannot cheat for coins."""
import random
from flask import Blueprint, request, jsonify

from common import GAMES, WIN_COINS, save_players, public, get_player_or_error, arcade_error

bp = Blueprint("arcade", __name__)

# word_math.py adds "word" and "math" to GAMES (used by the /api/play routes below)


# ---------- Number Guesser (levels, streaks, bonuses) ----------
NUMBER_LEVELS = {
    1: {"max_number": 10, "tries": 4, "multiplier": 1},
    2: {"max_number": 50, "tries": 5, "multiplier": 1.5},
    3: {"max_number": 100, "tries": 6, "multiplier": 2},
    4: {"max_number": 500, "tries": 8, "multiplier": 3},
    5: {"max_number": 1000, "tries": 10, "multiplier": 4},
}
LAST_LEVEL = 5
TRY_REWARDS = {1: 50, 2: 30, 3: 20}     # coins for winning on try 1, 2, 3
DEFAULT_TRY_REWARD = 10                 # coins for winning on any later try


@bp.route("/api/number/start", methods=["POST"])
def number_start():
    data = request.get_json() or {}
    players, p, err = get_player_or_error(data.get("username"))
    if err:
        return err
    locked = arcade_error(p)
    if locked:
        return locked
    level = min(max(p.get("number_level", 1), 1), LAST_LEVEL)
    settings = NUMBER_LEVELS[level]
    p["active"] = {"game": "number", "secret": random.randint(1, settings["max_number"]),
                   "tries_left": settings["tries"], "tries_total": settings["tries"],
                   "level": level}                      # the secret stays on the server
    save_players(players)
    return jsonify({"message": "Guess a number between 1 and " + str(settings["max_number"]),
                    "level": level, "max_number": settings["max_number"],
                    "tries_left": settings["tries"], "streak": p.get("number_streak", 0)})


@bp.route("/api/number/guess", methods=["POST"])
def number_guess():
    data = request.get_json() or {}
    players, p, err = get_player_or_error(data.get("username"))
    if err:
        return err
    locked = arcade_error(p)
    if locked:
        return locked
    game = p.get("active")
    if not game or game.get("game") != "number":
        return jsonify({"error": "No active game. Start a new game first"}), 400
    settings = NUMBER_LEVELS[game["level"]]
    guess = data.get("guess")
    if type(guess) is not int or guess < 1 or guess > settings["max_number"]:
        return jsonify({"error": "Guess must be a whole number from 1 to "
                                 + str(settings["max_number"])}), 400

    game["tries_left"] -= 1
    secret = game["secret"]

    if guess == secret:                                   # win
        tries_used = game["tries_total"] - game["tries_left"]
        level_reward = int(TRY_REWARDS.get(tries_used, DEFAULT_TRY_REWARD) * settings["multiplier"])
        streak = p.get("number_streak", 0) + 1
        streak_bonus = min(5 * streak, 25)
        fire_bonus = 25 if streak % 3 == 0 else 0
        reward = level_reward + streak_bonus + fire_bonus
        next_level = min(game["level"] + 1, LAST_LEVEL)
        p["coins"] += reward
        p["number_level"] = next_level
        p["number_streak"] = streak
        p["active"] = None
        save_players(players)
        return jsonify({"result": "win", "message": "Correct!", "level": game["level"],
                        "tries_used": tries_used, "level_reward": level_reward,
                        "streak": streak, "streak_bonus": streak_bonus,
                        "fire_bonus": fire_bonus, "reward": reward,
                        "coins": p["coins"], "next_level": next_level})

    if game["tries_left"] <= 0:                           # lose: same level, streak resets
        p["number_streak"] = 0
        p["active"] = None
        save_players(players)
        return jsonify({"result": "lose", "message": "Out of tries!", "secret": secret,
                        "level": game["level"], "streak": 0, "reward": 0,
                        "coins": p["coins"], "next_level": game["level"]})

    save_players(players)                                 # wrong guess, keep playing
    return jsonify({"result": "continue", "hint": "higher" if guess < secret else "lower",
                    "tries_left": game["tries_left"]})


# ---------- Word Heist and Math Blitz (shared play routes) ----------
@bp.route("/api/play/start", methods=["POST"])
def play_start():
    data = request.get_json() or {}
    players, p, err = get_player_or_error(data.get("username"))
    if err:
        return err
    locked = arcade_error(p)
    if locked:
        return locked
    game = data.get("game")
    if game not in GAMES:
        return jsonify({"error": "Unknown game"}), 400
    new_round = GAMES[game]()
    new_round["game"] = game
    new_round["tries"] = 3
    p["active"] = new_round               # the server keeps the answer
    save_players(players)
    return jsonify({"game": game, "prompt": new_round["prompt"], "tries": 3})


@bp.route("/api/play/guess", methods=["POST"])
def play_guess():
    data = request.get_json() or {}
    players, p, err = get_player_or_error(data.get("username"))
    if err:
        return err
    r = p.get("active")
    if not r or r.get("game") not in GAMES:
        return jsonify({"error": "Start a game first"}), 400
    value = str(data.get("value", "")).strip().upper()
    won = value == str(r["answer"]).upper()
    hint = ""
    if not won:
        r["tries"] -= 1
        hint = "Not quite"
    done = won or r["tries"] <= 0
    if won:
        p["coins"] += WIN_COINS
    result = {"won": won, "done": done, "hint": hint, "tries": r["tries"],
              "earned": WIN_COINS if won else 0,
              "answer": r["answer"] if done else None,
              "player": public(data["username"], p)}
    if done:
        p["active"] = None
    save_players(players)
    return jsonify(result)


# ---------- Memory Flip ----------
SYMBOLS = ["SUN", "WATER", "TREE", "LEAF", "EARTH", "WIND", "WAVE", "SEED"]


@bp.route("/api/memory/start", methods=["POST"])
def memory_start():
    data = request.get_json() or {}
    players, p, err = get_player_or_error(data.get("username"))
    if err:
        return err
    locked = arcade_error(p)
    if locked:
        return locked
    cards = SYMBOLS * 2
    random.shuffle(cards)                  # the layout stays on the server
    p["active"] = {"game": "memory", "cards": cards, "matched": [], "first": None}
    save_players(players)
    return jsonify({"count": len(cards)})


@bp.route("/api/memory/flip", methods=["POST"])
def memory_flip():
    data = request.get_json() or {}
    players, p, err = get_player_or_error(data.get("username"))
    if err:
        return err
    r, i = p.get("active"), data.get("index")
    if (not r or r.get("game") != "memory" or not isinstance(i, int)
            or not 0 <= i < len(r["cards"]) or i in r["matched"] or i == r["first"]):
        return jsonify({"error": "Invalid flip"}), 400
    symbol, match, won = r["cards"][i], None, False
    if r["first"] is None:
        r["first"] = i                      # first card of a pair
    else:
        match = r["cards"][r["first"]] == symbol
        if match:
            r["matched"] += [r["first"], i]
        r["first"] = None
        if len(r["matched"]) == len(r["cards"]):
            won = True
            p["coins"] += WIN_COINS
            p["active"] = None
    save_players(players)
    return jsonify({"symbol": symbol, "match": match, "won": won,
                    "earned": WIN_COINS if won else 0, "coins": p["coins"]})
