"""Small interactive command line for Project Eternity Memory."""
import argparse
from getpass import getpass
from pathlib import Path

from .continuity import ContinuityLedger

DEFAULT_PATH = Path.home() / ".local" / "share" / "aurelia" / "eternity.enc.json"


def main():
    parser = argparse.ArgumentParser(description="Unlock and manage encrypted Project Eternity Memory.")
    parser.add_argument("action", choices=("add", "list", "verify"))
    parser.add_argument("--path", type=Path, default=DEFAULT_PATH)
    args = parser.parse_args()

    first_use = not args.path.exists()
    phrase = getpass("Create a new memory passphrase (12+ characters): " if first_use else "Unlock Project Eternity: ")
    if first_use:
        confirm = getpass("Confirm passphrase: ")
        if phrase != confirm:
            parser.error("Passphrases did not match; no memory file was created.")
        if len(phrase) < 12:
            parser.error("Passphrase must be at least 12 characters.")
    ledger = ContinuityLedger(args.path, phrase)

    if args.action == "verify":
        print(ledger.verify_file())
    elif args.action == "list":
        for record in ledger.list():
            print(f'{record["id"]}  {record["title"]}: {record["text"]}')
        if not ledger.list():
            print("No memories yet.")
    else:
        title = input("Memory title: ").strip()
        text = input("Memory text: ").strip()
        memory_id = ledger.add(title, text)
        print("Encrypted memory saved:", memory_id)


if __name__ == "__main__":
    main()
