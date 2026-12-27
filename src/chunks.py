from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from text_splitter import text_splitter

pdf_file = Path(__file__).parent / "resources" / "rust_programming_language.pdf"

pdf_loader = PyPDFLoader(pdf_file)

chunks = pdf_loader.load_and_split(text_splitter)