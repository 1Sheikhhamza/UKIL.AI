import chromadb
from chromadb.utils import embedding_functions

CHROMA_PATH = "chroma_db"

client = chromadb.PersistentClient(path=CHROMA_PATH)
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

collection = client.get_collection(name="ukil_laws", embedding_function=embedding_func)

# Get collection stats
print(f"Total documents in collection: {collection.count()}")

# Search for MFLO Section 7
query = "Section 7 Muslim Family Laws Ordinance talaq divorce"
results = collection.query(query_texts=[query], n_results=5)

print(f"\nSearch results for: '{query}'")
for i, (doc, meta) in enumerate(zip(results['documents'][0], results['metadatas'][0])):
    print(f"\n--- Result {i+1} ---")
    print(f"Act: {meta['act_title']}")
    print(f"Section: {meta['section_id']}")
    print(f"Preview: {doc[:200]}...")
