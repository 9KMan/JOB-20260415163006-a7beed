from flask import Flask, render_template, request, jsonify, session
from functools import wraps
import os


app = Flask(__name__)
app.secret_key = os.getenv("ADMIN_SECRET_KEY", "dev-secret-key")


def require_admin(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_authenticated"):
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated


@app.route("/admin/")
@require_admin
def dashboard():
    return render_template("dashboard.html")


@app.route("/admin/users")
@require_admin
def list_users():
    return jsonify({
        "users": [],
        "total": 0
    })


@app.route("/admin/users/<uid>/disable", methods=["POST"])
@require_admin
def disable_user(uid):
    return jsonify({"success": True})


@app.route("/admin/subscriptions")
@require_admin
def list_subscriptions():
    return jsonify({
        "subscriptions": [],
        "total": 0
    })


@app.route("/admin/subscriptions/<sub_id>/cancel", methods=["POST"])
@require_admin
def cancel_subscription(sub_id):
    return jsonify({"success": True})


@app.route("/admin/analytics")
@require_admin
def analytics():
    return jsonify({
        "total_users": 0,
        "active_subscriptions": 0,
        "storage_used_bytes": 0
    })


@app.route("/admin/login", methods=["POST"])
def admin_login():
    data = request.json
    if data.get("password") == os.getenv("ADMIN_PASSWORD"):
        session["admin_authenticated"] = True
        return jsonify({"success": True})
    return jsonify({"error": "Invalid password"}), 401


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 3000)))