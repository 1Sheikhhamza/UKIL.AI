import chromadb
from chromadb.utils import embedding_functions

CHROMA_PATH = "chroma_db"

client = chromadb.PersistentClient(path=CHROMA_PATH)
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
)
collection = client.get_collection(name="ukil_laws", embedding_function=embedding_func)

# Query by specific title search to find ID
print("Searching for 'The Specific Relief Act, 1877'...")
all_metas = collection.get()['metadatas']
target_id = None
for m in all_metas:
    if "Specific Relief Act" in m['act_title'] and "1877" in m['act_title']:
        target_id = m['act_id']
        print(f"Found Act ID: {target_id} for title: {m['act_title']}")
        break

if not target_id:
    print("❌ Act not found!")
    exit()

# Check Section 10
result = collection.get(
    where={"$and": [{"act_id": {"$eq": target_id}}, {"section_id": {"$eq": "10"}}]}
)

print(f"Found {len(result['ids'])} documents for Act {target_id}, Section 10")
