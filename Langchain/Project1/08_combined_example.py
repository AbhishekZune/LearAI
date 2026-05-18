from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore

embedders = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

raw_documents = TextLoader("info.txt").load()
text_splitter  = CharacterTextSplitter(chunk_size=10,chunk_overlap=0)
documents = text_splitter.split_documents(raw_documents)

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
vector_store= InMemoryVectorStore(embedding=embeddings)

vector_store.add_documents(documents)

query = "What did the president say about Ketanji Brown Jackson"
docs = vector_store.similarity_search(query)
print(docs[0].page_content)