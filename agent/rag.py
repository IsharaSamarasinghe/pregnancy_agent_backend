import json
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class PregnancyRAG:
    def __init__(self, path="data/pregnancy_knowledge.json"):
        with open(path, "r", encoding="utf-8") as f:
            self.knowledge = json.load(f)

        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def get_relevant_knowledge(self, week: int):
        """
        Simple rule-based retrieval
        """
        if week <= 12:
            return self.knowledge[0]["content"]
        elif week <= 27:
            return self.knowledge[1]["content"]
        else:
            return self.knowledge[2]["content"]

    def generate_advice(self, week: int):
        context = self.get_relevant_knowledge(week)

        prompt = f"""
        You are a pregnancy health assistant.
        Pregnancy week: {week}

        Knowledge:
        {context}

        Give short, caring advice for today.
        """

        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=120
        )

        return response.choices[0].message.content
