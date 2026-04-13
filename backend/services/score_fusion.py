def calculate_final_score(tech_score: float, comm_score: float, voice_score: float, behavior_score: float):
    """
    Fuses the multi-modal scores using the weighted formula.
    Weights:
    - Technical (Text Similarities): 50%
    - Communication (NLP Fluency): 20%
    - Voice (Acoustic Confidence): 15%
    - Behavior (Vision Tracking): 15%
    """
    
    weights = {
        "tech": 0.50,
        "comm": 0.20,
        "voice": 0.15,
        "behavior": 0.15
    }
    
    final_score = (
        (tech_score * weights["tech"]) +
        (comm_score * weights["comm"]) +
        (voice_score * weights["voice"]) +
        (behavior_score * weights["behavior"])
    )
    
    return max(0, min(100, round(final_score, 2)))
