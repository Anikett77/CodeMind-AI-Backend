
from app.rag.embedding_service import get_embedding_model

embeddings = get_embedding_model()

text = "User authentication using username and password"

vector = embeddings.embed_query(text)

print("Vector dimensions:", len(vector))
print("First 10 values:", vector[:10])
