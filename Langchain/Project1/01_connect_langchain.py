from transformers import pipeline

# Use a supported model like GPT-2
model = pipeline("text-generation", model="gpt2")


# Generate text
response = model("What is capital of India?", num_return_sequences=1)

print(response)