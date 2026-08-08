"""
Run this once to create the admin user defined by ADMIN_USERNAME /
ADMIN_PASSWORD in backend/.env.

Usage (from backend/ with venv activated):
    python create_admin.py
"""
from app.database import init_db, SessionLocal
from app import models
from app.auth.auth import hash_password
from app.config import settings


def main():
    init_db()
    db = SessionLocal()
    try:
        existing = db.query(models.User).filter(models.User.username == settings.ADMIN_USERNAME).first()
        if existing:
            print(f"User '{settings.ADMIN_USERNAME}' already exists. Nothing to do.")
            return

        if "PASTE_A_STRONG" in settings.ADMIN_PASSWORD:
            print(
                "WARNING: ADMIN_PASSWORD is still the placeholder value in backend/.env.\n"
                "Edit backend/.env and set a real password, then re-run this script."
            )
            return

        user = models.User(
            username=settings.ADMIN_USERNAME,
            hashed_password=hash_password(settings.ADMIN_PASSWORD),
        )
        db.add(user)
        db.commit()
        print(f"Created admin user: {settings.ADMIN_USERNAME}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
