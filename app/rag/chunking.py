
# Chunk configuration
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def split_text(text):
    """
    Split text into chunks of approximately 500 characters.
    Preserve paragraph and word boundaries where possible.
    """

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(start + CHUNK_SIZE, text_length)

        # Try to find a natural boundary.
        if end < text_length:
            boundary = max(
                text.rfind("\n\n", start, end),
                text.rfind("\n", start, end),
                text.rfind(" ", start, end)
            )

            # Use the boundary if it is reasonably close.
            if boundary > start + CHUNK_SIZE // 2:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        # Move forward while maintaining overlap.
        next_start = end - CHUNK_OVERLAP

        # Prevent an infinite loop.
        if next_start <= start:
            next_start = end

        start = next_start

    return chunks


def split_documents(documents):
    """
    Split documents into chunks while preserving database metadata.
    """

    all_chunks = []

    for document in documents:

        chunks = split_text(document["content"])

        for index, chunk in enumerate(chunks):

            chunk_data = {
                "chunk_id": (
                    f"document_{document['document_id']}"
                    f"_chunk_{index}"
                ),

                "document_id": document["document_id"],
                "organization_id": document["organization_id"],
                "project_id": document["project_id"],
                "version": document["version"],

                "filename": document["filename"],
                "file_path": document["file_path"],
                "organization": document["organization"],
                "project": document["project"],

                "chunk_index": index,
                "content": chunk
            }

            all_chunks.append(chunk_data)

    return all_chunks


if __name__ == "__main__":

    from app.rag.ingestion import load_documents

    documents = load_documents()
    chunks = split_documents(documents)

    print("\nDocument chunking completed!")
    print("Total documents:", len(documents))
    print("Total chunks:", len(chunks))

    if chunks:
        print("\nFirst chunk metadata:")

        print({
            "chunk_id": chunks[0]["chunk_id"],
            "document_id": chunks[0]["document_id"],
            "organization_id": chunks[0]["organization_id"],
            "project_id": chunks[0]["project_id"],
            "filename": chunks[0]["filename"],
            "version": chunks[0]["version"]
        })
