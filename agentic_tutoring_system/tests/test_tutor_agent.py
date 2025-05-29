import unittest
import os
import json
import shutil

# Adjust sys.path for direct imports
import sys
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agentic_tutoring_system.tutor_agent.tutor import TutorAgent

class TestTutorAgent(unittest.TestCase):
    def setUp(self):
        self.test_profile_path = os.path.join(os.path.dirname(__file__), "temp_test_learner_profile.json")
        # Ensure no old profile interferes
        if os.path.exists(self.test_profile_path):
            os.remove(self.test_profile_path)
        self.tutor = TutorAgent(api_key="OPENAI_API_KEY", learner_profile_path=self.test_profile_path)

    def tearDown(self):
        if os.path.exists(self.test_profile_path):
            os.remove(self.test_profile_path)

    def test_get_learner_profile_new(self):
        profile = self.tutor.get_learner_profile()
        self.assertEqual(profile["strengths_topics"], {})
        self.assertEqual(profile["weaknesses_topics"], {})
        self.assertEqual(profile["covered_topics"], set())
        self.assertFalse(os.path.exists(self.test_profile_path), "Profile file should not be created by get_learner_profile alone if it doesn't exist.")


    def test_save_and_get_learner_profile(self):
        profile_data = {"strengths_topics": {"python": 1}, "weaknesses_topics": {"loops": 2}, "covered_topics": ["python", "loops"]}
        # save_learner_profile will convert covered_topics set to list for JSON
        # Pass a copy because save_learner_profile modifies its input if covered_topics is a set
        self.tutor.save_learner_profile(profile_data.copy()) 
        
        loaded_profile = self.tutor.get_learner_profile()
        self.assertEqual(loaded_profile["strengths_topics"], {"python": 1})
        self.assertEqual(loaded_profile["weaknesses_topics"], {"loops": 2})
        self.assertEqual(loaded_profile["covered_topics"], {"python", "loops"}) # get_learner_profile converts list back to set


    def test_assess_learner_understanding_placeholder(self):
        # Test with a question that should infer "variables" as topic
        assessment = self.tutor.assess_learner_understanding("help with variables", "Variables can be tricky.", [])
        self.assertIn("strengths", assessment)
        self.assertIn("weaknesses", assessment)
        # Based on tutor.py logic: "help with variables" -> topic "variables", weakness
        self.assertTrue(any("variables" in w for w in assessment["weaknesses"]) or not assessment["strengths"] )

        # Test with an answer that implies understanding
        assessment_understanding = self.tutor.assess_learner_understanding("what are functions?", "I understand functions now!", [])
        self.assertTrue(any("functions" in s for s in assessment_understanding["strengths"]) or not assessment_understanding["weaknesses"])


    def test_update_learner_profile(self):
        assessment = {"strengths": ["vars"], "weaknesses": ["scope"]}
        self.tutor.update_learner_profile(assessment)
        profile = self.tutor.get_learner_profile() # Loads from file
        
        self.assertEqual(profile["strengths_topics"].get("vars"), 1)
        self.assertEqual(profile["weaknesses_topics"].get("scope"), 1)
        self.assertIn("vars", profile["covered_topics"])
        self.assertIn("scope", profile["covered_topics"])

        # Test update again to see increment
        self.tutor.update_learner_profile(assessment) 
        profile = self.tutor.get_learner_profile()
        self.assertEqual(profile["strengths_topics"].get("vars"), 2)
        self.assertEqual(profile["weaknesses_topics"].get("scope"), 2)


    def test_choose_next_topic_weakness_exists_in_kb(self):
        # Profile has 'python_loops' as a weakness (base name)
        # KB provides 'python_loops.md'
        profile = {"strengths_topics": {}, "weaknesses_topics": {"python_loops": 1}, "covered_topics": set(["python_loops"])}
        self.tutor.save_learner_profile(profile)
        
        available_topics = ["python_variables.md", "python_loops.md", "python_functions.md"]
        suggestion = self.tutor.choose_next_topic(available_topics)
        # Expect suggestion to be about "python_loops" or "loops"
        self.assertTrue("python_loops" in suggestion.lower() or "loops" in suggestion.lower())
        self.assertIn("master it", suggestion)


    def test_choose_next_topic_new_topic(self):
        # Covered 'python_variables', 'obscure_topic' is a weakness but not in KB.
        # So it should pick from 'python_loops.md' or 'python_functions.md'
        profile = {"strengths_topics": {"python_variables": 2}, "weaknesses_topics": {"obscure_topic":1}, "covered_topics": set(["python_variables"])}
        self.tutor.save_learner_profile(profile)

        available_topics = ["python_variables.md", "python_loops.md", "python_functions.md"]
        suggestion = self.tutor.choose_next_topic(available_topics)
        # Suggestion should contain one of the untoched topics' base names
        self.assertTrue("python loops" in suggestion.lower() or "python functions" in suggestion.lower())
        self.assertIn("broaden your knowledge", suggestion) # Phrasing for new topic
        
    def test_choose_next_topic_all_covered_revisit_less_strong(self):
        profile = { # All topics covered, variables is less strong (score 1)
            "strengths_topics": {"python_variables": 1, "python_loops": 3, "python_functions": 3}, 
            "weaknesses_topics": {}, 
            "covered_topics": {"python_variables", "python_loops", "python_functions"}
        }
        self.tutor.save_learner_profile(profile)
        available_topics = ["python_variables.md", "python_loops.md", "python_functions.md"]
        suggestion = self.tutor.choose_next_topic(available_topics)
        self.assertIn("revisit", suggestion)
        self.assertIn("python variables", suggestion.lower()) # Should pick the less strong one

    def test_choose_next_topic_all_strong(self):
        profile = { # All topics covered and strong (score >= 2)
            "strengths_topics": {"python_variables": 3, "python_loops": 3, "python_functions": 3}, 
            "weaknesses_topics": {}, 
            "covered_topics": {"python_variables", "python_loops", "python_functions"}
        }
        self.tutor.save_learner_profile(profile)
        available_topics = ["python_variables.md", "python_loops.md", "python_functions.md"]
        suggestion = self.tutor.choose_next_topic(available_topics)
        self.assertIn("excellent progress", suggestion)

if __name__ == '__main__':
    unittest.main()
