from flask import Flask, request, jsonify
import hmac
import hashlib
import os


app = Flask(__name__)


def verify_base44_signature(payload: bytes, signature: str) -> bool:
    secret = os.getenv("BASE44_WEBHOOK_SECRET", "")
    expected = hmac.new(
        secret.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)


@app.route("/webhooks/base44/user-created", methods=["POST"])
def handle_user_created():
    if not verify_base44_signature(request.data, request.headers.get("X-Base44-Signature", "")):
        return jsonify({"error": "Invalid signature"}), 401
    
    event = request.json
    user_email = event.get("email")
    
    return jsonify({"success": True})


@app.route("/webhooks/base44/user-deleted", methods=["POST"])
def handle_user_deleted():
    if not verify_base44_signature(request.data, request.headers.get("X-Base44-Signature", "")):
        return jsonify({"error": "Invalid signature"}), 401
    
    event = request.json
    user_id = event.get("user_id")
    
    return jsonify({"success": True})


@app.route("/webhooks/base44/subscription-updated", methods=["POST"])
def handle_subscription_updated():
    if not verify_base44_signature(request.data, request.headers.get("X-Base44-Signature", "")):
        return jsonify({"error": "Invalid signature"}), 401
    
    event = request.json
    
    return jsonify({"success": True})


@app.route("/webhooks/base44/document-uploaded", methods=["POST"])
def handle_document_uploaded():
    if not verify_base44_signature(request.data, request.headers.get("X-Base44-Signature", "")):
        return jsonify({"error": "Invalid signature"}), 401
    
    event = request.json
    
    return jsonify({"success": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8081)))