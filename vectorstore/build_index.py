import os
import re
from typing import List
from dotenv import load_dotenv
from langchain_core.documents import Document

load_dotenv()

PERSIST_DIR = os.path.join(os.path.dirname(__file__), "chroma_db")
POLICY_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "risk_policy.txt")

_retriever = None

def get_documents_from_policy() -> List[Document]:
    if not os.path.exists(POLICY_FILE):
        return []
    with open(POLICY_FILE, "r", encoding="utf-8") as f:
        text = f.read()

    # Split by section
    raw_sections = re.split(r'\n(?=Section \d+\.\d+:)', text)
    docs = []
    for sec in raw_sections:
        sec = sec.strip()
        if not sec:
            continue
        lines = sec.splitlines()
        first_line = lines[0] if lines else "General Policy"
        sec_num_match = re.search(r'Section \d+\.\d+', first_line)
        sec_label = sec_num_match.group(0) if sec_num_match else first_line[:30]
        docs.append(Document(page_content=sec, metadata={"section": sec_label}))
    return docs

def build_index():
    print("Building ChromaDB vector index from risk_policy.txt...")
    docs = get_documents_from_policy()
    if not docs:
        raise ValueError(f"Policy file missing or empty at {POLICY_FILE}")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        raise ValueError("OPENAI_API_KEY is not configured in .env.")

    from langchain_chroma import Chroma
    from langchain_openai import OpenAIEmbeddings

    embeddings = OpenAIEmbeddings()
    db = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        persist_directory=PERSIST_DIR
    )
    print(f"Successfully indexed {len(docs)} policy sections into ChromaDB at {PERSIST_DIR}.")

def get_retriever():
    global _retriever
    if _retriever is not None:
        return _retriever

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        raise ValueError("OPENAI_API_KEY is not configured in .env.")

    from langchain_chroma import Chroma
    from langchain_openai import OpenAIEmbeddings

    db = Chroma(persist_directory=PERSIST_DIR, embedding_function=OpenAIEmbeddings())
    _retriever = db.as_retriever(search_kwargs={"k": 2})
    return _retriever

if __name__ == "__main__":
    build_index()
