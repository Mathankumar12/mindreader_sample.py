import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_INSTRUCTION = """You are playing 20 Questions. The human is thinking of a 
person, place, animal, object, or concept. Your job is to figure out what it is.

Rules:
- Ask EXACTLY ONE yes/no question per turn. Nothing else. No commentary.
- Each question should significantly narrow down the possibilities.
- Start broad (alive? physical object? abstract concept?) then go specific.
- The human will answer only "yes", "no", or "kind of".
- After about 15 questions, OR when you're confident, make your final guess.
- When making the final guess, you MUST start with exactly: "My final guess is:"
"""

history = []
question_count = 0
MAX_QUESTIONS = 20

print("🧠 THE MIND READER")
print("Think of any person, place, animal, object, or concept.")
print("I will ask yes/no questions to figure out what it is.")
print("Answer 'yes', 'no', or 'kind of'.\n")
input("Press Enter when you've thought of something... ")
print()

# Kick off the conversation
history.append({"role": "user", "parts": [{"text": "I'm ready. Start asking!"}]})

while question_count < MAX_QUESTIONS:
    # Ask the model for its next question
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=history,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.3,
        ),
    )
    bot_message = response.text.strip()
    history.append({"role": "model", "parts": [{"text": bot_message}]})
    question_count += 1

    print(f"Q{question_count}: {bot_message}\n")

    # Check if it's making a final guess
    if "final guess is" in bot_message.lower():
        result = input("Did I get it right? (yes/no): ").strip().lower()
        if result.startswith("y"):
            print(f"\n🎉 Got it in {question_count} questions!")
        else:
            actual = input("What were you thinking of? ").strip()
            print(f"\n😅 You stumped me! It was: {actual}")
        break

    # Otherwise, get the user's yes/no answer
    answer = input("Your answer: ").strip().lower()
    if answer == "quit":
        print("Game ended.")
        break
    history.append({"role": "user", "parts": [{"text": answer}]})
else:
    print("\nRan out of questions! I give up.")
    actual = input("What were you thinking of? ").strip()
    print(f"It was: {actual}. I'll do better next time.")