from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain.schema import Document

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

docs = [
    Document(page_content="Machine learning is great."),
    Document(page_content="Natural language processing is a part of AI."),
    Document(page_content="LangChain provides a framework for LLM apps."),
]

vector_store = InMemoryVectorStore(embedding=embeddings)

vector_store.add_documents(docs)

results = vector_store.similarity_search("What is LangChain?", k=2)

for i, doc in enumerate(results, 1):
    print(f"Result {i}: {doc.page_content}")
    
