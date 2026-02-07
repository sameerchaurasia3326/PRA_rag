from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

INDEX_PATH = "pra_rulebook_index"
MODEL_NAME = "all-MiniLM-L6-v2"

class RagEngine:
    def __init__(self):
        print("Loading RAG Engine...")
        self.embeddings = HuggingFaceEmbeddings(model_name=MODEL_NAME)
        # Allow loading without index existing yet (for unit testing flow)
        try:
            self.vectorstore = FAISS.load_local(INDEX_PATH, self.embeddings, allow_dangerous_deserialization=True)
            print("✅ FAISS Index loaded.")
        except Exception as e:
            print(f"⚠️ Could not load FAISS index: {e}")
            self.vectorstore = None

    def retrieve(self, query, top_k=5):
        if not self.vectorstore:
            return []
            
        print(f"Retrieving for query: '{query}'...")
        docs = self.vectorstore.similarity_search(query, k=top_k)
        
        # Format as requested JSON structure (Step 2 Requirement)
        structured_results = []
        for doc in docs:
            article_ref = doc.metadata.get('article', 'Unknown Article')
            title = doc.metadata.get('topic', '')
            # Clean text slightly for display
            text_snippet = doc.page_content.strip()
            
            structured_results.append({
                "article": f"{article_ref} ({title})", 
                "text": text_snippet
            })
            
        return structured_results

if __name__ == "__main__":
    rag = RagEngine()
    if rag.vectorstore:
        results = rag.retrieve("What qualifies as Additional Tier 1 capital?")
        for i, doc in enumerate(results):
            print(f"\n[{i+1}] {doc.metadata.get('title', 'Unknown')}")
            print(doc.page_content[:200] + "...")
