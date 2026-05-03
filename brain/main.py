import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from graph import GraphClient
from llm import extract_intent


def main():
    graph = GraphClient()
    print("Varro V1  —  type a command, or 'quit' to exit")
    print("Try: 'find my cup'  |  'the charger is in the bedroom'")
    print()

    try:
        while True:
            try:
                text = input("> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nBye.")
                break

            if not text:
                continue
            if text.lower() in ("quit", "exit"):
                print("Bye.")
                break

            known_objects = graph.get_all_objects()
            intent = extract_intent(text, known_objects)
            action = intent.get("action")

            if action == "find":
                obj = intent.get("object", "").strip()
                if not obj:
                    print("Couldn't identify which object you mean.")
                    continue
                result = graph.find_object(obj)
                if result:
                    ts = str(result["timestamp"])[:16]
                    print(f"{obj} was last seen in the {result['place']} (at {ts})")
                else:
                    print(f"No location on record for '{obj}'.")

            elif action == "update":
                obj = intent.get("object", "").strip()
                place = intent.get("place", "").strip()
                if not obj or not place:
                    print("Couldn't identify the object or room. Try: 'cup is in the kitchen'.")
                    continue
                if graph.update_object(obj, place):
                    print(f"Got it — {obj} is now in the {place}.")
                else:
                    print(f"Unknown object '{obj}' or room '{place}'.")

            else:
                print("I didn't understand that. Try: 'find my cup' or 'cup is in the bedroom'.")

    finally:
        graph.close()


if __name__ == "__main__":
    main()
