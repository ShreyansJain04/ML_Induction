import unittest
import os
import shutil
import random # To control randomness

# Adjust sys.path for direct imports
import sys
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agentic_tutoring_system.knowledge_base.rag import RAGKnowledgeBase
from agentic_tutoring_system.domain_expert.expert import DomainExpert


class TestDomainExpert(unittest.TestCase):
    def setUp(self):
        self.test_kb_dir = os.path.join(os.path.dirname(__file__), "temp_test_expert_kb")
        os.makedirs(self.test_kb_dir, exist_ok=True)
        with open(os.path.join(self.test_kb_dir, "test_topic.md"), "w") as f:
            f.write("Content about a test topic for the expert. Python is mentioned.")
        
        self.rag_kb = RAGKnowledgeBase()
        self.rag_kb.load_documents(self.test_kb_dir)
        
        self.expert_placeholder = DomainExpert(api_key="OPENAI_API_KEY", rag_knowledge_base=self.rag_kb)
        
        # To make tests deterministic for RAG consultation triggered by random.choice:
        self.original_random_choice = random.choice
        # Default mock: RAG is NOT triggered by the random chance component
        random.choice = lambda x: False 

    def tearDown(self):
        if os.path.exists(self.test_kb_dir):
            shutil.rmtree(self.test_kb_dir)
        random.choice = self.original_random_choice # Restore original random.choice

    def test_answer_question_placeholder_no_rag_deterministic(self):
        # With random.choice mocked to False, RAG only triggers on keywords
        question = "A simple query with no special keywords." # No trigger keywords
        answer = self.expert_placeholder.answer_question(question)
        self.assertIn("Placeholder answer to:", answer)
        self.assertNotIn("Based on our knowledge base", answer)
        self.assertNotIn("I tried consulting the knowledge base but found nothing specific", answer)


    def test_answer_question_placeholder_with_rag_keywords(self):
        question = "Explain test topic in detail" # "explain" and "detail" are keywords
        answer = self.expert_placeholder.answer_question(question)
        self.assertIn("Based on our knowledge base", answer)
        self.assertIn("Content about a test topic", answer) # Check if KB content is included
        self.assertIn("Further placeholder explanation", answer)

    def test_answer_question_placeholder_rag_triggered_randomly_mocked_true(self):
        # Test the random path by mocking random.choice to True
        random.choice = lambda x: True # Now RAG will be consulted due to this mock
        question = "A simple query that will now trigger RAG due to mocked random.choice."
        answer = self.expert_placeholder.answer_question(question)
        
        # The query "A simple query..." has few common words with "Content about a test topic for the expert. Python is mentioned."
        # The RAG is very basic. Let's assume "Python" or "topic" or "expert" might match if query contains them.
        # For a generic query like this, it's possible it finds nothing or finds the doc.
        # If "test_topic.md" (the only doc) is retrieved:
        if "Content about a test topic" in answer:
             self.assertIn("Based on our knowledge base", answer)
        # If it doesn't retrieve (e.g. query has no common words with "test_topic.md"):
        else:
             self.assertIn("I tried consulting the knowledge base but found nothing specific", answer)
        
        random.choice = lambda x: False # Reset mock immediately for subsequent tests if any were in same class run without re-setup

    def test_answer_question_placeholder_rag_no_chunks_found_for_specific_query(self):
        # Ensure RAG is consulted via keywords, but no relevant chunks for a very unique query
        question = "Explain zyxwvu specific details" # Keywords trigger RAG, "zyxwvu" unlikely to match
        # Content of test_topic.md: "Content about a test topic for the expert. Python is mentioned."
        answer = self.expert_placeholder.answer_question(question)
        self.assertIn("Placeholder answer to:", answer) # Base placeholder part
        self.assertIn("I tried consulting the knowledge base but found nothing specific", answer)
        self.assertNotIn("Based on our knowledge base, here's some information", answer) # This part is key

    def test_answer_with_history_placeholder(self):
        # Set random.choice to False to ensure no RAG unless keywords are present
        random.choice = lambda x: False
        question = "Follow up on test topic" # No strong keywords for RAG
        history = [{"role": "user", "content": "Previous question"}, {"role": "assistant", "content": "Previous answer"}]
        answer = self.expert_placeholder.answer_question(question, conversation_history=history)
        self.assertIn("(taking into account our prior discussion)", answer)
        self.assertNotIn("Based on our knowledge base", answer) # No RAG expected here

if __name__ == '__main__':
    unittest.main()
