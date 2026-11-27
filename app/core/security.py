
import os
import hashlib
import hmac

from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv


# Load environment variables from .env
load_dotenv()


SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)


# ----------------------------------
# 1. Verify Password
# ----------------------------------

def verify_password(
    plain_password: str,
    stored_password_hash: str
) -> bool:

    try:
        algorithm, iterations, salt, stored_hash = (
            stored_password_hash.split("$")
        )

        if algorithm != "pbkdf2_sha256":
            return False

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            plain_password.encode("utf-8"),
            salt.encode("utf-8"),
            int(iterations)
        ).hex()

        return hmac.compare_digest(
            calculated_hash,
            stored_hash
        )

    except (ValueError, TypeError):
        return False


# ----------------------------------
# 2. Create JWT Access Token
# ----------------------------------

def create_access_token(
    user_id: int,
    expires_delta: timedelta | None = None
) -> str:

    if not SECRET_KEY:
        raise RuntimeError(
            "SECRET_KEY is missing from the .env file"
        )

    expire = datetime.now(timezone.utc) + (
        expires_delta
        or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    payload = {
        "sub": str(user_id),
        "exp": expire
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


# ----------------------------------
# 3. Decode and Validate JWT Token
# ----------------------------------

def decode_access_token(token: str) -> dict:

    if not SECRET_KEY:
        raise RuntimeError(
            "SECRET_KEY is missing from the .env file"
        )

    payload = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    return payload
