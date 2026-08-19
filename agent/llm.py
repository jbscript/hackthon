import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

def get_llm():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        print("Warning: OPENAI_API_KEY is not configured in .env.")
        # Return ChatOpenAI instance initialized with dummy key if needed or raise notice
        return ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key="sk-placeholder")
    
    model_name = os.getenv("OPENAI_MODEL", "gpt-4o")
    return ChatOpenAI(model=model_name, temperature=0)
