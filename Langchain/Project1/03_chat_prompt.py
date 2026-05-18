from transformers import pipeline
from langchain_core.prompts import ChatPromptTemplate

model = pipeline("text-generation", model="gpt2")

prompt_template = ChatPromptTemplate([
    ("system", "You are a doctor"),
    ("user", "Tell me a joke about {topic}")
])

formatted_text = prompt_template.format(topic = "cats")

response = model(formatted_text)
print(response[0]["generated_text"])