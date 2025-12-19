from tinydb import TinyDB

db = TinyDB("database/data.json")

def save_log(data):
    db.insert(data)
