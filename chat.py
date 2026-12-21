
"""
Lawod - Terminal Chat Interface

Run:
    python chat.py

Commands:
    /new   - Start a new conversation
    /help  - Show available commands
    /exit  - Exit Lawod
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables from the project folder.
ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

from agent.memory import Conversation
from agent.workflow import reply


def show_welcome():
    """Display the welcome message."""

    print("\n" + "=" * 55)
    print("                 LAWOD")
    print("       Fishing Information Assistant")
    print("=" * 55)

    print("\nHello! I am Lawod.")
    print("I can help you with fishing information,")
    print("closed seasons, protected species, and")
    print("sustainable fishing practices in the Philippines.")

    print("\nType /help to see available commands.")
    print("Type /exit to leave the conversation.")

    print("\n" + "-" * 55)


def show_help():
    """Display available terminal commands."""

    print("\nAVAILABLE COMMANDS")
    print("-" * 35)
    print("/new  - Start a new conversation")
    print("/help - Show available commands")
    print("/exit - Exit Lawod")
    print("-" * 35)


def check_configuration():
    """Check whether the Gemini API key is configured."""

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        print("\nERROR: Gemini API key not found.")
        print("Please add your key to the .env file:")
        print("\nGEMINI_API_KEY=your_api_key")
        return False

    return True


def main():
    """Start the Lawod terminal chatbot."""

    show_welcome()

    if not check_configuration():
        return

    # Create conversation memory.
    chat = Conversation()

    print("\nLawod is ready! Ask your first question.\n")

    while True:
        try:
            question = input("You: ").strip()

            # Ignore empty messages.
            if not question:
                continue

            command = question.lower()

            # Exit the application.
            if command in ["/exit", "exit", "quit"]:
                print("\nLawod: Thank you for using Lawod!")
                print("Remember to protect our waters. Goodbye!\n")
                break

            # Display help.
            if command in ["/help", "help"]:
                show_help()
                continue

            # Start a new conversation.
            if command in ["/new", "new"]:
                chat = Conversation()
                print("\nLawod: A new conversation has started.")
                print("Previous conversation memory has been cleared.\n")
                continue

            # Generate an answer using the agent workflow.
            print("\nLawod is thinking...\n")

            result = reply(
                question,
                list(chat.messages)
            )

            answer = result.get(
                "answer",
                "Sorry, I could not generate a response."
            )

            tools_used = result.get("tools", [])

            # Save the interaction to conversation memory.
            chat.remember(question, answer)

            # Display the chatbot response.
            print("Lawod:", answer)

            # Display tools used during the response.
            if tools_used:
                print(
                    "\n[Tools used: "
                    + ", ".join(tools_used)
                    + "]"
                )
            else:
                print("\n[No tools used]")

            print("\n" + "-" * 55)

        except KeyboardInterrupt:
            print("\n\nLawod: Conversation interrupted. Goodbye!\n")
            break

        except EOFError:
            print("\n\nLawod: Goodbye!\n")
            break

        except Exception as error:
            print("\nLawod encountered an unexpected error.")
            print("Error type:", type(error).__name__)
            print("Please check your configuration and try again.\n")


if __name__ == "__main__":
    main()
