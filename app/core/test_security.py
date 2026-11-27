
from app.db.database import SessionLocal
from app.models import User
from app.core.security import (
    verify_password,
    create_access_token,
    decode_access_token,
)


db = SessionLocal()

try:
    user = db.query(User).filter_by(
        email="admin@comzent.demo"
    ).first()

    if not user:
        raise ValueError("Demo admin user not found")

    # Test password
    password_valid = verify_password(
        "DemoPass123!",
        user.password_hash
    )

    print("Password verification:", password_valid)

    # Create JWT
    token = create_access_token(user.id)

    print("JWT generated successfully!")

    # Decode JWT
    payload = decode_access_token(token)

    print("Decoded user ID:", payload["sub"])

finally:
    db.close()
