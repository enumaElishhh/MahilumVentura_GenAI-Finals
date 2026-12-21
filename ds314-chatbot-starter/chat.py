"""Chat in the terminal. Type 'new' to clear memory or 'exit' to quit."""
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

from agent.memory import Conversation
from agent.workflow import reply

chat = Conversation()
while True:
    question = input("\nYou: ").strip()
    if question.lower() == "exit":
        break
    if question.lower() == "new":
        chat = Conversation()
        print("Memory cleared.")
        continue
    if not question:
        continue
    result = reply(question, list(chat.messages))
    chat.remember(question, result["answer"])
    print("Lawod:", result["answer"])
    print("Tools used:", ", ".join(result["tools"]) or "none")