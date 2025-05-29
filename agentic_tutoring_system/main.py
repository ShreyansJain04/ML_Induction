import os
import sys

# Adjust PYTHONPATH if running from outside agentic_tutoring_system directory
# This is often handled by how you structure and run your project (e.g., using -m)
# For simplicity here, we assume the script might be run from the project root or `agentic_tutoring_system` itself.
# Proper packaging would make these imports cleaner.

# If agentic_tutoring_system is not in PYTHONPATH, add its parent directory
# This allows running 'python agentic_tutoring_system/main.py' from project root
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)


from agentic_tutoring_system.knowledge_base.rag import RAGKnowledgeBase
from agentic_tutoring_system.domain_expert.expert import DomainExpert
from agentic_tutoring_system.tutor_agent.tutor import TutorAgent

# Configuration
OPENAI_API_KEY_PLACEHOLDER = "OPENAI_API_KEY" # Placeholder
# Construct path relative to this file's location (SCRIPT_DIR which is .../agentic_tutoring_system/)
KB_CONTENT_DIR = os.path.join(SCRIPT_DIR, "knowledge_base", "content")
LEARNER_PROFILE_PATH = os.path.join(SCRIPT_DIR, "learner_profile_main.json")


def get_available_kb_topics(kb_content_directory):
    """Gets a list of topic names from markdown filenames in the KB content directory."""
    topics = []
    if os.path.exists(kb_content_directory) and os.path.isdir(kb_content_directory):
        for filename in os.listdir(kb_content_directory):
            if filename.endswith(".md"):
                topics.append(filename) 
    return topics

def main():
    print("Welcome to the Agentic Tutoring System!")
    print("Type 'exit' at any time to quit.")
    print("-" * 30)

    # 1. Initialize Knowledge Base
    rag_kb = RAGKnowledgeBase()
    print(f"Loading knowledge base from: {KB_CONTENT_DIR}")
    rag_kb.load_documents(KB_CONTENT_DIR)
    if not rag_kb.documents:
        print("Warning: Knowledge base is empty. Check KB_CONTENT_DIR path and content files.")
        # return # Optionally exit if KB is crucial

    # 2. Initialize Domain Expert
    domain_expert = DomainExpert(api_key=OPENAI_API_KEY_PLACEHOLDER, rag_knowledge_base=rag_kb)
    print("Domain Expert initialized.")

    # 3. Initialize Tutor Agent
    tutor_agent = TutorAgent(api_key=OPENAI_API_KEY_PLACEHOLDER, learner_profile_path=LEARNER_PROFILE_PATH)
    print(f"Tutor Agent initialized. Learner profile will be saved to: {LEARNER_PROFILE_PATH}")
    # Clean up previous profile if it exists, for a fresh session each time main is run
    if os.path.exists(LEARNER_PROFILE_PATH):
        print(f"Note: Removing existing learner profile at '{LEARNER_PROFILE_PATH}' for a fresh session.")
        os.remove(LEARNER_PROFILE_PATH)
    print("-" * 30)

    conversation_history = []

    try:
        while True:
            user_question = input("\nYour question: ")
            if user_question.lower() == "exit":
                break

            # Get answer from Domain Expert
            expert_answer = domain_expert.answer_question(user_question, conversation_history)
            print(f"\nExpert: {expert_answer}")

            # Update conversation history
            conversation_history.append({"role": "user", "content": user_question})
            conversation_history.append({"role": "assistant", "content": expert_answer})
            # Keep history to a reasonable length if needed (e.g., last 10 exchanges)
            conversation_history = conversation_history[-20:] # Keep last 10 interactions (20 entries)


            # Assess learner and update profile
            assessment_results = tutor_agent.assess_learner_understanding(user_question, expert_answer, conversation_history)
            tutor_agent.update_learner_profile(assessment_results) # Profile is saved within this method

            # Suggest next topic
            available_topics = get_available_kb_topics(KB_CONTENT_DIR)
            if not available_topics:
                 print("Tutor (Warning): No topics found in the knowledge base for suggestions.")
                 next_topic_suggestion = "I can't seem to find any topics in my knowledge base to suggest next."
            else:
                next_topic_suggestion = tutor_agent.choose_next_topic(available_topics)
            
            print(f"\nTutor: {next_topic_suggestion}")
            print("-" * 30)

    except KeyboardInterrupt:
        print("\nExiting due to user interruption (Ctrl+C).")
    finally:
        print("-" * 30)
        print("Thank you for using the Agentic Tutoring System. Goodbye!")
        # Optional: Clean up learner profile if it was for a test session and you want it removed
        # if os.path.exists(LEARNER_PROFILE_PATH) and "main" in LEARNER_PROFILE_PATH: # Be cautious with auto-removal
        #     print(f"Note: Learner profile at {LEARNER_PROFILE_PATH} was saved.")


if __name__ == "__main__":
    # This structure assumes you are running this script from within its directory,
    # or that the agentic_tutoring_system package is in PYTHONPATH.
    # To run from project root: python -m agentic_tutoring_system.main
    # The sys.path modification at the top helps if running 'python agentic_tutoring_system/main.py'
    main()
