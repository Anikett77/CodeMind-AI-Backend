
import hashlib

from app.ingestion.document_processor import (
    convert_files_to_documents,
    split_documents,
)
from app.rag.vector_store import get_vector_store


async def index_repository(github_client, github_url: str):

    # 1. Fetch repository files
    result = await github_client.fetch_repository_files(github_url)

    repository = result["repository"]
    repository_id = repository["full_name"].lower()
    files = result["files"]

    # 2. Convert files into documents
    documents = convert_files_to_documents(files)

    # 3. Add repository metadata
    for document in documents:
        document.metadata["repository_id"] = repository_id

    # 4. Split documents into chunks
    chunks = split_documents(documents)

    if not chunks:
        raise ValueError("No indexable code chunks found in repository.")

    # 5. Generate unique IDs and metadata
    ids = []

    for index, chunk in enumerate(chunks):
        chunk.metadata["repository_id"] = repository_id
        chunk.metadata["chunk_index"] = index

        unique_string = (
            f"{repository_id}:"
            f"{chunk.metadata['file_path']}:"
            f"{chunk.metadata['start_line']}:"
            f"{chunk.page_content}"
        )

        chunk_id = hashlib.sha256(
            unique_string.encode("utf-8")
        ).hexdigest()

        ids.append(chunk_id)

    # 6. Connect to ChromaDB
    vector_store = get_vector_store()

    # 7. Delete previous repository index
    vector_store.delete(
        where={"repository_id": repository_id}
    )

    # 8. Add documents in smaller batches
    batch_size = 8

    for start in range(0, len(chunks), batch_size):
        end = start + batch_size

        vector_store.add_documents(
            documents=chunks[start:end],
            ids=ids[start:end],
        )

        print(
            f"Indexed {min(end, len(chunks))}/{len(chunks)} chunks"
        )

    # 9. Return indexing summary
    return {
        "repository": repository["full_name"],
        "repository_id": repository_id,
        "total_files_found": result["total_files_found"],
        "files_downloaded": result["files_downloaded"],
        "total_documents": len(documents),
        "total_chunks": len(chunks),
        "status": "indexed",
    }
