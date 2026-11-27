
from app.db.database import SessionLocal
from app.models import User
from app.rag.retrieval import (
    get_user_project_ids,
    retrieve_chunks
)


def test_user(email, question):
    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.email == email
        ).first()

        if not user:
            print(f"\nUser not found: {email}")
            return

        allowed_projects = get_user_project_ids(db, user)

        print("\n--------------------------------")
        print("User:", user.email)
        print("Role:", user.role)
        print("Allowed project IDs:", allowed_projects)

        results = retrieve_chunks(
            question=question,
            user=user,
            db=db,
            top_k=5
        )

        print("\nRetrieved chunks:", len(results))

        for result in results:
            print("\nFile:", result["filename"])
            print("Project ID:", result["project_id"])
            print("Version:", result["version"])
            print("Score:", result["score"])
            print("Content:", result["content"][:200])

            # Verify that no unauthorized project was returned.
            assert result["project_id"] in allowed_projects

        print("\nPermission check passed!")

    finally:
        db.close()


if __name__ == "__main__":
    
    # question = "What is the current project status and what is blocking progress?"
    question = "Tell me about the Finance System project, its financial reports and current status."

    # Test employee access.
    test_user(
        "alice@organization-a.demo",
        question
    )

    # Test global admin access.
    test_user(
        "admin@comzent.demo",
        question
    )
