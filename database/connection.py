
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path, override=True)

print("ENV FILE FOUND:", env_path.exists())
print("DB USER:", os.getenv("DB_USER"))
print("DB NAME:", os.getenv("DB_NAME"))

database_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD","sam"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(database_url)

def test_connection():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception as e:
        print("Database connection failed:", e)
        return False
