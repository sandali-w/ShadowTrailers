# Import required modules
import random

from flask import Blueprint, request, jsonify

from common import get_player_or_error, save_players, public

# creates a Flask Blueprint
bp = Blueprint("adventure", __name__)

# Create the Clue Bank 
CLUE_BANK = {
    "library": [
        {"text": "The Lantern needs sunlight."},
        {"text": "Look for the energy that comes from the sun."},
        {"text": "The sunlight holds the secret to lighting the Lantern."}
    ],

    "market": [
        {"text": "The old Coin was made from recycled cans."},
        {"text": "Old metal can be transformed into something valuable."},
        {"text": "Recycling materials helps protect the environment."}
    ],

    "cafe": [
        {"text": "Water should be filtered and reused."},
        {"text": "Clean water is essential for every living thing."},
        {"text": "Save water instead of letting it go to waste."}
    ],

    "beach": [
        {"text": "Protect marine life to keep the sea healthy."},
        {"text": "The ocean needs protection from pollution."},
        {"text": "Keeping beaches clean helps protect sea creatures."}
    ]
}

# Which riddle location each clue category unlocks
CLUE_LOCATION = {
    "library": "jungle",
    "market": "temple",
    "cafe": "cave",
    "beach": "beach"
}

# Collect Clue API - Pick a non-repeating clue and save it

@bp.route("/api/clue/<category>", methods=["POST"])
def collect_clue(category):
    if category not in CLUE_BANK:
        return jsonify({"error": "Invalid clue category"}), 404

    data = request.get_json() or {}
    username = str(data.get("username", "")).strip()

    if not username:
        return jsonify({"error": "Username is required"}), 400

    players, player, err = get_player_or_error(username)
    if err:
        return err

    owned_texts = [c["text"] for c in player["clues"]]
    uncollected_clues = [
        clue for clue in CLUE_BANK[category]
        if clue["text"] not in owned_texts
    ]

    if not uncollected_clues:
        return jsonify({
            "message": f"You have already collected all clues in the {category}!",
            "player": public(username, player)
        }), 200

    clue = random.choice(uncollected_clues)

    collected_clue = {
        "category": category,
        "text": clue["text"],
        "riddle_location": CLUE_LOCATION[category]
    }

    player["clues"].append(collected_clue)
    save_players(players)

    return jsonify({
        "message": "Clue collected successfully!",
        "clue": collected_clue,
        "player": public(username, player)
    })

# Clue Book API - Display collected clues

@bp.route("/api/clues/<username>", methods=["GET"])
def get_clue_book(username):
    players, player, err = get_player_or_error(username)
    if err:
        return err

    return jsonify({
        "clues": player["clues"],
        "count": len(player["clues"])
    })

# QUEST_BANK - Store riddles, options, answers, and relics

QUEST_BANK = {
    "jungle": [
        {
            "relic": "Sun Lantern",
            "question": "What does the Lantern need to light up?",
            "options": ["Sunlight", "Moonlight", "Firewood", "Batteries"],
            "answer": "Sunlight"
        },
        {
            "relic": "Sun Lantern",
            "question": "Where does the energy to power the Lantern come from?",
            "options": ["The wind", "The sun", "The river", "The soil"],
            "answer": "The sun"
        },
        {
            "relic": "Sun Lantern",
            "question": "What holds the secret to lighting the Lantern?",
            "options": ["Shadow", "Rainwater", "Sunlight", "Smoke"],
            "answer": "Sunlight"
        }
    ],
    "temple": [
        {
            "relic": "Ancient Coin",
            "question": "What was the old Coin made from?",
            "options": ["Mined gold", "Recycled cans", "Carved stone", "Melted glass"],
            "answer": "Recycled cans"
        },
        {
            "relic": "Ancient Coin",
            "question": "What can old metal be transformed into?",
            "options": ["Something valuable", "Plastic waste", "Dry leaves", "Sand"],
            "answer": "Something valuable"
        },
        {
            "relic": "Ancient Coin",
            "question": "How does recycling materials help the world?",
            "options": ["It creates more trash", "It wastes energy", "It helps protect the environment", "It pollutes the air"],
            "answer": "It helps protect the environment"
        }
    ],
    "cave": [
        {
            "relic": "Crystal Drop",
            "question": "What should be done with water instead of wasting it?",
            "options": ["Boiled away", "Filtered and reused", "Poured on the ground", "Mixed with oil"],
            "answer": "Filtered and reused"
        },
        {
            "relic": "Crystal Drop",
            "question": "Why is clean water important?",
            "options": ["It is essential for every living thing", "It is only needed for machines", "It is rare and useless", "It helps create pollution"],
            "answer": "It is essential for every living thing"
        },
        {
            "relic": "Crystal Drop",
            "question": "What is the best habit to practice with water?",
            "options": ["Let it go to waste", "Leave taps running", "Save water instead of wasting it", "Throw trash into rivers"],
            "answer": "Save water instead of wasting it"
        }
    ],
    "beach": [
        {
            "relic": "Ocean Pearl",
            "question": "How can we keep the sea healthy?",
            "options": ["Protect marine life", "Dump plastic in the water", "Overfish the ocean", "Destroy coral reefs"],
            "answer": "Protect marine life"
        },
        {
            "relic": "Ocean Pearl",
            "question": "What does the ocean need protection from?",
            "options": ["Sunlight", "Pollution", "Seaweed", "Waves"],
            "answer": "Pollution"
        },
        {
            "relic": "Ocean Pearl",
            "question": "How does keeping beaches clean help the ocean?",
            "options": ["It warms the sand", "It stops the tide", "It helps protect sea creatures", "It dries up the sea"],
            "answer": "It helps protect sea creatures"
        }
    ]
}

# Check whether the player has collected a clue for this location

def has_location_clue(player, location):

    return any(
        CLUE_LOCATION.get(clue.get("category")) == location
        for clue in player["clues"]
        if isinstance(clue, dict)
    )
# Display Riddle API
# Player must collect a clue before accessing a riddle

@bp.route("/api/riddle/<location>", methods=["GET"])
def get_riddle(location):

    if location not in QUEST_BANK:
        return jsonify({"error": "No riddle found at this location"}), 404

    username = request.args.get("username", "").strip()

    if not username:
        return jsonify({"error": "Username is required"}), 400

    players, player, err = get_player_or_error(username)

    if err:
        return err

    # Check whether the player has collected a clue
    if not has_location_clue(player, location):

        return jsonify({
            "error": f"You must collect a clue before entering the {location}!"
        }), 403

    quest = random.choice(QUEST_BANK[location])

    return jsonify({
        "location": location,
        "relic": quest["relic"],
        "question": quest["question"],
        "options": quest["options"]
    })

# Answer API - Check answers and award relics (stops at 3 relics)

@bp.route("/api/riddle/<location>", methods=["POST"])
def answer_riddle(location):
    if location not in QUEST_BANK:
        return jsonify({"error": "Invalid location"}), 404

    data = request.get_json() or {}
    username = str(data.get("username", ""))
    question_text = str(data.get("question", ""))
    user_answer = str(data.get("answer", ""))

    if not username or not question_text or not user_answer:
        return jsonify({"error": "Username, question, and answer are required"}), 400

    players, player, err = get_player_or_error(username)
    if err:
        return err

    # Check whether the player has collected a clue for this location
    if not has_location_clue(player, location):
        return jsonify({
            "error": f"You must collect a clue before answering the {location} riddle!"
        }), 403

    # Stop collecting once the player already has any 3 relics
    if len(player["relics"]) >= 3:
        return jsonify({
            "message": "You already collected 3 relics and unlocked the Arcade!",
            "correct": True,
            "player": public(username, player)
        })

    matched_quest = None
    for q in QUEST_BANK[location]:
        if q["question"] == question_text:
            matched_quest = q
            break

    if not matched_quest:
        return jsonify({"error": "Question not found for this location"}), 404

    relic_name = matched_quest["relic"]

    if relic_name in player["relics"]:
        return jsonify({
            "message": f"You already unlocked the {relic_name}!",
            "correct": True,
            "player": public(username, player)
        })

    if user_answer == matched_quest["answer"]:
        player["relics"].append(relic_name)
        save_players(players)

        return jsonify({
            "message": f"Correct! You unlocked the {relic_name}!",
            "correct": True,
            "relic": relic_name,
            "player": public(username, player)
        })
    else:
        return jsonify({
            "message": "Incorrect answer. Check your Clue Book and try again!",
            "correct": False
        }), 400
