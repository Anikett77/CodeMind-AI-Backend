
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv(override=True)

client = Groq(
    api_key=os.getenv("GROQ_API_KEY"),
    timeout=30,
    max_retries=0
)

try:
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful programming assistant."
            },
            {
                "role": "user",
                "content": "Explain Python in two sentences."
            }
        ],
        temperature=0.1
    )

    print("\nGROQ RESPONSE")
    print("-" * 40)
    print(response.choices[0].message.content)

except Exception as error:
    print(type(error).__name__)
    print(error)
