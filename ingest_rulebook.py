import os
import re
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Configuration
INPUT_TEXT_FILE = "output.txt"
INDEX_PATH = "pra_rulebook_index"
MODEL_NAME = "all-MiniLM-L6-v2"

def load_and_chunk_rules(file_path):
    """
    Reads text line-by-line to capture hierarchy (Chapter -> Article).
    """
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    documents = []
    
    current_chapter = "General / Unknown"
    current_article_id = None
    current_article_title = None
    current_article_lines = []
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        separators=["\n\n", "\n", " ", ""]
    )

    def flush_article():
        nonlocal current_article_lines
        if current_article_id and current_article_lines:
            full_text = "\n".join(current_article_lines).strip()
            
            # Create sub-chunks
            sub_docs = text_splitter.create_documents([full_text])
            
            for sub_doc in sub_docs:
                sub_doc.metadata = {
                    "source": "PRA Rulebook",
                    "article": f"Article {current_article_id}",
                    "topic": current_article_title,
                    "chapter": current_chapter
                }
                documents.append(sub_doc)
        
        current_article_lines = []

    # Regex patterns
    # Chapter 2 Common Equity Tier 1 Capital
    chapter_pattern = re.compile(r'^(Chapter\s+\d+|Title\s+\d+).*', re.IGNORECASE)
    # Article 26 – Common Equity ...
    article_pattern = re.compile(r'^Article\s+(\d+[a-z]?)\s*–\s*(.*)', re.IGNORECASE)

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Check for Chapter/Title (Hierarchy context)
        # Only update if it looks like a header line
        if chapter_pattern.match(line):
            # If we are building an article, don't flush yet unless this line clearly ends it?
            # Actually, headers usually appear between articles. 
            # So if we see a Chapter header, we might update the context for *future* articles.
            current_chapter = line
            continue

        # Check for Article Start
        art_match = article_pattern.match(line)
        if art_match:
            # Save previous article
            flush_article()
            
            # Start new article
            current_article_id = art_match.group(1)
            current_article_title = art_match.group(2)
            current_article_lines = [line] # Add title as first line of text
        else:
            # Content line
            if current_article_id:
                current_article_lines.append(line)

    # Flush last article
    flush_article()

    return documents

def create_vector_store():
    print(f"Loading text from {INPUT_TEXT_FILE}...")
    if not os.path.exists(INPUT_TEXT_FILE):
        print(f"Error: {INPUT_TEXT_FILE} not found.")
        return

    docs = load_and_chunk_rules(INPUT_TEXT_FILE)
    print(f"Created {len(docs)} chunks with Chapter/Article metadata.")
    
    # Debug: Check one doc
    if docs:
        print("Sample Doc Metadata:", docs[0].metadata)

    print(f"Initializing embedding model ({MODEL_NAME})...")
    embeddings = HuggingFaceEmbeddings(model_name=MODEL_NAME)
    
    print("Creating FAISS index...")
    vectorstore = FAISS.from_documents(docs, embeddings)
    
    print(f"Saving index to {INDEX_PATH}...")
    vectorstore.save_local(INDEX_PATH)
    print("✅ Ingestion complete.")

if __name__ == "__main__":
    create_vector_store()
