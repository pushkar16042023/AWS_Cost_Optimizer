import os
from dotenv import load_dotenv

load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://cloudsavvy:password123@localhost:5432/cloudsavvy_db"
)

if not AWS_ACCESS_KEY_ID or not AWS_SECRET_ACCESS_KEY:
    print("⚠️ AWS credentials not set")

print("✅ Config loaded")