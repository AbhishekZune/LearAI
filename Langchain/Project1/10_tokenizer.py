from transformers import GPT2LMHeadModel, GPT2Tokenizer
import torch

# Load model and tokenizer
model_name = "gpt2"
tokenizer = GPT2Tokenizer.from_pretrained(model_name)
model = GPT2LMHeadModel.from_pretrained(model_name)

# Fix pad_token_id (GPT2 has no pad token by default)
model.config.pad_token_id = tokenizer.eos_token_id

# Prompt
prompt = "User: Hello world\nAI:"

# Tokenize input
inputs = tokenizer(prompt, return_tensors="pt")
attention_mask = inputs['attention_mask']  # Explicitly set it to avoid warning

# Generate response
outputs = model.generate(
    input_ids=inputs["input_ids"],
    attention_mask=attention_mask,
    do_sample=True,               # <- Required to enable temperature, top_p, etc.
    max_new_tokens=50,
    temperature=0.7,
    top_k=50,
    top_p=0.95,
    pad_token_id=model.config.pad_token_id
)

# Decode and print output
generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(generated_text)
