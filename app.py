"""NeonQuest backend: starts Flask and joins every member's module. Owner: Member 1.
Run with: python app.py then open http://127.0.0.1:5000"""

from flask import Flask
from flask_cors import CORS

from accounts import bp as accounts_bp
from store import bp as store_bp
import word_math

from adventure import bp as adventure_bp
from arcade import bp as arcade_bp


app = Flask(__name__, static_folder="static", static_url_path="")

CORS(app)

for blueprint in (accounts_bp, store_bp, adventure_bp, arcade_bp):
    app.register_blueprint(blueprint)


@app.route("/")
def home():
    return app.send_static_file("index.html")


if __name__ == "__main__":
    app.run(debug=True)