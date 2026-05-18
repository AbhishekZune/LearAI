from transformers import pipeline
from langchain_core.prompts import ChatPromptTemplate , MessagesPlaceholder
from langchain_core.messages import HumanMessage

model= pipeline("text-generation", model="gpt2")

prompt_template = ChatPromptTemplate([
    ("system" , "Hi ! you are good assistant"),
    MessagesPlaceholder("msg")
])

format_txt = prompt_template.format(msg  = [HumanMessage(content="heyy yaa! How are you?")])

response = model(format_txt)

print(response[0]['generated_text'])