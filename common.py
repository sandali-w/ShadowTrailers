"""Shared helpers used by every member's backend module. Owner: Member 1."""

import json
import os

from flask import jsonify

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "players.json")

WIN_COINS = 10

GAMES = {}


def load_players():
    with open(DATA_FILE, "r") as file:
        return json.load(file)


def save_players(players):
    with open(DATA_FILE, "w") as file:
        json.dump(players, file, indent=4)


def public(username, p):
    """Player data that is safe to send to the browser."""

    return {
        "username": username,
        "coins": p["coins"],
        "score": p["score"],
        "inventory": p["inventory"],
        "relics": p["relics"],
        "clues": p["clues"],
        "theme": p["theme"],
        "arcade": len(p["relics"]) == 3
    }


def get_player_or_error(username):
    """Return (players, player, None) or an error response."""

    players = load_players()

    if username not in players:
        return players, None, (jsonify({"error": "Player not found"}), 404)

    return players, players[username], None


def arcade_error(p):
    """Return an error response while the arcade is locked."""

    if len(p["relics"]) < 3:
        return jsonify({"error": "Find all 3 relics to unlock the arcade"}), 403

    return None