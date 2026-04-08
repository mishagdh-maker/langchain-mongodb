import os
from time import sleep

from langgraph.store.mongodb import MongoDBStore, create_vector_index_config
from langchain_mongodb.embeddings import AutoEmbeddings

MONGODB_URI = os.environ.get(
    "MONGODB_URI", "mongodb://localhost:27017?directConnection=true"
)
DB_NAME = os.environ.get("DB_NAME", "langgraph-test")
COLLECTION_NAME = "semantic_search_autoembedded_intpython944"
INDEX_NAME = "auto_vector_index"


# Vector search index configuration with server-side Automated Embedding
index_config = create_vector_index_config(
    name=INDEX_NAME,
    dims=-1,
    relevance_score_fn=None,
    fields=["product"],
    embed=AutoEmbeddings(model="voyage-4"),  # embedding
    filters=["metadata.available"],
)

sleep(120)
# Store memories - text is embedded server-side

content = "I heard that Rudolf Steiner School is awesome!"

with MongoDBStore.from_conn_string(
     conn_string=MONGODB_URI,
     db_name=DB_NAME,
     collection_name=COLLECTION_NAME,
     index_config=index_config
 ) as store:
     store.put(
         namespace=("user", "memories"),
         key=f"memory_{hash(content)}",
         value={"content": content}
     )

assert store.collection.count_documents({}) == 1