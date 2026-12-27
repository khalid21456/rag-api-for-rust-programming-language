from vectorstore import get_vectorstore
from chunks import chunks 

ids = [f"{c.metadata.get('source', 'doc')}:{i}" for i, c in enumerate(chunks)]
get_vectorstore().add_documents(chunks, ids=ids)