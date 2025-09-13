from pymongo import MongoClient
from app import config


client = MongoClient(config.MONGO_URI)
db = client[config.DB_NAME]


users_collection = db["users"]
