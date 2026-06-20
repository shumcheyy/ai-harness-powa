"""
A deliberately vulnerable Flask application for testing the AI code review harness.

DO NOT USE THIS CODE IN PRODUCTION. It contains intentional security flaws.
"""

from flask import Flask, request, jsonify

from .auth import check_password, generate_token
from .database import get_user_by_username

app = Flask(__name__)

# Intentional flaw: hardcoded secret key
app.config["SECRET_KEY"] = "super-secret-key-12345"


@app.route("/login", methods=["POST"])
def login():
    """Authenticate a user."""
    data = request.get_json()
    username = data["username"]
    password = data["password"]

    # Intentional flaw: SQL injection via string concatenation in the data layer
    user = get_user_by_username(username)

    if user and check_password(password, user["password_hash"]):
        token = generate_token(username)
        return jsonify({"token": token}), 200

    return jsonify({"error": "Invalid credentials"}), 401


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """Return user details."""
    # Intentional flaw: no authentication/authorization check
    user = {"id": user_id, "username": "alice", "email": "alice@example.com"}
    return jsonify(user), 200


@app.route("/eval", methods=["POST"])
def eval_code():
    """Run arbitrary code submitted by the user."""
    data = request.get_json()
    code = data.get("code", "")

    # Intentional flaw: remote code execution via eval()
    result = eval(code)
    return jsonify({"result": result}), 200


@app.route("/debug")
def debug():
    """Expose internal state."""
    # Intentional flaw: information disclosure / debug endpoint left in production
    return jsonify({
        "config": dict(app.config),
        "env": "development",
        "internal_flag": "FLAG{debug_mode_enabled}",
    }), 200
