from sqlalchemy import create_engine, text

print("Starting connection test...")

DATABASE_URL = "postgresql://cloudsavvy:password123@127.0.0.1:5432/cloudsavvy_db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"connect_timeout": 5}
)

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))

        print("✅ PostgreSQL connection successful!")
        print(result.scalar())

except Exception as e:
    print(f"❌ Error: {e}")