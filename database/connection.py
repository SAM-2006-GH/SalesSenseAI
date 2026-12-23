import os
import streamlit as st

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url

# Load local environment variables
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path, override=False)

# Read Streamlit Cloud Secrets first
try:
    database_url = st.secrets.get("DATABASE_URL")
except Exception:
    database_url = None

# Fallback for local development
if not database_url:
    database_url = os.getenv("DATABASE_URL")

if database_url:
    database_url = make_url(database_url).set(
        drivername="postgresql+psycopg"
    )

else:
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME")

    if not all([db_user, db_password, db_host, db_name]):
        raise RuntimeError("Database configuration missing")

    database_url = URL.create(
        drivername="postgresql+psycopg",
        username=db_user,
        password=db_password,
        host=db_host,
        port=int(db_port),
        database=db_name
    )

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_recycle=300
)

def test_connection():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception as e:
        print("Database connection failed:", str(e))
        return False
