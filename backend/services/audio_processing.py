import librosa
import numpy as np

class AudioProcessor:
    def __init__(self):
        pass

    def extract_features(self, audio_path: str) -> dict:
        """
        Custom contribution: Deep DSP acoustic analytics using Librosa.
        Extracts robust metadata beyond naive pitch matching.
        """
        try:
            # Load audio at 16kHz
            y, sr = librosa.load(audio_path, sr=16000)
            
            # Split out the silence to calculate pauses vs active speaking
            non_silent_intervals = librosa.effects.split(y, top_db=20)
            total_duration = librosa.get_duration(y=y, sr=sr)
            
            if total_duration == 0:
                return self._fallback_features()

            speaking_duration = sum((intv[1] - intv[0]) / sr for intv in non_silent_intervals)
            silence_duration = total_duration - speaking_duration
            
            # 1. Hesitation Ratio: What percentage of the clip was dead air?
            hesitation_ratio = silence_duration / total_duration
            
            # 2. Pause Count: How many discrete silent gaps occurred?
            pause_count = max(0, len(non_silent_intervals) - 1)
            
            # 3. Speaking Rate: Syllable/Peak estimation per second of ACTIVE speaking
            onset_env = librosa.onset.onset_strength(y=y, sr=sr)
            peaks = librosa.util.peak_pick(onset_env, pre_max=3, post_max=3, pre_avg=3, post_avg=5, delta=0.5, wait=10)
            speaking_rate = len(peaks) / speaking_duration if speaking_duration > 0 else 0
            
            # 4. Loudness Stability: Standard deviation of RMS energy
            rms = librosa.feature.rms(y=y)[0]
            mean_loudness = float(np.mean(rms))
            loudness_stability = float(np.std(rms))
            
            # 5. Pitch Variance (Proxy for monotone vs expressive)
            pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
            pitch_values = pitches[magnitudes > np.median(magnitudes)]
            pitch_variance = float(np.std(pitch_values)) if len(pitch_values) > 0 else 0.0

            # 6. Filler Words Proxy: Short, low energy vocalizations surrounded by pauses
            # (Heuristic approximation)
            filler_count = 0
            for i in range(len(non_silent_intervals)):
                start, end = non_silent_intervals[i]
                dur = (end - start) / sr
                if 0.1 < dur < 0.4:  # typical length of "um", "uh"
                    filler_count += 1

            # Generate Custom Rule-Based Communication Scores / 10
            # A good speaker has high rate, predictable stability, few fillers, and low hesitation.
            
            # Fluency Base (Starts at 10, drops based on pauses and fillers)
            fluency_score = 10.0 - (hesitation_ratio * 5) - (filler_count * 0.5)
            
            # Confidence Base (Drops based on low loudness and monotone pitch)
            confidence_score = 10.0
            if mean_loudness < 0.02: confidence_score -= 2.0
            if pitch_variance < 50: confidence_score -= 1.0 # Monotone
            if pause_count > 5: confidence_score -= 2.0
            
            return {
                "speaking_rate": round(speaking_rate, 2),
                "pause_count": pause_count,
                "hesitation_ratio": round(hesitation_ratio, 2),
                "silence_duration": round(silence_duration, 2),
                "filler_words_estimated": filler_count,
                "pitch_variance": round(pitch_variance, 2),
                "loudness_stability": round(loudness_stability, 4),
                "fluency_score": max(0.0, min(10.0, round(fluency_score, 1))),
                "confidence_score": max(0.0, min(10.0, round(confidence_score, 1)))
            }

        except Exception as e:
            print(f"Audio processing error: {e}")
            return self._fallback_features()

    def _fallback_features(self):
        return {
            "speaking_rate": 0.0,
            "pause_count": 0,
            "hesitation_ratio": 1.0,
            "silence_duration": 0.0,
            "filler_words_estimated": 0,
            "pitch_variance": 0.0,
            "loudness_stability": 0.0,
            "fluency_score": 0.0,
            "confidence_score": 0.0
        }
