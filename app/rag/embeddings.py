
from sentence_transformers import SentenceTransformer


# Load the embedding model.
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


def generate_embeddings(chunks):
    """
    Generate embeddings for document chunks.

    Returns the original chunks with their embeddings.
    """

    if not chunks:
        return []

    # Extract text from each chunk.
    texts = [
        chunk["content"]
        for chunk in chunks
    ]

    # Convert text into numerical vectors.
    vectors = model.encode(
        texts,
        show_progress_bar=True,
        normalize_embeddings=True
    )

    # Attach each vector to its corresponding chunk.
    embedded_chunks = []

    for chunk, vector in zip(chunks, vectors):
        chunk_with_embedding = {
            **chunk,
            "embedding": vector.tolist()
        }

        embedded_chunks.append(chunk_with_embedding)

    return embedded_chunks


if __name__ == "__main__":

    from app.rag.ingestion import load_documents
    from app.rag.chunking import split_documents

    documents = load_documents()

    chunks = split_documents(documents)

    embedded_chunks = generate_embeddings(chunks)

    print("\nEmbedding generation completed!")
    print("Total chunks:", len(embedded_chunks))

    if embedded_chunks:
        first_embedding = embedded_chunks[0]["embedding"]

        print("Embedding dimensions:", len(first_embedding))
        print("First 5 values:", first_embedding[:5])
