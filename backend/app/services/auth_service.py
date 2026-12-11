from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.security import create_access_token, hash_password, verify_password


class EmailAlreadyRegisteredError(Exception):
    """Raised when someone registers with an email that already exists."""


class InvalidCredentialsError(Exception):
    """Raised when the email or password is wrong."""


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register(self, name: str, email: str, password: str) -> User:
        normalized_email = email.lower()
        if self._find_by_email(normalized_email):
            raise EmailAlreadyRegisteredError(normalized_email)

        user = User(
            name=name,
            email=normalized_email,
            password_hash=hash_password(password),
            role="user",
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def login(self, email: str, password: str) -> str:
        user = self._find_by_email(email.lower())
        if user is None or not verify_password(password, user.password_hash):
            raise InvalidCredentialsError()
        return create_access_token(user.id, user.role)

    def _find_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))