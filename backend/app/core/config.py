import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy.engine import URL

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://admin:Tri0285%40@localhost:5432/ev_maintenance_db")
# Keep local development usable when uvicorn is started without an env file.
JWT_SECRET = os.getenv("JWT_SECRET", "local-development-jwt-secret-change-me")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
MAGIC_LINK_SECRET = os.getenv("MAGIC_LINK_SECRET")
MAGIC_LINK_EXPIRE_SECONDS = int(os.getenv("MAGIC_LINK_EXPIRE_SECONDS", "900"))
MAGIC_LINK_URL = os.getenv("MAGIC_LINK_URL", "ebikecare://auth/verify")
RESEND_API_KEY = os.getenv("RESEND_API_KEY")
RESEND_FROM_EMAIL = os.getenv("RESEND_FROM_EMAIL", "onboarding@resend.dev")
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))
MAX_IMAGE_SIZE_BYTES = int(os.getenv("MAX_IMAGE_SIZE_BYTES", str(5 * 1024 * 1024)))
SEPAY_BANK = os.getenv("SEPAY_BANK", "")
SEPAY_ACCOUNT_NUMBER = os.getenv("SEPAY_ACCOUNT_NUMBER", "")
SEPAY_ACCOUNT_NAME = os.getenv("SEPAY_ACCOUNT_NAME", "")
SEPAY_WEBHOOK_SECRET = os.getenv("SEPAY_WEBHOOK_SECRET", "")
APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
PAYMENT_TEST_MODE = os.getenv(
    "PAYMENT_TEST_MODE",
    "true" if APP_ENV in {"development", "test"} else "false",
).strip().lower() in {
    "1",
    "true",
    "yes",
}

if os.getenv("DATABASE_PASSWORD"):
    DATABASE_URL = URL.create(
        "postgresql+asyncpg",
        username=os.getenv("DATABASE_USER", "datbike"),
        password=os.environ["DATABASE_PASSWORD"],
        host=os.getenv("DATABASE_HOST", "localhost"),
        port=int(os.getenv("DATABASE_PORT", "5432")),
        database=os.getenv("DATABASE_NAME", "datbikecare"),
    ).render_as_string(hide_password=False)
