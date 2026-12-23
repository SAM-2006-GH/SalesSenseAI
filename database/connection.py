import os
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url

env_path = Path(__file__).resolve().parent.parent / ".env"

# Load local settings only as fallback
load_dotenv(env_path, override=False)

# Prefer Streamlit Cloud Secrets
try:
    database_url = st.secrets.get("DATABASE_URL")
except Exception:
    database_url = None

# Fall back to environment variable
if not database_url:
    database_url = os.getenv("DATABASE_URL")

if database_url:
    database_url = make_url(database_url).set(
        drivername="postgresql+psycopg"
    )
else:
    database_url = URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME")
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
