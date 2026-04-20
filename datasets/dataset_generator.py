import json
import os
import time
try:
    import google.generativeai as genai
except ImportError:
    genai = None

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyAZ4bWOkKUdDqOJQRdHNeKxGUOIW_i9o6E")

# Definition of topics and difficulties to force distribution
DSA_TOPICS = [
    "Arrays", "Strings", "Linked List", "Stack", "Queue", 
    "Trees", "Graphs", "Searching", "Sorting", 
    "Dynamic Programming", "Recursion", "Hashing"
]
APTITUDE_TOPICS = [
    "Percentages", "Profit & Loss", "Ratio", "Time & Work", 
    "Speed Distance Time", "Probability", "Number Series", 
    "Logical Reasoning", "Quantitative Aptitude"
]
DIFFICULTIES = ["Easy", "Medium", "Hard"]

def generate_dataset_batch(model, category: str, topics: list, batch_id: int):
    prompt = f"""
    You are an elite Computer Science and Aptitude Professor. 
    Generate exactly 10 extremely high-quality technical interview questions for the category: {category}.
    Ensure the questions span the following topics uniformly: {", ".join(topics)}.
    Vary the difficulty evenly across Easy, Medium, and Hard.

    Return the output STRICTLY as a JSON array of objects. 
    Each object MUST have the following structure exactly:
    {{
      "id": <UNIQUE_INTEGER_ID>,
      "category": "{category}",
      "topic": "<TOPIC_NAME>",
      "difficulty": "<Easy/Medium/Hard>",
      "question": "<THE_QUESTION_TEXT>",
      "ideal_answer": "<A comprehensive, perfect answer expected from an ideal candidate>",
      "keywords": ["key1", "key2", "key3", "key4", "key5"],
      "answers": [
        {{"text": "<A totally correct matching response>", "score": 10}},
        {{"text": "<A partially correct or incomplete response but fundamentally true>", "score": 6}},
        {{"text": "<A significantly weak answer missing core elements>", "score": 3}},
        {{"text": "<A completely irrelevant, totally contradictory, or factually wrong answer>", "score": 0}},
        {{"text": "<A slightly incorrect answer with one major conceptual flaw>", "score": 4}}
      ],
      "marks": 10
    }}

    IMPORTANT: Do not wrap the JSON array in ```json blocks. Return ONLY the raw JSON string starting with [ and ending with ]. Ensure unique integer IDs starting around {(batch_id * 10) + 1}.
    """
    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        # Cleanup potential markdown ticks if the model ignored the constraint
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
            
        return json.loads(text.strip())
    except Exception as e:
        print(f"Error generating batch {batch_id}: {e}")
        return []

def main():
    if not genai:
        print("google.generativeai not installed!")
        return
        
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    os.makedirs(os.path.dirname(__file__), exist_ok=True)
    
    # Generate DSA
    dsa_data = []
    print("Generating DSA Dataset...")
    for i in range(5): # Generate 50 questions
        print(f"  Generating DSA Batch {i+1}/5...")
        batch = generate_dataset_batch(model, "DSA", DSA_TOPICS, i)
        dsa_data.extend(batch)
        time.sleep(2) # Backoff
        
    with open("dsa_dataset.json", "w", encoding="utf-8") as f:
        json.dump(dsa_data, f, indent=2)
    print(f"Saved {len(dsa_data)} DSA questions.")
    
    # Generate Aptitude
    aptitude_data = []
    print("Generating Aptitude Dataset...")
    for i in range(5): # Generate 50 questions
        print(f"  Generating Aptitude Batch {i+1}/5...")
        batch = generate_dataset_batch(model, "Aptitude", APTITUDE_TOPICS, i + 10)
        aptitude_data.extend(batch)
        time.sleep(2)
        
    with open("aptitude_dataset.json", "w", encoding="utf-8") as f:
        json.dump(aptitude_data, f, indent=2)
    print(f"Saved {len(aptitude_data)} Aptitude questions.")
    
    print("Dataset Generation Complete!")

if __name__ == "__main__":
    main()
