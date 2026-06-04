import os
import re
from sentence_transformers import SentenceTransformer, util

class HybridEvaluator:
    def __init__(self, model_path="../models/text_model"):
        if os.path.exists(model_path):
            print("Evaluator: Loading Fine-Tuned NLP Model...")
            self.model = SentenceTransformer(model_path)
        else:
            print("Evaluator: Fallback to all-MiniLM-L6-v2...")
            self.model = SentenceTransformer('all-MiniLM-L6-v2')

    def evaluate(self, user_answer: str, ideal_answer: str, keywords: list, category: str = "DSA") -> dict:
        if not user_answer or len(user_answer.strip()) < 3:
            return {
                "score": 0.0,
                "strengths": "None detected.",
                "missing_concepts": "Answer is too short or empty.",
                "raw_ml_prediction": 0.0
            }

        # 1. Base ML Semantic Prediction
        emb1 = self.model.encode(ideal_answer, convert_to_tensor=True)
        emb2 = self.model.encode(user_answer, convert_to_tensor=True)
        cosine_sim = util.cos_sim(emb1, emb2).item()
        base_ml_score = max(0, cosine_sim * 10)

        # 2. Rule-Based Intelligence: Keyword Extraction
        user_words = set(re.findall(r'\b\w+\b', user_answer.lower()))
        matched_keywords = [kw for kw in keywords if kw.lower() in user_words]
        missing_keywords = [kw for kw in keywords if kw.lower() not in user_words]

        keyword_coverage = len(matched_keywords) / len(keywords) if keywords else 1.0
        keyword_bonus = keyword_coverage * 1.5  # Max 1.5 points bonus

        # 3. Rule-Based Intelligence: Length & Quality Penalties
        length_penalty = 0.0
        word_count = len(user_answer.split())
        if word_count < 10:
            length_penalty = 2.0  # Harsh penalty for very short answers
            
        # Strict Aptitude Math-Lock Constraint
        math_penalty = 0.0
        if category.lower() == "aptitude" and keywords:
            # First keyword in our procedural set represents the precise numerical solution
            primary_math_answer = str(keywords[0])
            if primary_math_answer not in user_answer.lower():
                math_penalty = 6.0 # Applies extreme -60% deduction ensuring score tanks if final formula calculation is wrong
            
        # 4. Rule-Based Intelligence: Contradiction Detection (Basic Implementation)
        contradiction_penalty = 0.0
        negation_words = {"not", "no", "never", "none", "false", "incorrect"}
        user_negations = user_words.intersection(negation_words)
        ideal_negations = set(re.findall(r'\b\w+\b', ideal_answer.lower())).intersection(negation_words)
        
        # If candidate uses heavy negations while ideal answer doesn't (or vice versa), flag potential contradiction
        if len(user_negations) > 0 and len(ideal_negations) == 0:
            contradiction_penalty = 1.0

        # Calculate Final Score
        final_score = base_ml_score + keyword_bonus - length_penalty - contradiction_penalty - math_penalty
        final_score = max(0.0, min(10.0, final_score)) # Clamp between 0 and 10

        # Generate Feedback
        strengths = []
        if keyword_coverage > 0.5:
            strengths.append("Good coverage of core technical keywords.")
        if base_ml_score > 7:
            strengths.append("High semantic alignment with ideal solution.")
        
        missing_concepts = []
        if missing_keywords:
            missing_concepts.append(f"Missed critical concepts: {', '.join(missing_keywords[:3])}")
        if length_penalty > 0:
            missing_concepts.append("Answer lacks sufficient depth and explanation.")
        if math_penalty > 0:
            missing_concepts.append("CRITICAL ERROR: Failed to compute the correct final mathematical numerical value.")

        return {
            "score": round(final_score, 1),
            "strengths": " ".join(strengths) if strengths else "Struggled to articulate core principles.",
            "missing_concepts": " ".join(missing_concepts) if missing_concepts else "Answer was comprehensive.",
            "raw_ml_prediction": round(base_ml_score, 2),
            "keyword_coverage": round(keyword_coverage * 100, 1)
        }
