import json
import os
import random

class TutorAgent:
    def __init__(self, api_key: str, learner_profile_path="learner_profile.json"):
        self.api_key = api_key
        self.learner_profile_path = learner_profile_path
        # In a real scenario, initialize OpenAI client if this agent also makes LLM calls
        # self.client = OpenAI(api_key=self.api_key)

    def get_learner_profile(self):
        """Loads learner profile from JSON file."""
        if os.path.exists(self.learner_profile_path):
            try:
                with open(self.learner_profile_path, 'r') as f:
                    profile = json.load(f)
                    # Ensure covered_topics is a set
                    if 'covered_topics' in profile and isinstance(profile['covered_topics'], list):
                        profile['covered_topics'] = set(profile['covered_topics'])
                    else: # If it's not a list (e.g. missing or already a set, though json load makes lists)
                        profile['covered_topics'] = set(profile.get('covered_topics', [])) 
                    return profile
            except json.JSONDecodeError:
                print(f"Warning: Could not decode JSON from {self.learner_profile_path}. Starting fresh.")
                return {"strengths_topics": {}, "weaknesses_topics": {}, "covered_topics": set()}
        return {"strengths_topics": {}, "weaknesses_topics": {}, "covered_topics": set()}

    def save_learner_profile(self, profile):
        """Saves learner profile to JSON file."""
        # Convert set to list for JSON serialization
        profile_copy = profile.copy() # Work on a copy to avoid modifying the in-memory profile directly
        if 'covered_topics' in profile_copy and isinstance(profile_copy['covered_topics'], set):
            profile_copy['covered_topics'] = list(profile_copy['covered_topics'])
        
        try:
            with open(self.learner_profile_path, 'w') as f:
                json.dump(profile_copy, f, indent=4)
        except TypeError as e:
            print(f"Error saving profile: {e}. Profile data: {profile_copy}")


    def assess_learner_understanding(self, question: str, answer: str, conversation_history: list):
        """
        Assesses learner understanding based on interaction.
        Uses placeholder LLM call if api_key is 'OPENAI_API_KEY'.
        Returns a dictionary like: {"strengths": ["concept"], "weaknesses": ["concept"]}
        """
        if self.api_key == "OPENAI_API_KEY":
            # --- Placeholder Logic ---
            print("TutorAgent (Placeholder): Simulating learner assessment.")
            # Simulate some assessment based on keywords in question/answer
            mock_strengths = []
            mock_weaknesses = []

            # Try to infer topic from question (very basic)
            # Removes common question words and takes the last part.
            q_parts = question.lower().replace("what is", "").replace("explain", "").replace("tell me about", "").replace("help with", "").strip("? ").split()
            inferred_topic_key = q_parts[-1] if q_parts else "unknown_topic"


            if "explain" in question.lower() or "help" in question.lower() or "don't understand" in answer.lower():
                mock_weaknesses.append(f"{inferred_topic_key}")
            elif "understand" in answer.lower() or "got it" in answer.lower() or "makes sense" in answer.lower():
                mock_strengths.append(f"{inferred_topic_key}")
            else: # Add some randomness
                if random.choice([True, False]):
                    mock_strengths.append(f"general_concept_related_to_{inferred_topic_key}")
                else:
                    mock_weaknesses.append(f"specific_detail_of_{inferred_topic_key}")
            
            if not mock_strengths and not mock_weaknesses: # Ensure some feedback
                 mock_weaknesses.append(f"comprehension_of_{inferred_topic_key}")


            return {"strengths": mock_strengths, "weaknesses": mock_weaknesses}
        else:
            # --- Real LLM Logic (Conceptual) ---
            print("TutorAgent (Real LLM): Conceptual call to assess learner.")
            return {"strengths": ["llm_identified_strength"], "weaknesses": ["llm_identified_weakness"]}


    def update_learner_profile(self, assessment_results: dict):
        """Updates learner profile with assessment results."""
        profile = self.get_learner_profile()
        # get_learner_profile now ensures covered_topics is a set

        for strength in assessment_results.get("strengths", []):
            profile["strengths_topics"][strength] = profile["strengths_topics"].get(strength, 0) + 1
            profile["covered_topics"].add(strength) 
        for weakness in assessment_results.get("weaknesses", []):
            profile["weaknesses_topics"][weakness] = profile["weaknesses_topics"].get(weakness, 0) + 1
            profile["covered_topics"].add(weakness) 

        self.save_learner_profile(profile)
        # Avoid printing the full profile if it becomes large or complex
        print(f"TutorAgent: Profile updated. Strengths count: {len(profile['strengths_topics'])}, Weaknesses count: {len(profile['weaknesses_topics'])}")


    def choose_next_topic(self, available_topics_from_kb: list):
        """Chooses the next learning topic based on profile and available topics."""
        profile = self.get_learner_profile()
        # get_learner_profile now ensures covered_topics is a set

        weaknesses = profile.get("weaknesses_topics", {})
        # Filter weaknesses to only those present in the KB for direct addressing
        addressable_weaknesses = {topic: score for topic, score in weaknesses.items() if f"{topic}.md" in available_topics_from_kb or topic in available_topics_from_kb}
        sorted_weaknesses = sorted(addressable_weaknesses.items(), key=lambda item: item[1], reverse=True)

        # Prioritize weaknesses if they match a KB topic name (e.g., "loops" matches "loops.md")
        for topic_key, _ in sorted_weaknesses:
            # Assuming available_topics_from_kb are like "loops.md", "functions.md"
            # And topic_key from assessment might be "loops"
            matching_kb_topic = ""
            if topic_key in available_topics_from_kb: # Exact match e.g. "loops.md"
                matching_kb_topic = topic_key
            elif f"{topic_key}.md" in available_topics_from_kb: # e.g. topic_key "loops" -> "loops.md"
                matching_kb_topic = f"{topic_key}.md"

            if matching_kb_topic:
                return (f"I notice we've been working on '{topic_key}', and it's a key area. "
                        "How about we try another angle or example on that to really master it?")

        # If no specific weaknesses matching KB, or to introduce new topics:
        # Assuming available_topics_from_kb are full filenames e.g. "python_variables.md"
        # And profile.covered_topics stores base names e.g. "python_variables"
        untouched_topics = [
            kb_topic for kb_topic in available_topics_from_kb 
            if kb_topic not in profile.get("covered_topics", set()) and 
               kb_topic.replace(".md", "") not in profile.get("covered_topics", set())
        ]
        
        if untouched_topics:
            next_topic_filename = random.choice(untouched_topics)
            next_topic_display = next_topic_filename.replace(".md", "").replace("_", " ")
            return (f"You're building a good foundation! To broaden your knowledge, "
                    f"how about we explore '{next_topic_display}' next? It's a fresh area from our knowledge base.")

        # If all KB topics are touched, maybe revisit less strong areas or offer review
        strengths = profile.get("strengths_topics", {})
        # Consider topics less strong if their strength score is low, or they are still in weaknesses
        less_strong_topics_candidates = []
        for kb_topic_file in available_topics_from_kb:
            base_topic = kb_topic_file.replace(".md","")
            # Check if it's a known strength but score is low, or if it's still marked as a weakness
            is_less_strong_strength = strengths.get(base_topic, 0) < 2 and strengths.get(base_topic,0) > 0
            is_weakness = base_topic in weaknesses

            if is_less_strong_strength or is_weakness:
                 less_strong_topics_candidates.append(kb_topic_file)
        
        if less_strong_topics_candidates:
            next_topic_filename = random.choice(less_strong_topics_candidates)
            next_topic_display = next_topic_filename.replace(".md", "").replace("_", " ")
            return (f"We've covered a lot! To ensure everything is crystal clear, "
                    f"perhaps we could revisit '{next_topic_display}' for a quick review or a different type of problem?")

        return "You've made excellent progress through all the material! Perhaps you can guide what you'd like to explore next, or we can do a general review?"


if __name__ == '__main__':
    # --- Test Setup ---
    TEST_PROFILE_PATH = "test_learner_profile.json"
    # Clean up old test profile if it exists
    if os.path.exists(TEST_PROFILE_PATH):
        os.remove(TEST_PROFILE_PATH)

    tutor_agent_placeholder = TutorAgent(api_key="OPENAI_API_KEY", learner_profile_path=TEST_PROFILE_PATH)
    
    print("--- Testing Profile Load/Save (Initial) ---")
    initial_profile = tutor_agent_placeholder.get_learner_profile()
    print(f"Initial profile: {initial_profile}")
    assert isinstance(initial_profile.get("covered_topics"), set), "Covered topics should be a set on load"
    tutor_agent_placeholder.save_learner_profile(initial_profile) 

    # Verify content of saved JSON for covered_topics
    if os.path.exists(TEST_PROFILE_PATH):
        with open(TEST_PROFILE_PATH, 'r') as f:
            saved_data = json.load(f)
            assert isinstance(saved_data.get("covered_topics"), list), "Covered topics should be a list in JSON"
    print("Initial save successful, covered_topics is list in JSON.")


    print("\n--- Testing Assessment & Update ---")
    history_example = [{"role": "user", "content": "What is a variable?"}, {"role": "assistant", "content": "A variable is a storage location."}]
    assessment = tutor_agent_placeholder.assess_learner_understanding("help with loops", "Okay, loops can be tricky.", history_example)
    print(f"Assessment result: {assessment}")
    tutor_agent_placeholder.update_learner_profile(assessment)
    
    assessment_2 = tutor_agent_placeholder.assess_learner_understanding("I get functions now", "Great that you understand functions!", history_example)
    print(f"Assessment result 2: {assessment_2}")
    tutor_agent_placeholder.update_learner_profile(assessment_2)
    
    updated_profile = tutor_agent_placeholder.get_learner_profile()
    print(f"Profile after updates: {updated_profile}")
    assert isinstance(updated_profile.get("covered_topics"), set), "Covered topics should be a set after updates"
    # Example: check if 'loops' (from assessment 1) is in covered_topics
    assert "loops" in updated_profile.get("covered_topics", set()), "Assessed topic 'loops' not in covered_topics"
    assert "now" in updated_profile.get("covered_topics", set()), "Assessed topic 'now' (from 'functions now') not in covered_topics"


    print("\n--- Testing Topic Choice ---")
    kb_topics_filenames = ["python_variables.md", "python_loops.md", "python_functions.md", "python_classes.md"]
    
    # Simulate profile state for topic choice
    current_profile = tutor_agent_placeholder.get_learner_profile()
    # Make "python_loops" a clear weakness (use base name, as assessment might generate)
    current_profile["weaknesses_topics"]["python_loops"] = current_profile["weaknesses_topics"].get("python_loops",0) + 3 
    current_profile["covered_topics"].add("python_loops")
    # Make "python_functions" a strength
    current_profile["strengths_topics"]["python_functions"] = 3
    current_profile["covered_topics"].add("python_functions")
    tutor_agent_placeholder.save_learner_profile(current_profile)
    print(f"Profile for topic choice test: {current_profile}")


    for i in range(3): 
        suggested_next_step = tutor_agent_placeholder.choose_next_topic(kb_topics_filenames)
        print(f"Suggested topic ({i+1}): {suggested_next_step}")
        # Example: First choice should be related to 'python_loops.md' due to weakness
        if i == 0:
            assert "python loops" in suggested_next_step.lower() or "loops" in suggested_next_step.lower()


    # Simulate all topics covered and reasonably strong
    profile_all_covered = tutor_agent_placeholder.get_learner_profile()
    for topic_file in kb_topics_filenames:
        base_name = topic_file.replace(".md", "")
        profile_all_covered["covered_topics"].add(base_name)
        profile_all_covered["strengths_topics"][base_name] = profile_all_covered["strengths_topics"].get(base_name, 0) + 2
        if base_name in profile_all_covered["weaknesses_topics"]: # Clear previous weaknesses
            del profile_all_covered["weaknesses_topics"][base_name]
    tutor_agent_placeholder.save_learner_profile(profile_all_covered)
    print(f"Profile for all covered test: {profile_all_covered}")
    all_covered_suggestion = tutor_agent_placeholder.choose_next_topic(kb_topics_filenames)
    print(f"Suggested topic (all covered & strong): {all_covered_suggestion}")
    assert "excellent progress" in all_covered_suggestion.lower() or "guide what you'd like" in all_covered_suggestion.lower()


    # --- Cleanup ---
    if os.path.exists(TEST_PROFILE_PATH):
        os.remove(TEST_PROFILE_PATH)
    print(f"\nCleaned up {TEST_PROFILE_PATH}")
