from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

_rag_instance = None

class SimpleRAG:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def query(self, prompt):
        return {
            "agent_advice": "Drink more water and rest well today."
        }

def get_rag():
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = SimpleRAG()
    return _rag_instance
