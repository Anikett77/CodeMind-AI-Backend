
from app.rag.vector_store import get_vector_store


def retrieve_relevant_chunks(
    question: str,
    repository_id: str,
    k: int = 5,
) -> list[dict]:

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(
        query=question,
        k=k,
        filter={
            "repository_id": repository_id.lower()
        },
    )

    retrieved_chunks = []

    for document, score in results:
        retrieved_chunks.append({
            "content": document.page_content,
            "file_path": document.metadata.get("file_path"),
            "start_line": document.metadata.get("start_line"),
            "end_line": document.metadata.get("end_line"),
            "chunk_index": document.metadata.get("chunk_index"),
            "score": float(score),
        })

    return retrieved_chunks
