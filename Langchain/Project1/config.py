import os
from dotenv import load_dotenv

load_dotenv()  # Loads the .env file

api_key = os.getenv("OPENAI_API_KEY")
hugging_face_key = os.getenv("HF_API_KEY")
groq_api_key = os.getenv("GROQ_API_KEY")
tavily_api_key = os.getenv("TAVILY_API_KEY")

