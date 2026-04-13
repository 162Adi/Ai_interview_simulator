import librosa
import numpy as np
import os
import warnings

warnings.filterwarnings('ignore', category=UserWarning)

def extract_features(audio_path):
    """
    Extracts voice features required for fluency and confidence modeling.
    Returns:
        dict: Features like speaking_rate, pause_ratio, silence_duration, energy, pitch_variation
    """
    try:
        y, sr = librosa.load(audio_path, sr=16000)
    except Exception as e:
        print(f"Error loading audio {audio_path}: {e}")
        return None

    # Energy (RMS)
    rms = librosa.feature.rms(y=y)
    mean_energy = float(np.mean(rms))
    
    # Pitch (F0)
    f0, voiced_flag, voiced_probs = librosa.pyin(y, fmin=librosa.note_to_hz('C2'), fmax=librosa.note_to_hz('C7'))
    valid_f0 = f0[voiced_flag]
    pitch_variation = float(np.std(valid_f0)) if len(valid_f0) > 1 else 0.0
    
    # Silence and Pauses
    # Find non-silent intervals
    non_silent_intervals = librosa.effects.split(y, top_db=20)
    total_duration = librosa.get_duration(y=y, sr=sr)
    
    speaking_duration = 0.0
    for interval in non_silent_intervals:
        speaking_duration += (interval[1] - interval[0]) / sr
        
    silence_duration = total_duration - speaking_duration
    pause_ratio = silence_duration / total_duration if total_duration > 0 else 0.0
    
    # Heuristic Speaking Rate (approx syllables per second based on onset envelope)
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    peaks = librosa.util.peak_pick(onset_env, pre_max=3, post_max=3, pre_avg=3, post_avg=5, delta=0.5, wait=10)
    num_syllables = len(peaks)
    speaking_rate = num_syllables / total_duration if total_duration > 0 else 0.0
    
    features = {
        "speaking_rate": speaking_rate,
        "pause_ratio": pause_ratio,
        "silence_duration": silence_duration,
        "mean_energy": mean_energy,
        "pitch_variation": pitch_variation
    }
    
    return features

if __name__ == "__main__":
    # Test on a dummy file if provided
    import sys
    if len(sys.argv) > 1:
        f = extract_features(sys.argv[1])
        print("Extracted Features:", f)
