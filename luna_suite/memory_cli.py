"""Session-unlocked command line for encrypted Project Eternity Memory."""
from getpass import getpass
from pathlib import Path

from .continuity import ContinuityLedger

DEFAULT_PATH = Path.home() / ".local" / "share" / "aurelia" / "eternity.enc.json"


def main():
    path = DEFAULT_PATH
    first_use = not path.exists()
    phrase = getpass("Create a new memory passphrase (12+ characters): " if first_use else "Unlock Project Eternity: ")
    if first_use:
        if len(phrase) < 12:
            raise SystemExit("Passphrase must be at least 12 characters; no file was created.")
        if phrase != getpass("Confirm passphrase: "):
            raise SystemExit("Passphrases did not match; no file was created.")

    # The ledger object holds the key derivation secret for this process/session.
    ledger = ContinuityLedger(path, phrase)
    print("Project Eternity unlocked. Commands: add, list, verify, exit")
    try:
        while True:
            try:
                command = input("Eternity> ").strip().lower()
            except EOFError:
                break
            if command in {"exit", "quit", "q"}:
                break
            if command == "verify":
                print(ledger.verify_file())
            elif command == "list":
                records = ledger.list()
                if not records:
                    print("No memories yet.")
                for record in records:
                    print(f'{record["id"]}  {record["title"]}: {record["text"]}')
            elif command == "add":
                title = input("Memory title: ").strip()
                text = input("Memory text: ").strip()
                memory_id = ledger.add(title, text)
                print("Encrypted memory saved:", memory_id)
            elif command:
                print("Unknown command. Use add, list, verify, or exit.")
    finally:
        del ledger
        del phrase
    print("Project Eternity locked.")


if __name__ == "__main__":
    main()
