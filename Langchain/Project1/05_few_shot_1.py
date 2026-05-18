from langchain_core.prompts import PromptTemplate
from langchain_core.prompts import FewShotPromptTemplate
from transformers import pipeline

model = pipeline("text-generation" , model="gpt2")

# example_prompt = PromptTemplate.from_template("Question: {question}\n{answer}")

examples = [
    {
        "Player" : "Sachin Tendulkar",
        "Country" : "India",
        "Sport" : "Cricket",
        "Century" : 100,
        "Role" : "Batsman"
    },
    {
        "Player" : "Virat Kohli",
        "Country" : "India",
        "Sport" : "Cricket",
        "Century" : 51,
        "Role" : "Batsman"
    }
]

example_prompt = PromptTemplate(
    inputs_variables = [ "Player","Country"],
    template = "Player : {Player} \n {Country}"
)

# print(example_prompt.format(**example[0]))

prompt = FewShotPromptTemplate(
    examples=examples,
    example_prompt=example_prompt,
    suffix="Question: {input}",
    input_variables=["input"],
)

inp = prompt.format(input = "Rohit Sharma")

print(model(inp))
