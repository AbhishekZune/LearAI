from transformers import pipeline
from langchain.prompts import PromptTemplate  # ✅ Correct import

# Proper way to create a PromptTemplate
prompt_template = PromptTemplate.from_template("Tell me a joke about {topic}")

# Format the template with input
formatted_prompt = prompt_template.format(topic="cats")

# Load the model from Hugging Face Transformers
model = pipeline("text-generation", model="gpt2")

# Generate text from the model
response = model(formatted_prompt, max_new_tokens=50, num_return_sequences=1)

# Print the generated response
print(response[0]["generated_text"])
