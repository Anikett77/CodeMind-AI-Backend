
from app.rag.llm_service import get_llm


llm = get_llm()

response = llm.invoke(
    "Explain what Python is in two sentences."
)

print("\nLLM RESPONSE")
print("-" * 40)
print(response.content)
