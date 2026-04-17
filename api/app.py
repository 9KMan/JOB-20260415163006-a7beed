from fastapi import FastAPI, HTTPException, Header, Body
from pydantic import BaseModel
from typing import Optional
import os
import hmac
import hashlib

from s3_client import S3Client
from firebase_auth import FirebaseAuthManager
from stripe_integration import StripeManager

app = FastAPI(title="Base44 Cloud Integration API")

s3_client = S3Client(
    bucket_name=os.getenv("S3_BUCKET", "workflow-platform-docs"),
    region=os.getenv("AWS_REGION", "us-east-1")
)
firebase_auth = FirebaseAuthManager(os.getenv("FIREBASE_SERVICE_ACCOUNT", ""))
stripe_manager = StripeManager(os.getenv("STRIPE_API_KEY", ""))


class UploadRequest(BaseModel):
    file_name: str
    content_type: str


class StripeCheckoutRequest(BaseModel):
    price_id: str
    customer_email: str
    success_url: str
    cancel_url: str


def verify_firebase_token(authorization: str = Header(None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    token = authorization.replace("Bearer ", "")
    return firebase_auth.verify_token(token)


@app.post("/upload-url")
async def get_upload_url(
    request: UploadRequest,
    user: dict = Body(..., embed=True)
):
    token_data = verify_firebase_token(user.get("authorization"))
    file_key = f"users/{token_data['uid']}/{request.file_name}"
    result = s3_client.generate_presigned_upload_url(
        file_key=file_key,
        content_type=request.content_type
    )
    return result


@app.get("/download-url/{file_key:path}")
async def get_download_url(
    file_key: str,
    authorization: str = Header(None)
):
    token_data = verify_firebase_token(authorization)
    if not file_key.startswith(f"users/{token_data['uid']}/"):
        raise HTTPException(status_code=403, detail="Access denied")
    result = s3_client.generate_presigned_download_url(file_key)
    return result


@app.post("/stripe/create-checkout")
async def create_stripe_checkout(
    request: StripeCheckoutRequest,
    authorization: str = Header(None)
):
    verify_firebase_token(authorization)
    result = stripe_manager.create_checkout_session(
        price_id=request.price_id,
        customer_email=request.customer_email,
        success_url=request.success_url,
        cancel_url=request.cancel_url
    )
    return result


@app.post("/stripe/webhook")
async def stripe_webhook(
    payload: bytes = Body(...),
    stripe_signature: str = Header(None)
):
    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET", "")
    event = stripe_manager.handle_webhook(payload, stripe_signature, webhook_secret)
    if event["type"] == "checkout.session.completed":
        pass
    elif event["type"] == "customer.subscription.deleted":
        pass
    return {"received": True}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8080)))