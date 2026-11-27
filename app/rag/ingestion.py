
from pathlib import Path

from app.db.database import SessionLocal
from app.models import Document


# Project root directory.
BASE_DIR = Path(__file__).resolve().parents[2]


def load_documents():
    """
    Load active documents using their SQLite records.

    Include database metadata for citations
    and permission-aware retrieval.
    """

    documents = []

    db = SessionLocal()

    try:
        # Fetch active document records.
        document_records = (
            db.query(Document)
            .filter(Document.status == "active")
            .all()
        )

        for record in document_records:

            # Resolve the stored relative file path.
            file_path = BASE_DIR / Path(record.file_path)

            try:
                # Read document content.
                content = file_path.read_text(
                    encoding="utf-8"
                )

                # Skip empty documents.
                if not content.strip():
                    continue

                # Extract organization and project names.
                relative_path = Path(record.file_path)

                organization = relative_path.parts[1]
                project = relative_path.parts[2]

                document = {
                    "document_id": record.id,
                    "organization_id": record.organization_id,
                    "project_id": record.project_id,
                    "filename": record.filename,
                    "file_path": record.file_path,
                    "version": record.version,
                    "organization": organization,
                    "project": project,
                    "content": content
                }

                documents.append(document)

            except (OSError, UnicodeDecodeError) as error:
                print(
                    f"Could not read {record.filename}: {error}"
                )

    finally:
        db.close()

    return documents


if __name__ == "__main__":

    loaded_documents = load_documents()

    print("\nDocument ingestion completed!")
    print("Total documents loaded:", len(loaded_documents))

    for document in loaded_documents:
        print(
            f"ID: {document['document_id']} | "
            f"Organization: {document['organization_id']} | "
            f"Project: {document['project_id']} | "
            f"File: {document['filename']} | "
            f"Version: {document['version']}"
        )
