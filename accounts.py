"""Accounts: register, login, get player. Owner: Member 1 (Recipe A)."""
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

from common import load_players, save_players, public, get_player_or_error

bp = Blueprint("accounts", __name__)


@bp.route("/api/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))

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
        "inventory": [],
        "relics": [],
        "clues": [],
        "theme": "neon",
        "active": None
    }

    save_players(players)

    return jsonify(public(username, players[username])), 201


@bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    players = load_players()

    if username not in players or not check_password_hash(players[username]["password"], password):
        return jsonify({"error": "Wrong name or password"}), 401

    return jsonify(public(username, players[username]))


@bp.route("/api/player/<username>", methods=["GET"])
def get_player(username):
    players, p, err = get_player_or_error(username)

    if err:
        return err

    return jsonify(public(username, p))