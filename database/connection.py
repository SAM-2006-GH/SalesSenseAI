import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url

# Load local .env for development.
# Do not override existing environment variables.
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path, override=False)

# 1. Read online database URL from Streamlit Secrets
# 2. Fall back to environment variable
database_url = os.getenv("DATABASE_URL")

if not database_url:
    try:
        database_url = st.secrets.get("DATABASE_URL")
    except Exception:
        database_url = None

# Use Supabase when DATABASE_URL is configured
if database_url:
    parsed_url = make_url(database_url)

    # Ensure SQLAlchemy uses psycopg 3
    database_url = parsed_url.set(
        drivername="postgresql+psycopg"
    )

# Otherwise use your existing local PostgreSQL settings
else:
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME")

    if not all([db_user, db_password, db_host, db_name]):
        raise ValueError(
            "Database configuration is missing. "
            "Configure DATABASE_URL or local DB settings."
        )

    database_url = URL.create(
        drivername="postgresql+psycopg",
        username=db_user,
        password=db_password,
        host=db_host,
        port=int(db_port),
        database=db_name
    )

# Create SQLAlchemy engine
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
