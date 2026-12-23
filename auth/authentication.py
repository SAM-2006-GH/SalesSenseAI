
from sqlalchemy.orm import Session
from database.connection import engine
from database.models import User
from passlib.context import CryptContext

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def register_user(name, email, password):
    with Session(engine) as db:

        email = email.strip().lower()

        existing_user = db.query(User).filter(
            User.email == email
        ).first()

        if existing_user:
            return False, "Email already registered."

        hashed_password = pwd_context.hash(password)

        new_user = User(
            name=name.strip(),
            email=email,
            password_hash=hashed_password,
            role="user"
        )

        db.add(new_user)
        db.commit()

        return True, "Registration successful!"


def login_user(email, password):
    with Session(engine) as db:

        email = email.strip().lower()

        user = db.query(User).filter(
            User.email == email
        ).first()

        if not user:
            return None

        if not user.is_active:
            return None

        if pwd_context.verify(password, user.password_hash):
            return {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role
            }

        return None
