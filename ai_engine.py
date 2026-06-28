from openai import OpenAI
import json
import re

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=""   # <-- add your key here
)

# ✅ Topic-based MCQ
def generate_mcq(topic, level, num_questions=5):
    prompt = f"""
    Generate {num_questions} {level} level MCQs on {topic}.

    STRICT RULES:
    - Return ONLY JSON array
    - No explanation text
    - No markdown

    Format:
    [
      {{
        "question": "Question here",
        "options": ["Option A", "Option B", "Option C", "Option D"],
        "answer": "Option A"
      }}
    ]
    """

    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    text = response.choices[0].message.content.strip()

    # 🔥 SAFE JSON extraction
    match = re.search(r"\[.*\]", text, re.DOTALL)

    if match:
        try:
            return json.loads(match.group())
        except:
            return []
    else:
        return []


# ✅ Notes-based MCQ
def generate_mcq_from_notes(notes, level, num_questions=5):
    prompt = f"""
    Generate {num_questions} {level} level MCQs based ONLY on these notes:

    {notes}

    STRICT RULES:
    - Return ONLY JSON array
    - No explanation text
    - No markdown

    Format:
    [
      {{
        "question": "",
        "options": ["", "", "", ""],
        "answer": ""
      }}
    ]
    """

    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    text = response.choices[0].message.content.strip()

    # 🔥 SAFE JSON extraction
    match = re.search(r"\[.*\]", text, re.DOTALL)

    if match:
        try:
            return json.loads(match.group())
        except:
            return []
    else:
        return []


# ✅ Explain Answer
def explain_answer(question, correct_answer):
    prompt = f"""
    Explain the correct answer in a simple and clear way.

    Question: {question}
    Correct Answer: {correct_answer}

    Rules:
    - Keep it short
    - Explain like a teacher
    """

    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content.strip()