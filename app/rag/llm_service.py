import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv(override=True)


def get_llm():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found")

    return ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0.1,
        api_key=api_key,
        timeout=30,
        max_retries=0
    )