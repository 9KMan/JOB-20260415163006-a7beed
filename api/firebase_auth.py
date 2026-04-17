import firebase_admin
from firebase_admin import credentials, auth, exceptions
from typing import Optional


class FirebaseAuthManager:
    def __init__(self, service_account_path: str):
        if not firebase_admin._apps:
            cred = credentials.Certificate(service_account_path)
            firebase_admin.initialize_app(cred)

    def create_user(
        self,
        email: str,
        password: str,
        display_name: str = None,
        role: str = "user"
    ) -> dict:
        try:
            user = auth.create_user(
                email=email,
                password=password,
                display_name=display_name
            )
            self.set_custom_claims(user.uid, {"role": role})
            return {
                "uid": user.uid,
                "email": user.email,
                "display_name": user.display_name
            }
        except exceptions.FirebaseError as e:
            raise Exception(f"Failed to create user: {e}")

    def set_custom_claims(self, uid: str, claims: dict):
        auth.set_custom_user_claims(uid, claims)

    def verify_token(self, id_token: str) -> dict:
        try:
            decoded = auth.verify_id_token(id_token)
            return decoded
        except exceptions.FirebaseError as e:
            raise Exception(f"Invalid token: {e}")

    def get_user(self, uid: str) -> dict:
        try:
            user = auth.get_user(uid)
            return {
                "uid": user.uid,
                "email": user.email,
                "display_name": user.display_name,
                "claims": user.custom_claims or {}
            }
        except exceptions.FirebaseError:
            return None

    def list_users(self, max_results: int = 100) -> list:
        users = []
        page = auth.list_users(max_results=max_results)
        for user in page.users:
            users.append({
                "uid": user.uid,
                "email": user.email,
                "display_name": user.display_name,
                "claims": user.custom_claims or {}
            })
        return users

    def disable_user(self, uid: str) -> bool:
        try:
            auth.disable_user(uid)
            return True
        except exceptions.FirebaseError:
            return False

    def delete_user(self, uid: str) -> bool:
        try:
            auth.delete_user(uid)
            return True
        except exceptions.FirebaseError:
            return False

    def refresh_token(self, refresh_token: str) -> dict:
        pass