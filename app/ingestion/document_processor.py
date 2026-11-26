
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def convert_files_to_documents(files: list[dict]) -> list[Document]:
    documents = []

    for file in files:
        document = Document(
            page_content=file["content"],
            metadata={
                "file_path": file["path"],
                "file_size": file["size"],
            }
        )

        documents.append(document)

    return documents



def split_documents(documents: list[Document]) -> list[Document]:
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", " ", ""],
        add_start_index=True
    )

    chunks = []

    for document in documents:
        content = document.page_content

        split_data = text_splitter.create_documents(
            [content],
            metadatas=[document.metadata]
        )

        for chunk in split_data:
            start_index = chunk.metadata["start_index"]
            end_index = start_index + len(chunk.page_content)

            start_line = content.count("\n", 0, start_index) + 1
            end_line = content.count("\n", 0, end_index) + 1

            chunk.metadata.update({
                "start_line": start_line,
                "end_line": end_line
            })

            chunks.append(chunk)

    return chunks
