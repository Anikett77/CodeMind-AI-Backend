
from langchain_core.documents import Document
from app.rag.vector_store import get_vector_store

vector_store = get_vector_store()

documents = [
    Document(
        page_content="def login_user(username, password): authenticate_user(username, password)",
        metadata={"file_path": "auth.py", "start_line": 1, "end_line": 2}
    ),
    Document(
        page_content="def connect_database(): establish MongoDB connection",
        metadata={"file_path": "database.py", "start_line": 1, "end_line": 2}
    )
]

ids = ["auth_test_1", "database_test_1"]

vector_store.add_documents(
    documents=documents,
    ids=ids
)

print("Documents stored successfully!")

results = vector_store.similarity_search(
    "Where is user authentication implemented?",
    k=2
)

for result in results:
    print("\nFile:", result.metadata["file_path"])
    print("Content:", result.page_content)
