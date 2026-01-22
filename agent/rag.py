import json
import os

class PregnancyRAG:
    def __init__(self):
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(BASE_DIR, "pregnancy_knowledge.json")

        with open(file_path, "r", encoding="utf-8") as f:
            self.knowledge = json.load(f)

    def get_week_knowledge(self, week: int):
        if week <= 12:
            return self.knowledge["1-12"]
        elif week <= 27:
            return self.knowledge["13-27"]
        else:
            return self.knowledge["28-40"]
