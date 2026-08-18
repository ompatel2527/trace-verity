from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_or_create_by_email(self, email: str, name: str | None = None) -> User:
        normalized_email = email.strip().lower()
        user = self.db.scalars(select(User).where(User.email == normalized_email)).one_or_none()
        if user is not None:
            if name and user.name != name:
                user.name = name
                self.db.commit()
                self.db.refresh(user)
            return user

        user = User(email=normalized_email, name=name)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
