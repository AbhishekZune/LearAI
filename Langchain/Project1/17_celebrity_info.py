from config import groq_api_key
import streamlit as st
from langchain.prompts import PromptTemplate
from langchain_groq import ChatGroq
from langchain.chains import LLMChain
from langchain.chains import SequentialChain
from langchain.memory import ConversationBufferMemory
import os
import re

os.environ["GROQ_API_KEY"] = groq_api_key


model = ChatGroq(model="qwen/qwen3-32b")

def remove_think_tags(text):
    """Removes content inside <think>...</think> tags."""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()

st.title('Celebrity Search Result')
inp_name = st.text_input("Enter the name of Celebrity")

#memory
person_memory = ConversationBufferMemory(input_key="name", memory_key="chat_history")
dob_memory = ConversationBufferMemory(input_key="person", memory_key="dob_history")
descr_memory = ConversationBufferMemory(input_key="dob", memory_key="desc_history")


first_prompt_template = PromptTemplate(
    input_variables=['name'],
    template="Tell me about {name} in 50 words"
)

chain = LLMChain(llm = model , prompt = first_prompt_template , verbose = True, output_key="person", memory = person_memory)

second_prompt_template = PromptTemplate(
    input_variables=['person'],
    template="When was {person} born"
)

chain2 = LLMChain(llm= model, prompt = second_prompt_template, verbose = True , output_key= "dob" , memory = dob_memory)


third_prompt_template = PromptTemplate(
    input_variables=['dob'],
    template="Mention 5 major event around {dob}"
)

chain3 = LLMChain(llm = model , prompt = third_prompt_template , verbose = True, output_key="description", memory = descr_memory)


parent_chain = SequentialChain(
    chains=[chain, chain2, chain3],
     input_variables = ["name"],
     output_variables = ["person", "dob", "description"] ,
     verbose = True
    )

if inp_name:
    result = parent_chain({"name" : inp_name})
    # cleaned_content = remove_think_tags(result)
    st.write(result)

    with st.expander("Person Name"):
        st.info(person_memory.buffer)

    with st.expander("DOB"):
        st.info(dob_memory.buffer)

    with st.expander("Major Events"):
        st.info(descr_memory.buffer)