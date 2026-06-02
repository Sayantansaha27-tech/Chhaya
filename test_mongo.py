import os
import certifi
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.server_api import ServerApi

load_dotenv()

uri = os.environ["MONGODB_URI"]
client = MongoClient(
    uri,
    server_api=ServerApi("1"),
    tlsCAFile=certifi.where(),
)

try:
    result = client.admin.command("ping")
    print("✅ Ping successful:", result)
    print("✅ Databases visible:", client.list_database_names())
except Exception as e:
    print("❌ Connection failed:")
    print(e)
