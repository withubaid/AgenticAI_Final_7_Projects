from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_FILE = BASE_DIR / "knowledge_base" / "information.txt"
DB_DIR = BASE_DIR / "chroma_db"


def create_vectorstore():
    text = KNOWLEDGE_FILE.read_text(encoding="utf-8")

    document = Document(page_content=text)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents([document])

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(DB_DIR)
    )

    return vectorstore


def get_retriever():
    if DB_DIR.exists() and any(DB_DIR.iterdir()):
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        vectorstore = Chroma(
            persist_directory=str(DB_DIR),
            embedding_function=embeddings
        )
    else:
        vectorstore = create_vectorstore()

    return vectorstore.as_retriever(search_kwargs={"k": 3})