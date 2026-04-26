import json
import random

def generate_dsa_questions(count):
    topics = [
        "Arrays", "Strings", "Linked List", "Stack", "Queue", 
        "Trees", "Graphs", "Searching", "Sorting", 
        "Dynamic Programming", "Recursion", "Hashing"
    ]
    difficulties = ["Easy", "Medium", "Hard"]
    
    # Base templates to multiply
    templates = {
        "Arrays": {"q": "How do you optimize {action} in an Array?", "ideal": "To optimize {action} in an Array, we utilize {concept} which reduces the time complexity to {complexity}.", "kw": ["optimize", "concept", "complexity"]},
        "Trees": {"q": "Explain how to traverse a Tree using {action}.", "ideal": "Tree traversal using {action} involves recursively visiting {concept} keeping bounds in {complexity}.", "kw": ["traverse", "recursively", "bounds"]},
        "Graphs": {"q": "What is the best way to find {action} in a Graph?", "ideal": "Finding {action} inside a graph optimally requires {concept} ensuring {complexity} constraints.", "kw": ["graph", "optimally", "constraints"]},
        "Dynamic Programming": {"q": "How can you apply DP to solve {action}?", "ideal": "By memoizing {concept}, DP transforms the overlapping subproblems reducing operations to {complexity}.", "kw": ["memoizing", "subproblems", "overlapping"]},
        "Sorting": {"q": "Describe the mechanism of {action} sort.", "ideal": "The {action} sort physically {concept} elements, achieving a stable {complexity} boundary.", "kw": ["mechanism", "stable", "boundary"]}
    }
    
    actions = ["matrix rotations", "pathfinding algorithms", "cyclic iterations", "recursive depths", "state transitions", "sub-array sums"]
    concepts = ["two-pointer logic", "depth-first searching", "state-space memoization", "hash-map tracking", "binary partitioning"]
    complexities = ["O(N)", "O(log N)", "O(N^2)", "O(1)", "O(N log N)"]

    dataset = []
    for i in range(count):
        topic = random.choice(topics)
        difficulty = random.choice(difficulties)
        
        # Fallback template if not strictly defined 
        base_t = templates.get(topic, {"q": "What is the primary function of {action} in " + topic + "?", "ideal": "The primary function involves utilizing {concept} to process data in {complexity} time.", "kw": ["function", "process", "time"]})
        
        chosen_action = random.choice(actions)
        chosen_concept = random.choice(concepts)
        chosen_complexity = random.choice(complexities)
        
        question = base_t["q"].format(action=chosen_action)
        ideal = base_t["ideal"].format(action=chosen_action, concept=chosen_concept, complexity=chosen_complexity)
        
        answers = [
            {"text": f"Exactly. You use {chosen_concept} to reach {chosen_complexity}.", "score": 10},
            {"text": f"You can usually do it with {chosen_concept} somehow.", "score": 7},
            {"text": f"It depends on {chosen_concept} but I'm not sure of the exact time.", "score": 5},
            {"text": f"Just use a random loop.", "score": 0},
            {"text": f"I think the answer is O(N^3) using nested iterations.", "score": 2}
        ]
        
        dataset.append({
            "id": i + 1,
            "category": "DSA",
            "topic": topic,
            "difficulty": difficulty,
            "question": question,
            "ideal_answer": ideal,
            "keywords": base_t["kw"] + [chosen_concept.split()[0], "algorithm", "complexity"],
            "answers": answers,
            "marks": 10
        })
        
    return dataset

def generate_aptitude_questions(count):
    topics = [
        "Percentages", "Profit & Loss", "Ratio", "Time & Work", 
        "Speed Distance Time", "Probability", "Number Series", 
        "Logical Reasoning", "Quantitative Aptitude"
    ]
    difficulties = ["Easy", "Medium", "Hard"]
    
    dataset = []
    
    for i in range(count):
        topic = random.choice(topics)
        difficulty = random.choice(difficulties)
        
        # Generative numeric formulas
        x = random.randint(10, 100)
        y = random.randint(2, 20)
        z = x * y
        
        question = f"If factor A represents {x} units and scales by a magnitude of {y}, what is the resulting algorithmic calculation for {topic}?"
        ideal = f"The resulting algorithmic calculation strictly multiplies scale A by magnitude B, resulting in exactly {z}."
        
        answers = [
            {"text": f"The answer is {z} because {x} multiplied by {y} is {z}.", "score": 10},
            {"text": f"It is {z}.", "score": 8},
            {"text": f"I think it scales up to roughly {z - random.randint(1,5)}.", "score": 5},
            {"text": f"The answer is {x + y}.", "score": 0},
            {"text": f"Math is not necessary here.", "score": 0}
        ]
        
        dataset.append({
            "id": i + 1000, # Offset ID
            "category": "Aptitude",
            "topic": topic,
            "difficulty": difficulty,
            "question": question,
            "ideal_answer": ideal,
            "keywords": [str(z), "multiplies", "scale", "magnitude"],
            "answers": answers,
            "marks": 10
        })

    return dataset

if __name__ == "__main__":
    dsa_count = 500
    apt_count = 350
    
    dsa_data = generate_dsa_questions(dsa_count)
    aptitude_data = generate_aptitude_questions(apt_count)
    
    with open("dsa_dataset.json", "w", encoding="utf-8") as f:
        json.dump(dsa_data, f, indent=2)
        
    with open("aptitude_dataset.json", "w", encoding="utf-8") as f:
        json.dump(aptitude_data, f, indent=2)
        
    print(f"Algorithmically generated {len(dsa_data)} DSA schemas.")
    print(f"Algorithmically generated {len(aptitude_data)} Aptitude schemas.")
