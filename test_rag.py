
from app.rag.rag_chain import ask_repository_question


result = ask_repository_question(
    question="What does this repository contain?",
    repository_id="octocat/hello-world",
    k=3
)

print("\nCODEMIND AI RESPONSE")
print("=" * 50)

print("\nANSWER:")
print(result["answer"])

print("\nSOURCES:")
for source in result["sources"]:
    print(
        f"- {source['file_path']} "
        f"(Lines {source['start_line']}-{source['end_line']})"
    )
