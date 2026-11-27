
from pathlib import Path

from app.db.database import SessionLocal
from app.models import Document


BASE_DIR = Path(__file__).resolve().parents[2]


def fix_duplicate():
    db = SessionLocal()

    try:
        original = db.query(Document).filter_by(
            filename="technical_dependencies.md"
        ).first()

        duplicate = db.query(Document).filter_by(
            filename="duplicate_payment_notes.md"
        ).first()

        if not original or not duplicate:
            raise ValueError("Required documents were not found.")

        # Copy the exact original content.
        duplicate.content = original.content

        # Update the physical Markdown file too.
        duplicate_path = BASE_DIR / duplicate.file_path
        duplicate_path.write_text(
            original.content,
            encoding="utf-8"
        )

        db.commit()

        print("Duplicate content created successfully!")
        print("Original:", original.filename)
        print("Duplicate:", duplicate.filename)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    fix_duplicate()
