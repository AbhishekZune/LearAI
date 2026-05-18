from fastapi import FastAPI
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser
from langserve import add_routes

import os
from dotenv import load_dotenv
load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")
model = ChatGroq(model="llama-3.1-8b-instant",groq_api_key=groq_api_key)

#create prompt template 
system_message = "Translate the following into {language}"
prompt_template = ChatPromptTemplate.from_messages([
    ('system', system_message),
    ('user', '{message}')
])

parser = StrOutputParser()

#create Chain
chain = prompt_template | model | parser

#add definition
app = FastAPI(title = "Langchain Serve",
              version="1.0",
              description="A simple langchain serve API"
              )

## adding chain routes
add_routes(
    app,
    chain,
    path="/chain"
)

if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="127.0.0.1", port=8000)