from database.connection import test_connection

try:
    test_connection()
    print("PostgreSQL connected successfully!")
except Exception as e:
    print("Database connection failed:", e)