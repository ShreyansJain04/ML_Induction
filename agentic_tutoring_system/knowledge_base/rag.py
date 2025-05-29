import os
import re

class RAGKnowledgeBase:
    def __init__(self):
        self.documents = {}  # Stores filename: content

    def load_documents(self, directory_path):
        """
        Loads all markdown files from the specified directory.
        Stores them in the self.documents dictionary.
        """
        print(f"Attempting to load documents from: {directory_path}")
        if not os.path.isdir(directory_path):
            print(f"Error: Directory not found at {directory_path}")
            return

        for filename in os.listdir(directory_path):
            if filename.endswith(".md"):
                filepath = os.path.join(directory_path, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        self.documents[filename] = f.read()
                    print(f"Successfully loaded {filename}")
                except Exception as e:
                    print(f"Error loading {filename}: {e}")
        
        if not self.documents:
            print("No documents were loaded. Check directory_path and file extensions.")

    def retrieve_relevant_chunks(self, query, n_chunks=2):
        """
        Retrieves relevant document contents based on keyword matching.
        
        Args:
            query (str): The user's query.
            n_chunks (int): The maximum number of documents to return.
            
        Returns:
            list[str]: A list of document contents (chunks) that are relevant.
        """
        relevant_docs = []
        query_keywords = set(re.split(r'\W+', query.lower())) # Split query into words, handle non-alphanumeric as delimiters

        if not query_keywords:
            return []

        # Score documents based on keyword overlap
        scores = {}
        for filename, content in self.documents.items():
            doc_words = set(re.split(r'\W+', content.lower()))
            common_keywords = query_keywords.intersection(doc_words)
            if common_keywords:
                scores[filename] = len(common_keywords)
        
        # Sort documents by score in descending order
        sorted_docs = sorted(scores.items(), key=lambda item: item[1], reverse=True)
        
        # Get the content of the top n_chunks documents
        for i in range(min(n_chunks, len(sorted_docs))):
            filename = sorted_docs[i][0]
            relevant_docs.append(self.documents[filename])
            
        return relevant_docs

if __name__ == '__main__':
    # Example Usage (for testing purposes)
    # Create dummy content directory and files
    kb_content_dir = "content_test_rag"
    if not os.path.exists(kb_content_dir):
        os.makedirs(kb_content_dir)

    with open(os.path.join(kb_content_dir, "python_basics.md"), "w") as f:
        f.write("This document covers Python basics. Python is a versatile language.")

    with open(os.path.join(kb_content_dir, "data_structures.md"), "w") as f:
        f.write("Data structures in Python include lists, dictionaries, and sets. Lists are ordered.")

    with open(os.path.join(kb_content_dir, "advanced_python.md"), "w") as f:
        f.write("Advanced Python topics include decorators and generators. Python generators are memory efficient.")

    rag_kb = RAGKnowledgeBase()
    rag_kb.load_documents(kb_content_dir) # Relative path for testing

    print("\n--- Loaded Documents ---")
    for name, content_preview in rag_kb.documents.items():
        print(f"- {name}: {content_preview[:50]}...")

    print("\n--- Test Retrieval ---")
    test_query = "Tell me about Python lists"
    retrieved_chunks = rag_kb.retrieve_relevant_chunks(test_query)
    print(f"Query: '{test_query}'")
    if retrieved_chunks:
        for i, chunk in enumerate(retrieved_chunks):
            print(f"Retrieved Chunk {i+1}:\n{chunk[:100]}...")
    else:
        print("No relevant chunks found.")

    test_query_2 = "What are generators?"
    retrieved_chunks_2 = rag_kb.retrieve_relevant_chunks(test_query_2)
    print(f"\nQuery: '{test_query_2}'")
    if retrieved_chunks_2:
        for i, chunk in enumerate(retrieved_chunks_2):
            print(f"Retrieved Chunk {i+1}:\n{chunk[:100]}...")
    else:
        print("No relevant chunks found.")
        
    # Clean up dummy directory
    import shutil
    shutil.rmtree(kb_content_dir)
    print(f"\nCleaned up {kb_content_dir}")
