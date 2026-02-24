import os
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv

load_dotenv()

def load_documents(docs_path="docs_1"):
    print(f"Loading documents from {docs_path}")
    if not os.path.exists(docs_path):
        raise FileNotFoundError(f"Directory {docs_path} does not exist")
    
    loader=DirectoryLoader(path=docs_path,glob="*.txt",loader_cls=TextLoader)

    documents=loader.load()

    if len(documents)==0:
        raise FileNotFoundError(f"No documents found in {docs_path}")
    
    for i, doc in enumerate(documents[:2]):
        print(f"\nDocument {i+1}:")
        print(f"Source:{doc.metadata['source']}")
        print(f"content length: {len(doc.page_content)} characters")
        print(f"content preview: {doc.page_content[:100]}")
        print(f"metadata: {doc.metadata}")

    return documents

def split_documents(documents, chunk_size=800, chunk_overlap=100):
    print("Splitting documents using semantic-aware RecursiveCharacterTextSplitter")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""]
    )

    all_chunks = []

    for doc in documents:
        source = doc.metadata["source"]

        filename = os.path.basename(source)
        patient_id = os.path.splitext(filename)[0]

        chunks = text_splitter.split_documents([doc])

        for chunk in chunks:
            chunk.metadata["patient_id"] = patient_id
            all_chunks.append(chunk)

    print(f"Total chunks created: {len(all_chunks)}")
    return all_chunks

def create_vector_store(chunks,persist_directory="db/chroma_db"):
    print("Creating embeddings and storing in Chroma DB")
    embedding_model=OllamaEmbeddings(model="mxbai-embed-large")

    print("---Creating Chroma vector store---")
    vectorstore=Chroma.from_documents(documents=chunks,embedding=embedding_model,persist_directory=persist_directory,collection_metadata={"hnsw:space":"cosine"})
    print("---Finished creating Chroma vector store---")

    print(f"Vector store created and saved to {persist_directory}")
    return vectorstore

def main():
    documents=load_documents(docs_path="docs")

    chunks=split_documents(documents)

    vectorstore=create_vector_store(chunks)


if __name__=="__main__":
    main()


