from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams
import os, uuid
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION = os.getenv("QDRANT_COLLECTION")

# Connect to Qdrant with API key
qdrant = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY
)

# Automatically create the collection if it doesn't exist
if COLLECTION not in [c.name for c in qdrant.get_collections().collections]:
    qdrant.recreate_collection(
        collection_name=COLLECTION,
        vectors_config=VectorParams(
            size=384,          # vector size for embeddings
            distance="Cosine"  # similarity metric
        )
    )
    print(f"Collection '{COLLECTION}' created successfully!")
else:
    print(f"Collection '{COLLECTION}' already exists.")

def insert_resume(resume_data: dict, vector: list = None):
    """
    Insert a resume into Qdrant collection.
    If no vector is provided, a zero vector of size 384 is used.
    """
    point = PointStruct(
        id=str(uuid.uuid4()),
        vector=vector if vector else [0]*384,
        payload=resume_data
    )
    qdrant.upsert(collection_name=COLLECTION, points=[point])
    print(f"Inserted resume: {resume_data.get('name', 'Unknown')}")
