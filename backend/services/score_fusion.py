class ScoreFusionEngine:
    @staticmethod
    def calculate_final_fusion(tech_score: float, voice_score: float, behavior_score: float, mode: str) -> dict:
        """
        Synthesizes the multimodal arrays into an enterprise-grade metric matrix.
        Returns out-of-100 metrics for the dashboard.
        """
        scaled_tech = min(100.0, tech_score * 10)
        scaled_voice = min(100.0, voice_score * 10) if voice_score is not None else None
        
        # Weighted Fusion Logic
        if mode == 'voice' and scaled_voice is not None:
            overall_fusion = (scaled_tech * 0.5) + (scaled_voice * 0.3) + (behavior_score * 0.2)
        else:
            overall_fusion = (scaled_tech * 0.8) + (behavior_score * 0.2)
            
        overall_fusion = round(overall_fusion, 1)

        # Generate HR Hire Recommendation logic based strictly on the fusion bands
        if overall_fusion >= 85:
            recommendation = "STRONG HIRE"
        elif overall_fusion >= 70:
            recommendation = "HIRE"
        elif overall_fusion >= 50:
            recommendation = "NEEDS REVIEW"
        else:
            recommendation = "NO HIRE"

        return {
            "overall_score": overall_fusion,
            "technical_rating_100": round(scaled_tech, 1),
            "hr_rating_100": round(scaled_tech * 0.4 + behavior_score * 0.6, 1),
            "hire_recommendation": recommendation
        }
