"""Store: price list, buy, equip a theme. Owner: Member 1 (Recipe G)."""
from flask import Blueprint, request, jsonify

from common import save_players, public, get_player_or_error

bp = Blueprint("store", __name__)


# One price list used by every store route: name -> (type, price)
STORE = {"cap": ("clothes", 30), "hoodie": ("clothes", 60), "shoes": ("clothes", 45),
         "shades": ("clothes", 25), "dark": ("themes", 80), "blue": ("themes", 80),
         "green": ("themes", 80)}


@bp.route("/api/store", methods=["GET"])
def store():
    return jsonify({name: {"type": t, "price": price} for name, (t, price) in STORE.items()})


@bp.route("/api/store/buy", methods=["POST"])
def buy_item():
    data = request.get_json() or {}
    players, p, err = get_player_or_error(data.get("username"))
    if err:
        return err
    item = data.get("item")
    if item not in STORE:
        return jsonify({"error": "Item not available"}), 404
    if item in p["inventory"]:
        return jsonify({"error": "You already own this"}), 400
    price = STORE[item][1]
    if p["coins"] < price:
        return jsonify({"error": "Not enough coins"}), 400
    p["coins"] -= price
    p["inventory"].append(item)
    save_players(players)
    return jsonify({"message": "Item purchased successfully!",
                    "player": public(data["username"], p)})


@bp.route("/api/store/equip", methods=["POST"])
def equip_theme():
    data = request.get_json() or {}
    players, p, err = get_player_or_error(data.get("username"))
    if err:
        return err
    theme = data.get("theme")
    is_theme = STORE.get(theme, ("", 0))[0] == "themes"
    if theme != "neon" and not (is_theme and theme in p["inventory"]):
        return jsonify({"error": "Buy this theme first"}), 400
    p["theme"] = theme
    save_players(players)
    return jsonify({"player": public(data["username"], p)})