
from app.rag.vector_store import get_vector_store


def retrieve_relevant_chunks(
    question: str,
    repository_id: str,
    k: int = 5
) -> list[dict]:

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(
    query=question,
    k=k,
    filter={
        "repository_id": repository_id.lower()
    }
)

    retrieved_chunks = []

    print("\n" + "=" * 60)
    print("CODEMIND AI - RETRIEVAL DEBUG")
    print("=" * 60)

    for index, (document, score) in enumerate(results, start=1):

        print(f"\nCHUNK {index}")
        print(f"File: {document.metadata.get('file_path')}")
        print(f"Lines: {document.metadata.get('start_line')} - "
              f"{document.metadata.get('end_line')}")
        print(f"Distance: {score}")
        print("-" * 40)
        print(document.page_content[:500])

        retrieved_chunks.append({
    "content": document.page_content,
    "file_path": document.metadata.get("file_path"),
    "start_line": document.metadata.get("start_line"),
    "end_line": document.metadata.get("end_line"),
    "chunk_index": document.metadata.get("chunk_index"),
    "score": float(score)
})

    return retrieved_chunks
