
import os

from dotenv import load_dotenv
from pinecone import Pinecone


# ----------------------------------
# 1. Load Environment Variables
# ----------------------------------

load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")


# Validate environment variables.
if not PINECONE_API_KEY:
    raise RuntimeError(
        "PINECONE_API_KEY is missing from .env"
    )

if not PINECONE_INDEX_NAME:
    raise RuntimeError(
        "PINECONE_INDEX_NAME is missing from .env"
    )


# ----------------------------------
# 2. Initialize Pinecone Client
# ----------------------------------

pc = Pinecone(
    api_key=PINECONE_API_KEY
)


# ----------------------------------
# 3. Test Pinecone Connection
# ----------------------------------

def test_pinecone_connection():
    """Check connection and list available indexes."""

    indexes = pc.indexes.list()

    index_names = [
        index.name for index in indexes
    ]

    print("Pinecone connection successful!")
    print("Available indexes:", index_names)


# ----------------------------------
# 4. Create Pinecone Index
# ----------------------------------

def create_pinecone_index():
    """Create the index if it does not already exist."""

    index_name = PINECONE_INDEX_NAME

    existing_indexes = [
        index.name for index in pc.indexes.list()
    ]

    # Avoid creating duplicate indexes.
    if index_name in existing_indexes:
        print(f"Index '{index_name}' already exists!")
        return

    # Create serverless index.
    pc.indexes.create(
        name=index_name,

        schema={
            "fields": {
                "embedding": {
                    "type": "dense_vector",
                    "dimension": 384,
                    "metric": "cosine"
                }
            }
        },

        deployment={
            "deployment_type": "managed",
            "cloud": "aws",
            "region": "us-east-1"
        }
    )

    print(f"Index '{index_name}' created successfully!")


# ----------------------------------
# 5. Describe Pinecone Index
# ----------------------------------

def describe_pinecone_index():
    """Display the index configuration and status."""

    index_description = pc.describe_index(
        PINECONE_INDEX_NAME
    )

    print("\nIndex details:")
    print("Name:", index_description.name)
    print("Host:", index_description.host)
    print("Status:", index_description.status)

    print("Dimension:", index_description.dimension)
    print("Metric:", index_description.metric)


# ----------------------------------
# 6. Main Execution
# ----------------------------------

if __name__ == "__main__":

    test_pinecone_connection()

    create_pinecone_index()

    describe_pinecone_index()
