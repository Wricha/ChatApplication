from sqladmin.authentication import AuthenticationBackend
from fastapi import Request
from jose import jwt
from services.auth import verify_password, SECRET_KEY, ALGORITHM
from sqlalchemy.orm import Session
from core.database import SessionLocal
from models.user import User

class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        username, password = form.get("username"), form.get("password")

        db: Session = SessionLocal()
        user = db.query(User).filter(User.username == username).first()
        
        if user and user.role == "admin" and verify_password(password, user.password_hash):
            # Create a session-based token for SQLAdmin
            request.session.update({"token": "authenticated", "user": username})
            db.close()
            return True
        
        db.close()
        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        token = request.session.get("token")
        if not token:
            return False
        return True

authentication_backend = AdminAuth(secret_key=SECRET_KEY)
