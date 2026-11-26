
from app.rag.embedding_service import get_embedding_model
import numpy as np

embeddings = get_embedding_model()

sentences = [
    "How does user authentication work?",
    "Explain the login process for a user.",
    "How can I cook pasta?"
]

vectors = embeddings.embed_documents(sentences)

similarity_1 = np.dot(vectors[0], vectors[1])
similarity_2 = np.dot(vectors[0], vectors[2])

print("Authentication vs Login:", similarity_1)
print("Authentication vs Cooking:", similarity_2)
