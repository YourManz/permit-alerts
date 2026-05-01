import os
from dotenv import load_dotenv

load_dotenv()


def assert_env(*names: str) -> None:
    missing = [n for n in names if not os.getenv(n)]
    if missing:
        raise EnvironmentError(f"Missing required env vars: {', '.join(missing)}")


def db_path() -> str:
    return os.getenv("DB_PATH", "./data/permits.db")


def resend_api_key() -> str | None:
    return os.getenv("RESEND_API_KEY")


def from_email() -> str:
    return os.getenv("FROM_EMAIL", "alerts@yourdomain.com")


def stripe_secret_key() -> str | None:
    return os.getenv("STRIPE_SECRET_KEY")


def stripe_webhook_secret() -> str | None:
    return os.getenv("STRIPE_WEBHOOK_SECRET")


def socrata_app_token() -> str | None:
    return os.getenv("SOCRATA_APP_TOKEN")
