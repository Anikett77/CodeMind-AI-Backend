
from app.ingestion.document_processor import (
    convert_files_to_documents,
    split_documents
)

sample_files = [
    {
        "path": "auth.py",
        "content": "\n".join(
            [f"def function_{i}():\n    return {i}" for i in range(100)]
        ),
        "size": 2000
    }
]

documents = convert_files_to_documents(sample_files)

chunks = split_documents(documents)

print("Total documents:", len(documents))
print("Total chunks:", len(chunks))

for index, chunk in enumerate(chunks):
    print(f"\nChunk {index + 1}")
    print("File:", chunk.metadata["file_path"])
    print("Content length:", len(chunk.page_content))
    print("Start line:", chunk.metadata["start_line"])
    print("End line:", chunk.metadata["end_line"])
    print("Preview:", chunk.page_content[:100])

