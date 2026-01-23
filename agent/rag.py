import json
import os

class PregnancyRAG:
    def __init__(self, filename="pregnancy_knowledge.json"):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(base_dir, filename)

        with open(file_path, "r", encoding="utf-8") as f:
            self.knowledge = json.load(f)

    def get_week_knowledge(self, week: int):
        return self.knowledge.get("weeks", {}).get(str(week), {})

    def get_topic_knowledge(self, topic: str):
        return self.knowledge.get("topics", {}).get(topic, {})

    def get_general(self):
        return self.knowledge.get("general", {})
