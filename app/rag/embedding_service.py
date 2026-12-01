
import os
from functools import lru_cache

from langchain_huggingface import HuggingFaceEndpointEmbeddings


@lru_cache(maxsize=1)
def get_embedding_model():

    api_token = os.getenv("HUGGINGFACEHUB_API_TOKEN")

    if not api_token:
        raise ValueError(
            "HUGGINGFACEHUB_API_TOKEN not found"
        )

    embeddings = HuggingFaceEndpointEmbeddings(
        model="sentence-transformers/all-MiniLM-L6-v2",
        task="feature-extraction",
        huggingfacehub_api_token=api_token,
    )

    return embeddings
