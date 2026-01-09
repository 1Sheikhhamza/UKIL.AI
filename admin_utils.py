import chromadb
from chromadb.utils import embedding_functions
import json
from parse_acts import parse_html_to_chunks

CHROMA_PATH = "chroma_db"

class AdminUtils:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_PATH)
        self.embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        
    def get_db_stats(self):
        """Get ChromaDB collection statistics"""
        try:
            collection = self.client.get_collection(name="ukil_laws", embedding_function=self.embedding_func)
            count = collection.count()
            
            # Get unique acts
            all_data = collection.get(include=["metadatas"])
            act_ids = set(meta['act_id'] for meta in all_data['metadatas'])
            
            return {
                "total_sections": count,
                "total_acts": len(act_ids),
                "status": "OK"
            }
        except Exception as e:
            return {"status": "ERROR", "message": str(e)}
    
    def search_act(self, query):
        """Search for acts by ID or keyword"""
        try:
            collection = self.client.get_collection(name="ukil_laws", embedding_function=self.embedding_func)
            all_data = collection.get(include=["metadatas", "documents"])
            
            results = []
            seen_sections = set()
            
            for i, meta in enumerate(all_data['metadatas']):
                act_title = meta.get('act_title', '').lower()
                act_id = meta.get('act_id', '')
                section_id = meta.get('section_id', '')
                
                # Check if query matches
                if (query.lower() in act_title or 
                    query == act_id or
                    query.lower() in section_id.lower()):
                    
                    key = f"{act_id}_{section_id}"
                    if key not in seen_sections:
                        results.append({
                            'act_id': act_id,
                            'act_title': meta['act_title'],
                            'section_id': section_id,
                            'section_title': meta.get('section_title', ''),
                            'content': all_data['documents'][i][:300] + "..."
                        })
                        seen_sections.add(key)
            
            return results[:50]  # Limit to 50 results
        except Exception as e:
            return []
    
    def get_act_sections(self, act_id):
        """Get all sections of a specific act"""
        try:
            collection = self.client.get_collection(name="ukil_laws", embedding_function=self.embedding_func)
            all_data = collection.get(include=["metadatas", "documents"])
            
            sections = []
            for i, meta in enumerate(all_data['metadatas']):
                if meta.get('act_id') == str(act_id):
                    sections.append({
                        'section_id': meta.get('section_id', ''),
                        'section_title': meta.get('section_title', ''),
                        'content': all_data['documents'][i]
                    })
            
            # Sort by section ID
            sections.sort(key=lambda x: (x['section_id'].isdigit(), int(x['section_id']) if x['section_id'].isdigit() else 0, x['section_id']))
            return sections
        except Exception as e:
            return []
    
    def parse_uploaded_file(self, file_content, filename):
        """Parse uploaded HTML file"""
        try:
            import tempfile
            import os
            
            # Save to temp file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
                f.write(file_content)
                temp_path = f.name
            
            # Parse
            chunks = parse_html_to_chunks(temp_path)
            
            # Clean up
            os.unlink(temp_path)
            
            return chunks
        except Exception as e:
            raise Exception(f"Parse error: {str(e)}")
    
    def ingest_documents(self, chunks):
        """Ingest parsed documents into ChromaDB"""
        try:
            collection = self.client.get_collection(name="ukil_laws", embedding_function=self.embedding_func)
            
            documents = []
            metadatas = []
            ids = []
            
            for idx, chunk in enumerate(chunks):
                distinct_id = f"{chunk['act_id']}_{chunk['section_id']}_{idx}"
                
                meta = {
                    "act_id": chunk['act_id'],
                    "act_title": chunk['act_title'],
                    "section_id": chunk['section_id'],
                    "section_title": chunk['section_title']
                }
                
                text_content = f"Act: {chunk['act_title']}\\nSection {chunk['section_id']}: {chunk['section_title']}\\n\\n{chunk['content']}"
                
                documents.append(text_content)
                metadatas.append(meta)
                ids.append(distinct_id)
            
            # Upsert to ChromaDB
            collection.upsert(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            
            return {"status": "SUCCESS", "count": len(chunks)}
        except Exception as e:
            return {"status": "ERROR", "message": str(e)}
