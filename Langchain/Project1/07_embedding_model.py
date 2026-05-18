from langchain_community.embeddings import HuggingFaceEmbeddings

# Example using a Sentence-Transformers model
model_name = "sentence-transformers/all-MiniLM-L6-v2"

embeddings = HuggingFaceEmbeddings(model_name=model_name)


text = "LangChain and Hugging Face are great for NLP tasks."
embedding_vector = embeddings.embed_query(text)
# print(embedding_vector)

print(f"Vector size: {len(embedding_vector)}")