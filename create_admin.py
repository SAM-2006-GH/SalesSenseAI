
from getpass import getpass
from sqlalchemy.orm import Session
from database.connection import engine
from database.models import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

name = input("Enter Admin Name: ")
email = input("Enter Admin Email: ").strip().lower()
password = getpass("Create Admin Password: ")

if not name.strip() or not email or len(password) < 8:
    print("Invalid details. Password must be at least 8 characters.")
else:
    with Session(engine) as db:
        existing = db.query(User).filter(User.email == email).first()

        if existing:
            print("This email is already registered.")
        else:
            admin = User(
                name=name.strip(),
                email=email,
                password_hash=pwd_context.hash(password),
                role="admin",
                is_active=True
            )

            db.add(admin)
            db.commit()

            print("Admin account created successfully!")
