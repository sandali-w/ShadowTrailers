from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
import random
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

# JSON file location
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "players.json")


# Load player data
def load_players():
    with open(DATA_FILE, "r") as file:
        return json.load(file)


# Save player data
def save_players(players):
    with open(DATA_FILE, "w") as file:
        json.dump(players, file, indent=4)


# Home page
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to ShadowTrailers!",
        "status": "Backend is running successfully"
    })


# Register player
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must contain at least 6 characters"}), 400

    players = load_players()

    if username in players:
        return jsonify({"error": "Username already exists"}), 409

    players[username] = {
        "password": generate_password_hash(password),
        "coins": 0,
        "score": 0,
        "inventory": []
    }

    save_players(players)

    return jsonify({
        "message": "Registration successful!",
        "username": username
    }), 201


# Login player
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    username = data.get("username")
    password = data.get("password")

    players = load_players()

    if username not in players:
        return jsonify({"error": "Player not found"}), 404

    if not check_password_hash(players[username]["password"], password):
        return jsonify({"error": "Incorrect password"}), 401

    return jsonify({
        "message": "Login successful!",
        "username": username,
        "coins": players[username]["coins"],
        "score": players[username]["score"],
        "inventory": players[username]["inventory"]
    })


# Get player information
@app.route("/api/player/<username>", methods=["GET"])
def get_player(username):
    players = load_players()

    if username not in players:
        return jsonify({"error": "Player not found"}), 404

    player = players[username]

    return jsonify({
        "username": username,
        "coins": player["coins"],
        "score": player["score"],
        "inventory": player["inventory"]
    })


# Riddle game
@app.route("/api/riddle", methods=["POST"])
def riddle():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    username = data.get("username")
    answer = data.get("answer", "").strip().lower()

    players = load_players()

    if username not in players:
        return jsonify({"error": "Player not found"}), 404

    correct_answer = "echo"

    if answer == correct_answer:
        players[username]["coins"] += 10
        save_players(players)

        return jsonify({
            "message": "Correct answer!",
            "reward": 10,
            "coins": players[username]["coins"]
        })

    return jsonify({
        "message": "Incorrect answer. Try again!"
    })


# Arcade game
@app.route("/api/arcade", methods=["POST"])
def arcade():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    username = data.get("username")
    score = data.get("score")

    players = load_players()

    if username not in players:
        return jsonify({"error": "Player not found"}), 404

    if type(score) is not int or score < 0 or score > 10000:
        return jsonify({"error": "Invalid score"}), 400

    players[username]["score"] += score

    reward = score // 10
    players[username]["coins"] += reward

    save_players(players)

    return jsonify({
        "message": "Arcade score saved!",
        "score": players[username]["score"],
        "reward": reward,
        "coins": players[username]["coins"]
    })


# Store items
@app.route("/api/store", methods=["GET"])
def store():
    items = {
        "health_potion": 10,
        "magic_shield": 20,
        "neon_sword": 50
    }

    return jsonify(items)


# Buy store item
@app.route("/api/store/buy", methods=["POST"])
def buy_item():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    username = data.get("username")
    item = data.get("item")

    players = load_players()

    if username not in players:
        return jsonify({"error": "Player not found"}), 404

    items = {
        "health_potion": 10,
        "magic_shield": 20,
        "neon_sword": 50
    }

    if item not in items:
        return jsonify({"error": "Item not available"}), 404

    price = items[item]

    if players[username]["coins"] < price:
        return jsonify({"error": "Not enough coins"}), 400

    players[username]["coins"] -= price
    players[username]["inventory"].append(item)

    save_players(players)

    return jsonify({
        "message": "Item purchased successfully!",
        "item": item,
        "coins": players[username]["coins"],
        "inventory": players[username]["inventory"]
    })




# ---------- Number Guesser ----------
# Games in progress, one per player. The secret number stays on the server.
number_games = {}

# Settings for each level
NUMBER_LEVELS = {
    1: {"max_number": 10, "tries": 4, "multiplier": 1},
    2: {"max_number": 50, "tries": 5, "multiplier": 1.5},
    3: {"max_number": 100, "tries": 6, "multiplier": 2},
    4: {"max_number": 500, "tries": 8, "multiplier": 3},
    5: {"max_number": 1000, "tries": 10, "multiplier": 4},
}
LAST_LEVEL = 5

# Coins for winning on the 1st, 2nd and 3rd try (later tries get the default)
TRY_REWARDS = {1: 50, 2: 30, 3: 20}
DEFAULT_TRY_REWARD = 10


@app.route("/api/number/start", methods=["POST"])
def number_start():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    username = data.get("username")
    players = load_players()

    if username not in players:
        return jsonify({"error": "Player not found"}), 404

    player = players[username]
    level = min(max(player.get("number_level", 1), 1), LAST_LEVEL)
    streak = player.get("number_streak", 0)
    settings = NUMBER_LEVELS[level]

    number_games[username] = {
        "secret": random.randint(1, settings["max_number"]),
        "tries_left": settings["tries"],
        "tries_total": settings["tries"],
        "level": level
    }

    return jsonify({
        "message": "Guess a number between 1 and " + str(settings["max_number"]),
        "level": level,
        "max_number": settings["max_number"],
        "tries_left": settings["tries"],
        "streak": streak
    })


@app.route("/api/number/guess", methods=["POST"])
def number_guess():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    username = data.get("username")
    guess = data.get("guess")

    players = load_players()

    if username not in players:
        return jsonify({"error": "Player not found"}), 404

    game = number_games.get(username)

    if not game:
        return jsonify({"error": "No active game. Start a new game first"}), 400

    settings = NUMBER_LEVELS[game["level"]]

    if type(guess) is not int or guess < 1 or guess > settings["max_number"]:
        return jsonify({
            "error": "Guess must be a whole number from 1 to " + str(settings["max_number"])
        }), 400

    game["tries_left"] -= 1
    secret = game["secret"]
    player = players[username]

    # Win
    if guess == secret:
        tries_used = game["tries_total"] - game["tries_left"]
        base = TRY_REWARDS.get(tries_used, DEFAULT_TRY_REWARD)
        level_reward = int(base * settings["multiplier"])

        streak = player.get("number_streak", 0) + 1
        streak_bonus = min(5 * streak, 25)
        fire_bonus = 25 if streak % 3 == 0 else 0

        reward = level_reward + streak_bonus + fire_bonus
        next_level = min(game["level"] + 1, LAST_LEVEL)

        player["coins"] += reward
        player["number_level"] = next_level
        player["number_streak"] = streak
        save_players(players)

        del number_games[username]

        return jsonify({
            "result": "win",
            "message": "Correct!",
            "level": game["level"],
            "tries_used": tries_used,
            "level_reward": level_reward,
            "streak": streak,
            "streak_bonus": streak_bonus,
            "fire_bonus": fire_bonus,
            "reward": reward,
            "coins": player["coins"],
            "next_level": next_level
        })

    # Lose (no tries left): same level, streak resets
    if game["tries_left"] == 0:
        player["number_streak"] = 0
        save_players(players)

        del number_games[username]

        return jsonify({
            "result": "lose",
            "message": "Out of tries!",
            "secret": secret,
            "level": game["level"],
            "streak": 0,
            "reward": 0,
            "coins": player["coins"],
            "next_level": game["level"]
        })

    # Wrong guess, keep playing
    hint = "higher" if guess < secret else "lower"

    return jsonify({
        "result": "continue",
        "hint": hint,
        "tries_left": game["tries_left"]
    })


if __name__ == "__main__":
    app.run(debug=True)
