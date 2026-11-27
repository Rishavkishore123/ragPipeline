
from app.db.database import Base, engine

# Import all models so SQLAlchemy registers their tables.
from app.models import (
    Organization,
    User,
    Project,
    ProjectMembership,
    Task,
    Document,
    ActionPreview,
)


def create_tables():
    print("Creating database tables...")

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")


if __name__ == "__main__":
    create_tables()
