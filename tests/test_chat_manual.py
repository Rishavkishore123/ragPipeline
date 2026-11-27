
from app.db.database import SessionLocal
from app.models import User
from app.services.chat_service import chat_with_assistant


def main():

    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.email == "alice@organization-a.demo"
        ).first()

        question = (
            "What is the current status of the Riverside project? "
            "What is blocking progress, and is the revised "
            "completion date confirmed?"
        )

        result = chat_with_assistant(
            question=question,
            user=user,
            db=db
        )

        print("\nQUESTION:")
        print(result["question"])

        print("\nAI ANSWER:")
        print(result["answer"])

        print("\nSOURCES:")

        for source in result["sources"]:
            print(source)

        print("\nRetrieved chunks:", result["retrieved_chunks"])

    finally:
        db.close()


if __name__ == "__main__":
    main()
