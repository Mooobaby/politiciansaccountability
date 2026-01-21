from qdrant_client import QdrantClient
import os

QDRANT_PATH = os.path.join(os.path.dirname(__file__), "../qdrant/storage")
client = QdrantClient(path=QDRANT_PATH)

print("Client type:", type(client))
print("Has search?", hasattr(client, 'search'))
print("Has query_points?", hasattr(client, 'query_points'))
# print("Dir:", dir(client))
