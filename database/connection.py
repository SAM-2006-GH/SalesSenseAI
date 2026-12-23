import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url

# Load local .env settings
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path, override=False)

# First priority: Streamlit Cloud Secrets
try:
    database_url = st.secrets.get("DATABASE_URL")
except Exception:
    database_url = None

# Second priority: local environment
if not database_url:
    database_url = os.getenv("DATABASE_URL")

if database_url:
    database_url = make_url(database_url)

    if database_url.drivername == "postgresql":
        database_url = database_url.set(
            drivername="postgresql+psycopg"
        )

    print("DATABASE SOURCE: DATABASE_URL")
    print("DATABASE HOST:", database_url.host)
    print("DATABASE NAME:", database_url.database)

else:
    # Local PostgreSQL fallback
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME")

    if not all([db_user, db_password, db_host, db_name]):
        raise RuntimeError(
            "Database credentials missing. "
            "Configure DATABASE_URL in Streamlit Secrets."
        )

    database_url = URL.create(
        drivername="postgresql+psycopg",
        username=db_user,
        password=db_password,
        host=db_host,
        port=int(db_port),
        database=db_name
    )

    print("DATABASE SOURCE: LOCAL ENVIRONMENT")
    print("DATABASE HOST:", db_host)
    print("DATABASE NAME:", db_name)

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_recycle=300
)

def test_connection():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("DATABASE CONNECTION SUCCESSFUL")
        return True

    except Exception as e:
        print("DATABASE CONNECTION FAILED:", str(e))
        return False
