from pathlib import Path

from langchain_chroma import Chroma
from embeddings import embedding_model  

CHROMA_DIR = Path(__file__).parent / "chroma_db"

def get_vectorstore() -> Chroma:
    
    return Chroma(
        embedding_function=embedding_model,
        collection_name="Rust",
        persist_directory=str(CHROMA_DIR),
    )