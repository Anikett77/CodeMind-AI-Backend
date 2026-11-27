
from langchain_core.prompts import ChatPromptTemplate

from app.rag.retrieval_service import retrieve_relevant_chunks
from app.rag.llm_service import get_llm


PROMPT_TEMPLATE = """
You are CodeMind AI, an expert codebase analysis assistant.

Your job is to answer questions about a GitHub repository
using only the retrieved source code and documentation.

STRICT RULES:

1. Never invent function names, variables, files, API routes,
   request payloads, or implementation details.

2. Every implementation claim must be supported by the
   retrieved context.

3. Distinguish between:
   - VERIFIED: Directly visible in the retrieved code.
   - INFERRED: A reasonable conclusion from multiple
     retrieved sources.
   - NOT FOUND: Information unavailable in the context.

4. Never describe an inferred implementation as verified.

5. If a function calls another function whose implementation
   is not available, explain what is visible and explicitly
   mention that the called function's implementation
   was not retrieved.

6. Do not assume behavior from filenames, README descriptions,
   library names, or common programming conventions.

7. For every important implementation claim, cite:
   - Exact file path
   - Retrieved line range

8. Only cite files that actually appear in the provided context.
   Do not generate references to unrelated files.

9. If the retrieved context is insufficient, clearly explain
   what additional source code is needed.

10. Prefer precise, concise explanations over long speculative
    descriptions.

REPOSITORY CONTEXT:

{context}

USER QUESTION:

{question}

ANSWER FORMAT:

## Explanation

Provide a clear step-by-step explanation.

## Verified implementation

List the implementation details directly supported by code.

## Inferences and missing information

Clearly separate reasonable inferences from unavailable details.

## Sources

List only relevant retrieved source files and line ranges.
"""



def ask_repository_question(
    question: str,
    repository_id: str,
    k: int = 5
) -> dict:

    # 1. Retrieve relevant code chunks
    chunks = retrieve_relevant_chunks(
        question=question,
        repository_id=repository_id,
        k=k
    )

    # 2. Handle empty retrieval
    if not chunks:
        return {
            "answer": (
                "I couldn't find relevant code in this repository "
                "to answer your question."
            ),
            "sources": []
        }

    # 3. Prepare context
    context_parts = []

    for chunk in chunks:
        context_parts.append(
            f"""
File: {chunk['file_path']}
Lines: {chunk['start_line']} - {chunk['end_line']}

Code:
{chunk['content']}
"""
        )

    context = "\n\n".join(context_parts)

    # 4. Create prompt
    prompt = ChatPromptTemplate.from_template(
        PROMPT_TEMPLATE
    )

    # 5. Initialize LLM
    llm = get_llm()

    # 6. Generate answer
    chain = prompt | llm

    response = chain.invoke({
        "context": context,
        "question": question
    })

    # 7. Prepare sources
    # 7. Prepare sources
    sources = []
    seen_sources = set()

    for chunk in chunks:
        source_key = (
            chunk["file_path"],
            chunk["start_line"],
            chunk["end_line"]
        )

        if source_key not in seen_sources:
            seen_sources.add(source_key)

            sources.append({
                "file_path": chunk["file_path"],
                "start_line": chunk["start_line"],
                "end_line": chunk["end_line"]
            })

    # 8. Return response
    return {
        "answer": response.content,
        "sources": sources
    }