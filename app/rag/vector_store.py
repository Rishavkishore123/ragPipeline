
from app.core.pinecone_client import pc, PINECONE_INDEX_NAME
from app.rag.ingestion import load_documents
from app.rag.chunking import split_documents
from app.rag.embeddings import generate_embeddings


NAMESPACE = "comzent-documents"


def store_embeddings():
    # 1. Load documents
    documents = load_documents()

    # 2. Split documents into chunks
    chunks = split_documents(documents)

    # 3. Generate embeddings
    embedded_chunks = generate_embeddings(chunks)

    if not embedded_chunks:
        print("No embeddings found to upload.")
        return

    # 4. Prepare Pinecone records
    records = []

    for chunk in embedded_chunks:
        record = {
            "_id": chunk["chunk_id"],

            # Named dense vector field from our index schema
            "embedding": chunk["embedding"],

            # Document content and citation metadata
            "content": chunk["content"],
            "document_id": chunk["document_id"],
            "organization_id": chunk["organization_id"],
            "project_id": chunk["project_id"],
            "filename": chunk["filename"],
            "version": chunk["version"],
            "chunk_index": chunk["chunk_index"],
            "organization": chunk["organization"],
            "project": chunk["project"]
        }

        records.append(record)

    # 5. Connect to existing Pinecone index
    index = pc.index(name=PINECONE_INDEX_NAME)

    # 6. Upload records
    response = index.documents.upsert(
        namespace=NAMESPACE,
        documents=records
    )

    print("\nPinecone upload completed!")
    print("Total chunks prepared:", len(records))
    print("Pinecone response:", response)


if __name__ == "__main__":
    store_embeddings()
