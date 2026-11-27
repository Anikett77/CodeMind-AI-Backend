
from functools import lru_cache

from langchain_chroma import Chroma
from app.rag.embedding_service import get_embedding_model


@lru_cache(maxsize=1)
def get_vector_store():
    embeddings = get_embedding_model()

    vector_store = Chroma(
        collection_name="codemind_codebase",
        embedding_function=embeddings,
        persist_directory="./chroma_db",
    )

    return vector_store
