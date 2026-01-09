import chromadb
from chromadb.utils import embedding_functions
from sentence_transformers import CrossEncoder

import numpy as np

CHROMA_PATH = "chroma_db"

class RAGEngine:
    def __init__(self):
        print("Initializing RAG Engine...")
        self.client = chromadb.PersistentClient(path=CHROMA_PATH)
        # Use multilingual model for Bengali/English support
        self.embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
        )
        self.collection = self.client.get_collection(name="ukil_laws", embedding_function=self.embedding_func)
        
        # Pre-load all data for Exact Search (Brute force)
        # This bypasses HNSW index failures
        print("Loading all embeddings into memory for exact search...")
        self.all_data = self.collection.get(include=["embeddings", "metadatas", "documents"])
        
        self.embeddings_matrix = np.array(self.all_data['embeddings'])
        # Normalize for cosine similarity (dot product)
        norm = np.linalg.norm(self.embeddings_matrix, axis=1, keepdims=True)
        self.embeddings_matrix = self.embeddings_matrix / norm
        
        self.ids = self.all_data['ids']
        self.metadatas = self.all_data['metadatas']
        self.documents = self.all_data['documents']
        print(f"Loaded {len(self.ids)} documents.")
        
        # Load Cross-Encoder for re-ranking
        # Use a lightweight but effective model
        print("Loading Cross-Encoder model...")
        self.cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
        
        # Compute Act Statistics for General Knowledge
        print("Computing Act Statistics...")
        self.act_stats = {} # act_id -> {title, section_count, sections}
        for meta in self.metadatas:
            aid = meta.get('act_id')
            if not aid: continue
            if aid not in self.act_stats:
                self.act_stats[aid] = {'title': meta.get('act_title', ''), 'sections': set()}
            self.act_stats[aid]['sections'].add(meta.get('section_id'))
            
        print(f"RAG Engine Ready. Loaded stats for {len(self.act_stats)} Acts.")

    def get_all_acts(self):
        """Return all unique act titles for query preprocessing"""
        return {stats['title']: act_id for act_id, stats in self.act_stats.items() if stats['title']}
    
    def get_act_info(self, query):
        """
        Check if the query asks about a specific Act and return its stats (e.g. section count).
        """
        query = query.lower()
        matched_infos = []
        
        # Check against all acts
        for aid, data in self.act_stats.items():
            title = data['title']
            if not title: continue
            
            # Simple keyword matching:
            # 1. Full title match (unlikely due to case/punctuation)
            # 2. Key phrase match: Remove "The", year, etc.
            # "The Penal Code, 1860" -> "penal code"
            clean_title = title.lower()
            clean_title = clean_title.replace("the ", "").split(",")[0].strip()
            
            # Check if this cleaned title is present in the user query
            # We enforce a min length to avoid matching "act" or "code" generically if possible
            if len(clean_title) > 3 and clean_title in query:
                count = len(data['sections'])
                matched_infos.append(f"Database Record: '{title}' contains {count} sections.")
        
        return "\n".join(matched_infos)

    # In-memory Exact Search Implementation
    def search(self, query, top_k=20, re_rank_top_k=5, act_id=None, section_id=None):
        print(f"Searching for: {query} (Act: {act_id}, Sec: {section_id})")
        
        # 1. Exact Retrieval (Brute-force)
        # Encode query
        query_emb = self.embedding_func([query])[0]
        q_norm = query_emb / np.linalg.norm(query_emb)
        
        # Compute similarities
        sims = np.dot(self.embeddings_matrix, q_norm)
        
        # Apply filters if present
        if act_id or section_id:
            # Create a mask (True to keep, False to exclude)
            # Default all True
            # Iterate to filter (45k is fast enough for list comprehension)
            
            valid_indices = []
            for idx, meta in enumerate(self.metadatas):
                match = True
                if act_id and str(meta.get('act_id')) != str(act_id):
                    match = False
                if section_id and str(meta.get('section_id')) != str(section_id):
                    match = False
                
                if match:
                    valid_indices.append(idx)
            
            # If nothing matches filters, return empty
            if not valid_indices:
                return []
            
            # Only keep scores for valid indices
            # We can just restrict our candidates to valid_indices
            # Sort valid indices by their scores
            
            # Extract scores for valid indices
            valid_scores = sims[valid_indices]
            # Get indices within the valid_scores array
            sorted_valid_rel_indices = np.argsort(valid_scores)[::-1][:top_k]
            # Map back to global indices
            top_indices = [valid_indices[i] for i in sorted_valid_rel_indices]
            
        else:
            # No filter, standard top-k
            top_indices = np.argsort(sims)[::-1][:top_k]
        
        candidates = []
        for idx in top_indices:
            candidates.append({
                'id': self.ids[idx],
                'content': self.documents[idx],
                'metadata': self.metadatas[idx]
            })

        if not candidates:
            return []

        # 2. Re-ranking
        pairs = [[query, c['content']] for c in candidates]
        scores = self.cross_encoder.predict(pairs)

        # Attach scores and sort
        for i, candidate in enumerate(candidates):
            candidate['score'] = float(scores[i])

        # Sort by score descending
        ranked_candidates = sorted(candidates, key=lambda x: x['score'], reverse=True)
        
        # Filtering with Lower Threshold
        # Since scores can be negative for relevant docs (e.g. -2.86), we lower the bar.
        # We set a broader gate (-10.0) effectively allowing almost anything reasonable,
        # but re-ranking still ensures the best ones are at the top.
        filtered_candidates = [c for c in ranked_candidates if c['score'] > -5.0]
        
        # Fallback to top 1 even if low score, if strictly nothing passed (unlikely with -5.0)
        if not filtered_candidates and ranked_candidates:
             filtered_candidates = [ranked_candidates[0]]
        
        return filtered_candidates[:re_rank_top_k]

# Simple test if run directly
if __name__ == "__main__":
    rag = RAGEngine()
    # Test query
    q = "punishment for murder"
    results = rag.search(q)
    
    print(f"\nResults for '{q}':")
    for r in results:
        meta = r['metadata']
        print(f"[{r['score']:.4f}] {meta['act_title']} (Section {meta['section_id']})")
        # print(f"Preview: {r['content'][:100]}...")
