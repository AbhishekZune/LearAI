from transformers import pipeline
import streamlit as st
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.llms import HuggingFacePipeline

model = pipeline("text-generation" , model="gpt2")
llm = HuggingFacePipeline(pipeline=model)

st.title('Celebrity Search Result')

inp_text = st.text_input("Search the name")

first_input_prompt = PromptTemplate(
    input_variables=['name'],
    template="Tell me about {name}"
)

chain = LLMChain(llm=llm, prompt=first_input_prompt, verbose=True)

if inp_text:
    # result = model(inp_text)
    # generated_text = result[0]['generated_text']
    output = chain.run({"name": inp_text})  # input should be dict
    st.write(output)


