import unittest
import os
import shutil
# Assuming agentic_tutoring_system is in PYTHONPATH or running from project root
# For tests, it's common to adjust sys.path if needed, or rely on test runner's path setup
import sys
# Add project root to sys.path to allow direct import of agentic_tutoring_system
# This assumes tests are run from project root or test runner handles paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) # agentic_tutoring_system/tests
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR)) # /app (parent of agentic_tutoring_system)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agentic_tutoring_system.knowledge_base.rag import RAGKnowledgeBase

class TestRAGKnowledgeBase(unittest.TestCase):
    def setUp(self):
        # Ensure paths are relative to this test file's location
        self.test_kb_dir = os.path.join(os.path.dirname(__file__), "temp_test_rag_content")
        os.makedirs(self.test_kb_dir, exist_ok=True)
        
        with open(os.path.join(self.test_kb_dir, "doc1.md"), "w") as f:
            f.write("This is about Python basics. Python is cool.")
        with open(os.path.join(self.test_kb_dir, "doc2.md"), "w") as f:
            f.write("Advanced topic: Data Structures. Lists and Dictionaries.")
        with open(os.path.join(self.test_kb_dir, "another.txt"), "w") as f: # Non-md file
            f.write("Some other text.")
            
        self.rag_kb = RAGKnowledgeBase()

    def tearDown(self):
        if os.path.exists(self.test_kb_dir):
            shutil.rmtree(self.test_kb_dir)

    def test_load_documents(self):
        self.rag_kb.load_documents(self.test_kb_dir)
        self.assertEqual(len(self.rag_kb.documents), 2) # Should only load .md files
        self.assertIn("doc1.md", self.rag_kb.documents)
        self.assertIn("doc2.md", self.rag_kb.documents)
        self.assertNotIn("another.txt", self.rag_kb.documents)

    def test_retrieve_relevant_chunks_found(self):
        self.rag_kb.load_documents(self.test_kb_dir)
        chunks = self.rag_kb.retrieve_relevant_chunks("python data structures")
        self.assertEqual(len(chunks), 2) 
        # Order isn't guaranteed, so check presence
        self.assertTrue(any("Data Structures" in chunk for chunk in chunks))
        self.assertTrue(any("Python basics" in chunk for chunk in chunks))


    def test_retrieve_relevant_chunks_specific_query(self):
        self.rag_kb.load_documents(self.test_kb_dir)
        chunks = self.rag_kb.retrieve_relevant_chunks("dictionaries")
        self.assertEqual(len(chunks), 1)
        self.assertIn("Dictionaries", chunks[0])

    def test_retrieve_relevant_chunks_not_found(self):
        self.rag_kb.load_documents(self.test_kb_dir)
        chunks = self.rag_kb.retrieve_relevant_chunks("supercalifragilisticexpialidocious query") # Highly unique query
        self.assertEqual(len(chunks), 0)

    def test_load_documents_non_existent_dir(self):
        non_existent_path = os.path.join(os.path.dirname(__file__), "surely_non_existent_dir_for_rag_test")
        if os.path.exists(non_existent_path): # Cleanup if exists from a previous failed run
            shutil.rmtree(non_existent_path)
            
        self.rag_kb.load_documents(non_existent_path)
        self.assertEqual(len(self.rag_kb.documents), 0)

if __name__ == '__main__':
    # This allows running the test file directly, e.g. python agentic_tutoring_system/tests/test_rag.py
    # The sys.path modification at the top helps this scenario.
    unittest.main()
