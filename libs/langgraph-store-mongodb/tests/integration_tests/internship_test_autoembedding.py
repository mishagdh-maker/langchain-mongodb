"""
Corrected version of docs: https://www.mongodb.com/docs/atlas/ai-integrations/langgraph/#mongodb-langgraph-store--long-term-memory-
as brought up in github issue: https://github.com/langchain-ai/langchain-mongodb/issues/361


"""

import os
from time import sleep

from langgraph.store.mongodb import MongoDBStore, create_vector_index_config
from langchain_mongodb.embeddings import AutoEmbeddings

MONGODB_URI = os.environ.get(
    "MONGODB_URI", "mongodb://localhost:27017"
)
DB_NAME = os.environ.get("DB_NAME", "langgraph-store-demo")
COLLECTION_NAME = "semantic_search_autoembedding_example"
INDEX_NAME = "auto_vector_index"

from pymongo import MongoClient
client = MongoClient(MONGODB_URI)
clxn = client[DB_NAME][COLLECTION_NAME]
clxn.drop()

# Vector search index configuration with server-side Automated Embedding
index_config = create_vector_index_config(
    name=INDEX_NAME,
    dims=-1,
    relevance_score_fn=None,
    fields=["content"],
    embed=AutoEmbeddings(model="voyage-4"),
)

# Store memories - text is embedded server-side

content = "I heard that Rudolf Steiner School is awesome!"

with MongoDBStore.from_conn_string(
     conn_string=MONGODB_URI,
     db_name=DB_NAME,
     collection_name=COLLECTION_NAME,
     index_config=index_config,
     auto_index_timeout=None,
 ) as store:
     store.put(
         namespace=("user", "memories"),
         key=f"memory_{hash(content)}",
         value={"content": content},
     )
     assert store.collection.count_documents({}) == 1

     sleep(15)
     results = store.search(
         ("user", "memories"),
         query="I was thinking about what school to go to",
         limit=3
     )

     print(f"{results=}")