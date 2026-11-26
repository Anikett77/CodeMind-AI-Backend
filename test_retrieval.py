
from app.rag.retrieval_service import retrieve_relevant_chunks


question = "What does this repository contain?"

results = retrieve_relevant_chunks(
    question=question,
    repository_id="octocat/hello-world",
    k=5
)

print("\nRETRIEVAL RESULTS")
print("-" * 50)

if not results:
    print("No relevant chunks found.")

for index, chunk in enumerate(results, start=1):
    print(f"\nChunk {index}")
    print("File:", chunk["file_path"])
    print("Lines:", chunk["start_line"], "-", chunk["end_line"])
    print("Content:", chunk["content"])
